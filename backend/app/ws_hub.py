import asyncio
from collections import defaultdict

class Hub:
    def __init__(self):
        # match_id -> set of per-client queues
        self.rooms: dict[str, set[asyncio.Queue]] = defaultdict(set)

    def subscribe(self, match_id: str) -> asyncio.Queue:
        q = asyncio.Queue()
        self.rooms[match_id].add(q)
        return q

    def unsubscribe(self, match_id: str, q: asyncio.Queue):
        self.rooms[match_id].discard(q)

    async def broadcast(self, match_id: str, message: dict):
        for q in list(self.rooms[match_id]):
            q.put_nowait(message)

hub = Hub()