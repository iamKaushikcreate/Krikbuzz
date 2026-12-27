from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.db import get_db
from app.auth import get_current_user
from app.models import ChatMessage, User
from app.moderation import rate_limited, is_abusive
import asyncio
from app.ws_hub import hub

router = APIRouter(prefix="/api/matches", tags=["chat"])

class ChatIn(BaseModel):
    text: str = Field(min_length=1, max_length=280)

@router.post("/{match_id}/chat", status_code=201)
async def send(match_id: str, body: ChatIn,
               db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if rate_limited(user.id):
        raise HTTPException(429, "Bahut jaldi jaldi messages. 10 second mein max 5.")
    if is_abusive(body.text):
        raise HTTPException(422, "Ye message moderation mein block ho gaya")
    msg = ChatMessage(match_id=match_id, user_id=user.id, text=body.text)
    db.add(msg)
    db.commit()
    db.refresh(msg)
    payload = {"type": "chat", "id": msg.id, "user": user.name, "text": msg.text,
               "created_at": msg.created_at.isoformat()}
    await hub.broadcast(match_id, payload)
    return {"id": msg.id, "user": user.name, "text": msg.text,
            "created_at": msg.created_at.isoformat()}

@router.get("/{match_id}/chat")
def history(match_id: str, db: Session = Depends(get_db)):
    rows = (db.query(ChatMessage, User.name)
              .join(User, User.id == ChatMessage.user_id)
              .filter(ChatMessage.match_id == match_id)
              .order_by(ChatMessage.id.desc()).limit(50).all())
    return [{"id": m.id, "user": n, "text": m.text,
             "created_at": m.created_at.isoformat()} for m, n in reversed(rows)]