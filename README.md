# Krikbuzz Live

Real-time cricket match centre: live ball-by-ball feed, predictions, leaderboard, fan chat, and "Ask the match" (grounded AI Q&A).

**Live app:** https://krikbuzz-live-lemon-psi.vercel.app/
**API:** https://krikbuzz-api-tw9m.onrender.com/docs

## Stack
- Backend: Python, FastAPI, SQLAlchemy, SQLite (dev), WebSockets
- Frontend: React + Vite
- AI: Groq (optional, word-filter fallback if no key)
- Deploy: Render (API), Vercel (web)

## Local setup
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
### Backend

### Frontend
cd frontend
npm install
npm run dev


Set `VITE_API_URL=http://127.0.0.1:8000` in `frontend/.env` if needed.

## Realtime test (50 WebSocket clients)

Script: `backend/scripts/load_ws.py`. It connects 50 clients to `/ws?matchId=demo`, waits for live balls, and measures how long each ball takes to reach all clients (fan-out spread).

Run:
    python scripts/load_ws.py --url https://krikbuzz-api-tw9m.onrender.com --clients 50 --balls 5

| Run | Environment | Clients | Median spread | Max spread |
|---|---|---|---|---|
| 1 | Local | 50/50 | 8 ms | 12 ms |
| 2 | Live (Render) | 50/50 | 8 ms | 957 ms |
| 3 | Live (Render) | 50/50 | 19 ms | 684 ms |
| 4 | Live (Render) | 50/50 | 18 ms | 539 ms |

Honest notes:
- All live runs passed the 1-second target, but the worst case (957 ms) was close to the limit.
- The slowest ball in each live run was the first live ball after the clients connected. Later balls were 3 to 82 ms.
- The test runs from one machine, so it measures fan-out inside the server, not real phone network latency.
- Render free tier can cold-start, which adds delay to the first request.


  ## Test logins

- Fan: `fan.demo@example.com` / `demo1234`
- Admin: local demo only (Render pe admin role set nahi hai). Local pe `make_admin.py` se banaya ja sakta hai.

Ye accounts signup se banao, passwords sirf demo ke liye hain.

## Feature status

| Feature | Status | Notes |
|---|---|---|
| Auth and roles | Done | Bcrypt + JWT, admin-only `/simulate` (403 for fan) |
| Live feed and scoreboard | Done | Seq per ball, legal-ball overs, innings reset |
| Realtime WebSocket | Done | Fan-out and `since` replay, 50-client test |
| Predictions and leaderboard | Done | Lock on server, one per over, 10/3 scoring. Leaderboard refreshes by polling |
| Fan chat | Partial | Messages go over WebSocket; rate limit and moderation done |
| AI commentary | Done | One line per ball, background task |
| Ask the match | Done | DB-grounded, refuses player questions |
| Innings summary (G2) | Not done | |
| Redis scaling (G1) | Not done | Single instance only |
| Bonus features | Not done | |

## AI usage log

- **Groq (`allam-2-7b`):** per-ball commentary, phrasing for "Ask the match", and chat moderation. Numbers always come from SQL, never from the model.
- **AI coding assistant:** used to draft and debug code. Every file was reviewed and tested by me, and the tests are in `backend/test/`.

## Architecture
Ball simulator (demo match, one ball every 3 s) → SQLite (balls with unique `(match_id, seq)`) → WebSocket hub (fan-out to every connected client) → React frontend.

- **Reconnect replay:** client sends `since=<last seq>`. Server sends every missed ball in seq order, then live balls. Duplicate guard on both ends.
- **Predictions:** one per fan per over. Locked server-side when the over starts. Scored after the over: 10 points for the right bucket, 3 for the adjacent one.
- **Chat:** rate limit 5 messages per 10 s per user; moderation via Groq LLM (HTTP 422 on abuse).
- **Commentary:** one line per ball, generated in the background so the live feed is never blocked.
- **Ask the match:** answers come from a DB query (scoreboard numbers). The LLM only phrases them; it refuses questions the data cannot answer.

## Walkthrough notes
- **How does a reconnecting fan get missed balls?** It resends its last seq. The server queries `seq > since` ordered by seq, then switches to live.
- **How do you stop the AI inventing stats?** Numbers come from SQL. The prompt restricts the model to the given facts, and it falls back to a template if the LLM fails.
- **What breaks first at 100,000 fans?** Open WebSocket connections on one instance. Next: DB reads for the scoreboard (cache it), LLM rate limits (queue commentary), and chat spam. Planned fix: Redis pub/sub across instances.

## Limitations (honest)
- Demo data is simulated, not a real match feed.
- SQLite on Render free tier resets on restart; the simulator regenerates demo data.
- Free Render instances sleep when idle; first load can take ~30-60 s.
- Predictions UI and chat UI are API-ready; the frontend currently shows the live feed and scoreboard.
- Redis scaling (G1) and innings summary (G2) are not implemented.
