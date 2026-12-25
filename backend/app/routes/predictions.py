from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db import get_db
from app.auth import get_current_user
from app.models import Prediction, User
from app.predictions import open_over

router = APIRouter(prefix="/api/matches", tags=["predictions"])

class PredictionIn(BaseModel):
    innings: int
    over: int
    bucket: Literal["0-5", "6-10", "11+"]

@router.get("/{match_id}/prediction-window")
def prediction_window(match_id: str, db: Session = Depends(get_db)):
    innings, over = open_over(db, match_id)
    return {"innings": innings, "over": over}

@router.post("/{match_id}/predictions", status_code=201)
def predict(match_id: str, body: PredictionIn,
            db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if (body.innings, body.over) != open_over(db, match_id):
        raise HTTPException(409, "Ye over abhi open nahi hai (locked ya galat over)")
    db.add(Prediction(match_id=match_id, user_id=user.id,
                      innings=body.innings, over=body.over, bucket=body.bucket))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Is over ki prediction pehle se di ja chuki hai")
    return {"ok": True}

@router.get("/{match_id}/leaderboard")
def leaderboard(match_id: str, db: Session = Depends(get_db)):
    total = func.coalesce(func.sum(Prediction.points), 0)
    rows = (db.query(User.name, total.label("total"))
              .join(Prediction, Prediction.user_id == User.id)
              .filter(Prediction.match_id == match_id)
              .group_by(User.id, User.name)
              .order_by(total.desc()).all())
    return [{"name": n, "points": int(t)} for n, t in rows]