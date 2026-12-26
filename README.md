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
