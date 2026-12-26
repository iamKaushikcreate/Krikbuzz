from fastapi import APIRouter, WebSocket
from app.db import SessionLocal
from app.models import Ball
from app.ws_hub import hub

router = APIRouter()

def ball_out(b: Ball) -> dict:
    return {"type": "ball", "seq": b.seq, "innings": b.innings, "over": b.over,
            "ball_in_over": b.ball_in_over, "runs": b.runs, "extras": b.extras,
            "is_legal": bool(b.is_legal), "wicket": bool(b.wicket),
            "commentary": b.commentary}

@router.websocket("/ws")
async def ws_endpoint(websocket: WebSocket, matchId: str, since: int = 0):
    await websocket.accept()
    # 1. Pehle subscribe: is ke baad aane wali live balls queue mein jama hongi
    q = hub.subscribe(matchId)
    try:
        # 2. Replay: since ke baad ki missed balls, seq order mein
        db = SessionLocal()
        try:
            missed = (db.query(Ball)
                        .filter(Ball.match_id == matchId, Ball.seq > since)
                        .order_by(Ball.seq).all())
            last_sent = since
            for b in missed:
                await websocket.send_json(ball_out(b))
                last_sent = b.seq
        finally:
            db.close()

        # 3. Live: queue se balls, jo replay mein already gayi ho unhe skip karo
        while True:
            msg = await q.get()
            if msg["seq"] <= last_sent:
                continue
            await websocket.send_json(msg)
            last_sent = msg["seq"]
    except Exception as e:
        print("WS error:", repr(e))
    finally:
        hub.unsubscribe(matchId, q)