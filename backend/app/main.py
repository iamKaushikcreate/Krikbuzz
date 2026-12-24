from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db import Base, engine
from app import models  # noqa: F401  (tables register karta hai)
from app.routes import health, auth_routes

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