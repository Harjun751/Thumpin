import asyncio
import random
import string
from datetime import datetime, timezone

from app.logging_config import get_logger
from app.models.room import Room
from app.models.track import Track

logger = get_logger(__name__)

# Characters for room IDs — exclude ambiguous chars (0, O, I, 1, L)
_ID_CHARS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
_ID_LENGTH = 6
_CLEANUP_GRACE_SECONDS = 30


class RoomManager:
    def __init__(self) -> None:
        self._rooms: dict[str, Room] = {}
        self._locks: dict[str, asyncio.Lock] = {}
        self._cleanup_tasks: dict[str, asyncio.Task] = {}

    # ------------------------------------------------------------------ #
    # Room lifecycle                                                        #
    # ------------------------------------------------------------------ #

    async def create_room(self) -> Room:
        room_id = self._generate_id()
        room = Room(room_id=room_id)
        self._rooms[room_id] = room
        self._locks[room_id] = asyncio.Lock()
        logger.info("Room created", extra={"room_id": room_id})
        return room

    def get_room(self, room_id: str) -> Room | None:
        return self._rooms.get(room_id)

    async def remove_room(self, room_id: str) -> None:
        if room_id in self._rooms:
            del self._rooms[room_id]
        if room_id in self._locks:
            del self._locks[room_id]
        self._cleanup_tasks.pop(room_id, None)
        logger.info("Room removed", extra={"room_id": room_id})

    # ------------------------------------------------------------------ #
    # User management                                                       #
    # ------------------------------------------------------------------ #

    async def add_user(self, room_id: str, user_id: str) -> None:
        room = self._rooms.get(room_id)
        if not room:
            return
        # Cancel any pending cleanup (user rejoined during grace period)
        self._cancel_cleanup(room_id)
        room.connected_users.add(user_id)
        logger.info(
            "User joined room",
            extra={
                "room_id": room_id,
                "user_id": user_id,
                "user_count": len(room.connected_users),
            },
        )

    async def remove_user(self, room_id: str, user_id: str) -> None:
        room = self._rooms.get(room_id)
        if not room:
            return
        room.connected_users.discard(user_id)
        logger.info(
            "User left room",
            extra={
                "room_id": room_id,
                "user_id": user_id,
                "user_count": len(room.connected_users),
            },
        )
        if not room.connected_users:
            self._schedule_cleanup(room_id)

    # ------------------------------------------------------------------ #
    # Concurrency                                                           #
    # ------------------------------------------------------------------ #

    def get_room_lock(self, room_id: str) -> asyncio.Lock:
        if room_id not in self._locks:
            self._locks[room_id] = asyncio.Lock()
        return self._locks[room_id]

    # ------------------------------------------------------------------ #
    # Internal helpers                                                      #
    # ------------------------------------------------------------------ #

    def _generate_id(self) -> str:
        for _ in range(10):
            candidate = "".join(random.choices(_ID_CHARS, k=_ID_LENGTH))
            if candidate not in self._rooms:
                return candidate
        # Extremely unlikely — fall back to longer ID
        return "".join(random.choices(_ID_CHARS, k=_ID_LENGTH + 2))

    def _schedule_cleanup(self, room_id: str) -> None:
        if room_id in self._cleanup_tasks:
            return
        task = asyncio.create_task(self._cleanup_after_grace(room_id))
        self._cleanup_tasks[room_id] = task

    def _cancel_cleanup(self, room_id: str) -> None:
        task = self._cleanup_tasks.pop(room_id, None)
        if task and not task.done():
            task.cancel()

    async def _cleanup_after_grace(self, room_id: str) -> None:
        try:
            await asyncio.sleep(_CLEANUP_GRACE_SECONDS)
            room = self._rooms.get(room_id)
            if room and not room.connected_users:
                logger.info(
                    "Cleaning up empty room after grace period",
                    extra={"room_id": room_id},
                )
                await self.remove_room(room_id)
        except asyncio.CancelledError:
            pass


room_manager = RoomManager()
