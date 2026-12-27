"""
Connect N WebSocket clients to the live feed and measure how long it takes
for every client to receive the same live ball (fan-out spread).

Usage:
  python scripts/load_ws.py --url https://krikbuzz-api-tw9m.onrender.com --clients 50 --balls 5
"""
import argparse
import asyncio
import json
import statistics
import time
import urllib.request

import websockets


def to_http(url: str) -> str:
    return url.replace("wss://", "https://").replace("ws://", "http://").rstrip("/")


def to_ws(url: str) -> str:
    return url.replace("https://", "wss://").replace("http://", "ws://").rstrip("/")


def latest_seq(http_base: str) -> int:
    with urllib.request.urlopen(f"{http_base}/api/matches/demo/balls?since=0", timeout=90) as r:
        balls = json.load(r)["balls"]
    return balls[-1]["seq"] if balls else 0


async def client(ws_url: str, arrivals: dict, idx: int, start_seq: int, want: int):
    try:
        async with websockets.connect(ws_url, open_timeout=30, ping_interval=20) as ws:
            got = 0
            async for raw in ws:
                msg = json.loads(raw)
                if msg.get("type") != "ball" or msg["seq"] <= start_seq:
                    continue
                arrivals.setdefault(msg["seq"], {})[idx] = time.time()
                got += 1
                if got >= want:
                    break
        return None
    except Exception as e:
        return f"{type(e).__name__}: {e}"


async def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", required=True, help="base URL, e.g. https://host or http://127.0.0.1:8000")
    p.add_argument("--clients", type=int, default=50)
    p.add_argument("--balls", type=int, default=5, help="live balls to measure per client")
    args = p.parse_args()

    http_base = to_http(args.url)
    start = latest_seq(http_base)
    ws_url = f"{to_ws(args.url)}/ws?matchId=demo&since={start}"
    print(f"Starting after seq {start}. Waiting for live balls (about {args.balls * 3} s)...")

    arrivals: dict = {}
    errors = await asyncio.gather(
        *[client(ws_url, arrivals, i, start, args.balls) for i in range(args.clients)]
    )

    errors = [e for e in errors if e]
    connected = args.clients - len(errors)
    print(f"Clients connected: {connected}/{args.clients}")
    if errors:
        print(f"First error: {errors[0]}")

    spreads = []
    for seq, per_client in sorted(arrivals.items()):
        if len(per_client) < 2:
            continue
        spread = max(per_client.values()) - min(per_client.values())
        spreads.append(spread)
        print(f"seq {seq}: {len(per_client)} clients, spread {spread * 1000:.0f} ms")

    if spreads:
        print(f"\nMax spread: {max(spreads) * 1000:.0f} ms")
        print(f"Median spread: {statistics.median(spreads) * 1000:.0f} ms")
        print("PASS (all within 1 s)" if max(spreads) <= 1.0 else "FAIL (some balls took over 1 s)")
    else:
        print("No live balls measured. See the first error above.")


if __name__ == "__main__":
    asyncio.run(main())