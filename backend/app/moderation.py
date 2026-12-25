import os, time
from collections import defaultdict, deque
import httpx

RATE_LIMIT = 5
RATE_WINDOW = 10  # seconds
_hits = defaultdict(deque)  # user_id -> timestamps (single instance ke liye; Redis G1 mein badlega)

FALLBACK_BLOCKLIST = {"chutiya", "madarchod", "bhenchod", "randi", "fuck", "bitch"}

def rate_limited(user_id: int) -> bool:
    now = time.time()
    q = _hits[user_id]
    while q and now - q[0] > RATE_WINDOW:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        return True
    q.append(now)
    return False

def _fallback(text: str) -> bool:
    low = text.lower()
    return any(w in low for w in FALLBACK_BLOCKLIST)

def is_abusive(text: str) -> bool:
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return _fallback(text)
    try:
        r = httpx.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {"role": "system", "content": "You are a chat moderator. Reply with only SAFE or ABUSIVE. ABUSIVE means slurs, threats, sexual harassment or hate."},
                    {"role": "user", "content": text},
                ],
                "max_tokens": 3,
                "temperature": 0,
            },
            timeout=5,
        )
        verdict = r.json()["choices"][0]["message"]["content"].strip().upper()
        return verdict.startswith("ABUSIVE")
    except Exception:
        return _fallback(text)  # LLM fail ho to basic filter se kaam chalao