"""FastAPI application for the packet sniffer desktop interface."""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from packet_sniffer.api.event_publisher import EventPublisher


app = FastAPI(
    title="Packet Sniffer API",
    description="Local communication interface for the packet sniffer.",
    version="1.0.0",
)

publisher = EventPublisher()


@app.get("/health")
def health_check() -> dict[str, str]:
    """Report whether the API is running."""

    return {
        "status": "healthy",
        "service": "packet-sniffer-api",
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """Maintain a connection with a dashboard client."""

    await publisher.connect(websocket)

    try:
        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        publisher.disconnect(websocket)