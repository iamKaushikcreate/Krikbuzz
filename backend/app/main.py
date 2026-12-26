import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db import Base, engine
from app import models  # noqa: F401
from app.routes import health, auth_routes, matches, predictions, chat, ask, ws
from app.simulator import run_forever

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Krikbuzz Live")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth_routes.router)
app.include_router(matches.router)
app.include_router(predictions.router)
app.include_router(chat.router)
app.include_router(ask.router)
app.include_router(ws.router)

@app.on_event("startup")
async def start_simulator():
    asyncio.create_task(run_forever())