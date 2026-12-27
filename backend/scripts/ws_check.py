import asyncio
import websockets


async def main():
    url = "ws://127.0.0.1:8000/ws?matchId=demo&since=0"
    try:
        async with websockets.connect(url, open_timeout=10) as ws:
            print("Connected")
            print("First message:", await asyncio.wait_for(ws.recv(), timeout=10))
    except Exception as e:
        print("Failed:", type(e).__name__, e)


asyncio.run(main())