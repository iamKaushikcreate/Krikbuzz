import os
import httpx
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GROQ_API_KEY")

r = httpx.post(
    "https://api.groq.com/openai/v1/chat/completions",
    headers={"Authorization": f"Bearer {key}"},
    json={
        "model": "allam-2-7b",
        "messages": [{"role": "user", "content": "Say hi in 3 words"}],
        "max_tokens": 20,
    },
    timeout=10,
)
print(r.status_code, r.text[:300])