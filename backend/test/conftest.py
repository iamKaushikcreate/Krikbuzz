import os
import tempfile

# Must be set BEFORE app modules are imported, so the engine uses the test DB
_db_file = os.path.join(tempfile.gettempdir(), "krikbuzz_test.db")
if os.path.exists(_db_file):
    os.remove(_db_file)
os.environ["DATABASE_URL"] = f"sqlite:///{_db_file}"
os.environ["JWT_SECRET"] = "test-secret"

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db import Base, engine, SessionLocal
from app.models import User

@pytest.fixture(scope="session")
def client():
    # Context manager runs startup events, which starts the simulator loop.
    # The simulator is harmless here; tests check only what they need.
    with TestClient(app) as c:
        yield c

@pytest.fixture
def make_user(client):
    def _make(email, password="secret123", name="Tester", role="fan"):
        res = client.post("/api/auth/signup", json={"email": email, "password": password, "name": name})
        if res.status_code == 409:
            res = client.post("/api/auth/login", json={"email": email, "password": password})
        token = res.json()["token"]
        if role == "admin":
            db = SessionLocal()
            try:
                db.query(User).filter(User.email == email).update({"role": "admin"})
                db.commit()
            finally:
                db.close()
            res = client.post("/api/auth/login", json={"email": email, "password": password})
            token = res.json()["token"]
        return {"token": token, "headers": {"Authorization": f"Bearer {token}"}}
    return _make
