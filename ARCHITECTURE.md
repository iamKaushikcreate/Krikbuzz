# Architecture

## Diagram

    Browser (React + Vite, Vercel)
        |  HTTP: auth, matches, predictions, chat, ask
        |  WebSocket: /ws?matchId=demo&since=<seq>
        v
    FastAPI (Render)
        |-- routes: auth, matches, predictions, chat, ask, ws
        |-- ws_hub: fan-out of every ball and chat message to all clients
        |-- simulator: one ball every 3 s, saved with seq, then broadcast
        |-- moderation: rate limit + Groq check (word filter fallback)
        v
    SQLite (dev.db): users, matches, balls, predictions, chat_messages
        ^
        |-- Groq LLM: per-ball commentary, grounded "Ask" phrasing, moderation

## Data model

- users: id, email (unique), name, password_hash, role (fan | admin)
- matches: id ("demo"), title, status
- balls: match_id + seq (unique), innings, over, ball_in_over, runs, extras, is_legal, wicket, commentary
- predictions: match_id + user_id + innings + over (unique), bucket, points
- chat_messages: id, match_id, user_id, text, created_at

## Key decisions and trade-offs

- **Sequence numbers on every ball:** a client sends `since=<last seq>` and receives every later ball in order.
- **Replay before live:** the WebSocket subscribes first, replays missed balls, then drains its queue, skipping any seq already sent.
- **Lock on the server:** a prediction is accepted only for the currently open over. The unique constraint stops double predictions.
- **Numbers from SQL, text from the LLM:** scores come from code. The LLM only phrases them, and a template answers if the LLM fails.
- **SQLite:** simple and enough for the demo. Trade-off: no concurrent writers at scale; Postgres is the next step.
- **In-memory hub:** single instance only. Trade-off: G1 (Redis pub/sub) is not implemented.
- **Simulator instead of a real feed:** always live and repeatable. Trade-off: data is not real cricket.
- **Chat over the same hub:** realtime, with a per-user rate limit and moderation before save. Trade-off: rate limit state is per process.

## Scaling: what breaks first at 100,000 fans

1. Open WebSocket connections on one instance. Fix: multiple instances with Redis pub/sub.
2. Scoreboard and leaderboard DB reads. Fix: cache the latest state in memory or Redis.
3. LLM calls for commentary and moderation. Fix: queue, batch, rate limit, and fallback text.
4. Chat spam and rate limit state. Fix: move rate limits to Redis.