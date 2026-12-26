from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Ball
from app.scoreboard import scoreboard
from app.ai import llm

router = APIRouter(prefix="/api/matches", tags=["ask"])

PLAYER_WORDS = ["player", "batter", "bowler", "top scorer", "batsman", "wicket taker", "kaun"]

class AskIn(BaseModel):
    question: str = Field(min_length=1, max_length=200)

@router.post("/{match_id}/ask")
def ask(match_id: str, body: AskIn, db: Session = Depends(get_db)):
    balls = db.query(Ball).filter(Ball.match_id == match_id).order_by(Ball.seq).all()
    if not balls:
        return {"answer": "Is match ka abhi koi data nahi hai."}

    q = body.question.lower()
    if any(w in q for w in PLAYER_WORDS):
        # Ye demo mein player-wise data store nahi hota, isliye invent nahi karenge
        return {"answer": "Is demo match mein player-wise data store nahi hai, isliye main ye nahi bata sakta."}

    sb = scoreboard(balls)
    facts = (f"Innings {balls[-1].innings}, runs {sb['runs']}, wickets {sb['wickets']}, "
             f"overs {sb['overs']}, run rate {sb['run_rate']}, legal balls bowled {sum(b.is_legal for b in balls)}")

    answer = llm("Answer the question using ONLY the FACTS. If the facts do not contain the answer, say: 'Ye data mere paas nahi hai.' Never invent numbers. Reply in 1-2 short sentences.",
                 f"FACTS: {facts}\nQUESTION: {body.question}", 120)
    if not answer:
        answer = f"Abhi score: {sb['runs']}/{sb['wickets']} in {sb['overs']} overs (RR {sb['run_rate']})."
    return {"answer": answer}