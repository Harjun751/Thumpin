from abc import ABC, abstractmethod

from app.models.track import StreamInfo, TrackSearchResult


class BaseConnector(ABC):
    @property
    @abstractmethod
    def source_name(self) -> str:
        """Display name shown in search results, e.g. 'YouTube'."""
        ...

    @property
    @abstractmethod
    def source_logo_url(self) -> str:
        """Path to the source logo asset, e.g. '/assets/youtube-logo.svg'."""
        ...

    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> list[TrackSearchResult]:
        """Search for tracks matching the query on this source."""
        ...

    @abstractmethod
    async def get_stream_url(self, source_id: str) -> StreamInfo:
        """Extract the direct audio stream URL for a track by its source ID."""
        ...
