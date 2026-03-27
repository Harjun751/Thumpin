from datetime import datetime, timezone

from pydantic import BaseModel, Field

from app.models.track import Track


class PlaybackState(BaseModel):
    is_playing: bool = False
    position_ms: int = 0
    last_sync_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class Room(BaseModel):
    room_id: str
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    current_track: Track | None = None
    playback: PlaybackState = Field(default_factory=PlaybackState)
    queue: list[Track] = Field(default_factory=list)
    connected_users: set[str] = Field(default_factory=set)

    model_config = {"arbitrary_types_allowed": True}
