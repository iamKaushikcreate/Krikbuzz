import asyncio, random
from sqlalchemy.orm import Session
from app.db import SessionLocal
from app.models import Ball, Match
from app.predictions import settle_over
from app.ai import ball_commentary
from app.ws_hub import hub

MATCH_ID = "demo"
INTERVAL_SEC = 3

def ensure_demo_match(db: Session):
    if not db.get(Match, MATCH_ID):
        db.add(Match(id=MATCH_ID, title="India vs Australia (Demo)", status="live"))
        db.commit()

def next_ball(prev):
    if prev is None:
        innings, over, bio, seq = 1, 0, 0, 1
    else:
        innings, over, bio, seq = prev.innings, prev.over, prev.ball_in_over, prev.seq + 1
        if prev.is_legal:
            bio += 1
            if bio == 6:
                bio, over = 0, over + 1
    if over >= 20:
        innings, over, bio = 2, 0, 0

    extra = random.choices([None, "wide", "noball"], weights=[93, 3.5, 3.5])[0]
    is_legal = 0 if extra in ("wide", "noball") else 1
    runs = random.choices([0, 1, 2, 3, 4, 6], weights=[35, 30, 8, 1, 14, 5])[0]
    if extra == "wide":
        runs = 0
    wicket = 1 if random.random() < 0.03 else 0

    return Ball(match_id=MATCH_ID, seq=seq, innings=innings, over=over,
                ball_in_over=bio, runs=runs, extras=extra,
                is_legal=is_legal, wicket=wicket)

async def run_forever():
    while True:
        db = SessionLocal()
        try:
            ensure_demo_match(db)
            last = db.query(Ball).filter_by(match_id=MATCH_ID)\
                     .order_by(Ball.seq.desc()).first()
            ball = next_ball(last)
            db.add(ball)
            db.commit()
            ball_id = ball.id
            asyncio.create_task(add_commentary(ball_id))
            settle_over(db, MATCH_ID, ball.innings, ball.over)
            await hub.broadcast(MATCH_ID, {
                "type": "ball", "seq": ball.seq, "innings": ball.innings,
                "over": ball.over, "ball_in_over": ball.ball_in_over,
                "runs": ball.runs, "extras": ball.extras,
                "is_legal": bool(ball.is_legal), "wicket": bool(ball.wicket),
                "commentary": None,
            })
        finally:
            db.close()
        await asyncio.sleep(INTERVAL_SEC)
async def add_commentary(ball_id: int):
    db = SessionLocal()
    try:
        ball = db.get(Ball, ball_id)
        data = {"over": ball.over, "ball_in_over": ball.ball_in_over, "runs": ball.runs,
                "extras": ball.extras, "wicket": ball.wicket}
        ball.commentary = await asyncio.to_thread(ball_commentary, data)
        db.commit()
    finally:
        db.close()