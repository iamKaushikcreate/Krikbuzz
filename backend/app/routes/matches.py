from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Ball, Match
from app.scoreboard import scoreboard
from fastapi import HTTPException
from app.auth import require_admin
from app.models import User
from app.simulator import add_one_ball

router = APIRouter(prefix="/api/matches", tags=["matches"])

@router.get("")
def list_matches(db: Session = Depends(get_db)):
    return [{"id": m.id, "title": m.title, "status": m.status} for m in db.query(Match).all()]

@router.get("/{match_id}/balls")
def balls_since(match_id: str, since: int = Query(0), db: Session = Depends(get_db)):
    rows = db.query(Ball).filter(Ball.match_id == match_id, Ball.seq > since)\
             .order_by(Ball.seq).all()
    return {"balls": [{"seq": b.seq, "innings": b.innings, "over": b.over,
                       "ball_in_over": b.ball_in_over, "runs": b.runs,
                       "extras": b.extras, "is_legal": bool(b.is_legal),
                       "wicket": bool(b.wicket),
                       "commentary": b.commentary} for b in rows]}

@router.get("/{match_id}/scoreboard")
def match_scoreboard(match_id: str, db: Session = Depends(get_db)):
    balls = db.query(Ball).filter(Ball.match_id == match_id).all()
    return scoreboard(balls)
@router.post("/{match_id}/simulate")
async def simulate(match_id: str, user: User = Depends(require_admin)):
    if match_id != "demo":
        raise HTTPException(status_code=404, detail="Match not found")
    seq = await add_one_ball()
    return {"ok": True, "seq": seq}