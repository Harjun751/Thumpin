from enum import Enum

from pydantic import BaseModel


class Source(str, Enum):
    YOUTUBE = "youtube"
    SOUNDCLOUD = "soundcloud"


class Track(BaseModel):
    id: str
    source: Source
    source_id: str
    title: str
    artist: str
    album: str = ""
    duration_ms: int
    thumbnail_url: str
    stream_url: str | None = None


class TrackSearchResult(BaseModel):
    source: Source
    source_id: str
    title: str
    artist: str
    album: str = ""
    duration_ms: int
    thumbnail_url: str
    source_name: str
    source_logo_url: str


class StreamInfo(BaseModel):
    url: str
    format: str
    expires_at: str | None = None
