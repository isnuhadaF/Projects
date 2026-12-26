"""Publishes structured events to connected dashboard clients."""

import asyncio
from typing import Any

from fastapi import WebSocket


class EventPublisher:
    """Distributes packet and alert events to WebSocket clients."""

    def __init__(self):
        self.clients: set[WebSocket] = set()
        self.loop: asyncio.AbstractEventLoop | None = None

    async def connect(self, websocket: WebSocket) -> None:
        """Accept and register a dashboard client."""

        await websocket.accept()

        self.loop = asyncio.get_running_loop()
        self.clients.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        """Remove a disconnected dashboard client."""

        self.clients.discard(websocket)

        if not self.clients:
            self.loop = None

    async def publish(self, event: dict[str, Any]) -> None:
        """Send an event to connected dashboard clients."""

        disconnected = set()

        for client in self.clients.copy():
            try:
                await client.send_json(event)
            except Exception:
                disconnected.add(client)

        self.clients.difference_update(disconnected)

    def publish_from_engine(self, event: dict[str, Any]) -> None:
        """Schedule publication from a synchronous capture thread."""

        loop = self.loop

        if loop is None or not loop.is_running():
            return

        asyncio.run_coroutine_threadsafe(
            self.publish(event),
            loop,
        )