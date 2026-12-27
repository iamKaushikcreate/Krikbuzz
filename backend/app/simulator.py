import asyncio
import random

from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Ball, Match
from app.predictions import settle_over
from app.ai import ball_commentary
from app.ws_hub import hub

MATCH_ID = "demo"
INTERVAL_SEC = 3
OVERS = 20
WICKETS = 10


def ensure_demo_match(db: Session):
    if not db.get(Match, MATCH_ID):
        db.add(Match(id=MATCH_ID, title="India vs Australia (Demo)", status="live"))
        db.commit()


def legal_count(balls) -> int:
    return sum(b.is_legal for b in balls)


def runs_of(balls) -> int:
    return sum(b.runs + (1 if b.extras in ("wide", "noball") else 0) for b in balls)


def innings_over(db: Session, current: list, innings: int) -> bool:
    if not current:
        return False
    if sum(b.wicket for b in current) >= WICKETS:
        return True
    if legal_count(current) >= OVERS * 6:
        return True
    if innings % 2 == 0:  # second innings: stop once the target is passed
        target_balls = db.query(Ball).filter_by(match_id=MATCH_ID, innings=innings - 1).all()
        if runs_of(current) > runs_of(target_balls):
            return True
    return False


def next_ball(db: Session, last):
    if last is None:
        innings, seq, current = 1, 1, []
    else:
        seq = last.seq + 1
        innings = last.innings
        current = db.query(Ball).filter_by(match_id=MATCH_ID, innings=innings).all()
        if innings_over(db, current, innings):
            innings += 1
            current = []

    over, ball_in_over = divmod(legal_count(current), 6)

    extra = random.choices([None, "wide", "noball"], weights=[93, 3.5, 3.5])[0]
    is_legal = 0 if extra else 1

    if extra == "wide":
        runs, wicket = 0, 0
    else:
        runs = random.choices([0, 1, 2, 3, 4, 6], weights=[35, 30, 8, 1, 14, 5])[0]
        wicket = 1 if (is_legal and random.random() < 0.05) else 0
        if wicket:
            runs = 0

    return Ball(match_id=MATCH_ID, seq=seq, innings=innings, over=over,
                ball_in_over=ball_in_over, runs=runs, extras=extra,
                is_legal=is_legal, wicket=wicket)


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


async def add_one_ball() -> int:
    """Create one ball, save it, settle predictions, and broadcast it.
    Returns the new seq. Used by the simulator loop and the admin endpoint."""
    db = SessionLocal()
    try:
        ensure_demo_match(db)
        last = (db.query(Ball).filter_by(match_id=MATCH_ID)
                  .order_by(Ball.seq.desc()).first())
        ball = next_ball(db, last)
        db.add(ball)
        db.commit()
        db.refresh(ball)

        settle_over(db, MATCH_ID, ball.innings, ball.over)
        asyncio.create_task(add_commentary(ball.id))

        seq = ball.seq
        message = {
            "type": "ball", "seq": seq, "innings": ball.innings,
            "over": ball.over, "ball_in_over": ball.ball_in_over,
            "runs": ball.runs, "extras": ball.extras,
            "is_legal": bool(ball.is_legal), "wicket": bool(ball.wicket),
            "commentary": None,
        }
    finally:
        db.close()

    await hub.broadcast(MATCH_ID, message)
    return seq


async def run_forever():
    while True:
        await add_one_ball()
        await asyncio.sleep(INTERVAL_SEC)