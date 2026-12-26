import os
import httpx

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.1-8b-instant"

def llm(system: str, user: str, max_tokens: int = 80):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return None
    try:
        r = httpx.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "max_tokens": max_tokens,
                "temperature": 0.2,
            },
            timeout=8,
        )
        return r.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        return None

def ball_commentary(ball: dict) -> str:
    facts = (f"Over {ball['over']}.{ball['ball_in_over']}, runs={ball['runs']}, "
             f"extra={ball['extras'] or 'none'}, wicket={'yes' if ball['wicket'] else 'no'}")
    text = llm("Write one short cricket commentary line (max 20 words). Use ONLY the facts given. Do not invent players or numbers.", facts, 40)
    if text:
        return text
    if ball["wicket"]:
        return "Wicket! Batter out."
    if ball["runs"] == 6:
        return "Six!"
    if ball["runs"] == 4:
        return "Four!"
    return f"{ball['runs']} run(s)."