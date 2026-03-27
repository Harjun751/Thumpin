from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.connectors.registry import connector_registry
from app.connectors.youtube.connector import YouTubeConnector
from app.connectors.soundcloud.connector import SoundCloudConnector
from app.api.routes import router
from app.api.websocket import connection_manager, handle_client_message, send_room_state
from app.logging_config import configure_logging, get_logger
from app.services.room_manager import room_manager

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    connector_registry.register(YouTubeConnector())
    connector_registry.register(SoundCloudConnector())
    logger.info("Thumpin' backend starting up")
    yield
    logger.info("Thumpin' backend shutting down")


app = FastAPI(title="Thumpin'", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str):
    room_id = room_id.upper()
    room = room_manager.get_room(room_id)
    if not room:
        await websocket.close(code=4004, reason="Room not found")
        return

    user_id = await connection_manager.connect(room_id, websocket)
    try:
        await send_room_state(room_id, user_id)
        while True:
            data = await websocket.receive_json()
            await handle_client_message(room_id, user_id, data)
    except WebSocketDisconnect:
        await connection_manager.disconnect(room_id, user_id)
    except Exception as exc:
        logger.error(
            "Unexpected WebSocket error",
            extra={"room_id": room_id, "user_id": user_id, "error": str(exc)},
        )
        await connection_manager.disconnect(room_id, user_id)
