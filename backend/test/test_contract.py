def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}

def test_signup_and_login(client):
    res = client.post("/api/auth/signup",
                      json={"email": "c1@test.com", "password": "secret123", "name": "C1"})
    assert res.status_code == 200
    assert "token" in res.json() and res.json()["user"]["role"] == "fan"

    res = client.post("/api/auth/login", json={"email": "c1@test.com", "password": "secret123"})
    assert res.status_code == 200
    assert "token" in res.json()

def test_login_wrong_password(client):
    client.post("/api/auth/signup", json={"email": "c2@test.com", "password": "secret123", "name": "C2"})
    res = client.post("/api/auth/login", json={"email": "c2@test.com", "password": "wrongpass"})
    assert res.status_code == 401

def test_balls_since_returns_ordered_seq(client):
    res = client.get("/api/matches/demo/balls?since=0")
    assert res.status_code == 200
    seqs = [b["seq"] for b in res.json()["balls"]]
    assert seqs == sorted(seqs)
    assert all(s > 0 for s in seqs)

def test_simulate_requires_admin(client, make_user):
    fan = make_user("fan1@test.com")
    res = client.post("/api/matches/demo/simulate", headers=fan["headers"])
    assert res.status_code == 403

def test_simulate_admin_adds_ball(client, make_user):
    admin = make_user("admin1@test.com", role="admin")
    res = client.post("/api/matches/demo/simulate", headers=admin["headers"])
    assert res.status_code == 200
    assert "seq" in res.json()

def test_prediction_locking_and_one_per_over(client, make_user):
    fan = make_user("pred1@test.com")
    window = client.get("/api/matches/demo/prediction-window").json()
    body = {"innings": window["innings"], "over": window["over"], "bucket": "6-10"}

    first = client.post("/api/matches/demo/predictions", json=body, headers=fan["headers"])
    assert first.status_code == 201

    second = client.post("/api/matches/demo/predictions", json=body, headers=fan["headers"])
    assert second.status_code == 409

    # Wrong over (locked or not open) must be rejected
    wrong = dict(body, over=window["over"] + 5)
    res = client.post("/api/matches/demo/predictions", json=wrong, headers=fan["headers"])
    assert res.status_code == 409

def test_chat_rejects_abuse(client, make_user):
    fan = make_user("chat1@test.com")
    res = client.post("/api/matches/demo/chat", json={"text": "tu chutiya hai"}, headers=fan["headers"])
    assert res.status_code == 422

def test_chat_rate_limit(client, make_user):
    fan = make_user("chat2@test.com")
    codes = [client.post("/api/matches/demo/chat", json={"text": f"hi {i}"},
                         headers=fan["headers"]).status_code for i in range(6)]
    assert codes[:5] == [201] * 5
    assert codes[5] == 429

def test_ask_refuses_player_questions(client):
    res = client.post("/api/matches/demo/ask", json={"question": "who is the top scorer?"})
    assert res.status_code == 200
    assert "data" in res.json()["answer"].lower() or "store" in res.json()["answer"].lower()