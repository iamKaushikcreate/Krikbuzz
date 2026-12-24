from datetime import datetime
from sqlalchemy import (Column, Integer, String, DateTime, ForeignKey,
                        UniqueConstraint, Text)
from app.db import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False, index=True)
    name = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, default="fan")  # fan | admin
    created_at = Column(DateTime, default=datetime.utcnow)

class Match(Base):
    __tablename__ = "matches"
    id = Column(String, primary_key=True)  # e.g. "demo"
    title = Column(String, nullable=False)
    status = Column(String, default="live")

class Ball(Base):
    __tablename__ = "balls"
    __table_args__ = (UniqueConstraint("match_id", "seq"),)
    id = Column(Integer, primary_key=True)
    match_id = Column(String, ForeignKey("matches.id"), index=True, nullable=False)
    seq = Column(Integer, nullable=False)
    innings = Column(Integer, nullable=False)
    over = Column(Integer, nullable=False)
    ball_in_over = Column(Integer, nullable=False)
    runs = Column(Integer, nullable=False, default=0)
    extras = Column(String, nullable=True)
    is_legal = Column(Integer, nullable=False, default=1)
    wicket = Column(Integer, nullable=False, default=0)
    commentary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Prediction(Base):
    __tablename__ = "predictions"
    __table_args__ = (UniqueConstraint("match_id", "user_id", "innings", "over"),)
    id = Column(Integer, primary_key=True)
    match_id = Column(String, ForeignKey("matches.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    innings = Column(Integer, nullable=False)
    over = Column(Integer, nullable=False)
    bucket = Column(String, nullable=False)  # "0-5" | "6-10" | "11+"
    points = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = Column(Integer, primary_key=True)
    match_id = Column(String, ForeignKey("matches.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)