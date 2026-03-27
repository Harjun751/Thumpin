from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.connectors.registry import connector_registry
from app.connectors.youtube.connector import YouTubeConnector
from app.connectors.soundcloud.connector import SoundCloudConnector
from app.api.routes import router
from app.logging_config import configure_logging, get_logger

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
