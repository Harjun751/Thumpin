from abc import ABC, abstractmethod

from app.models.track import StreamInfo, TrackSearchResult


class BaseConnector(ABC):
    @property
    @abstractmethod
    def source_name(self) -> str: ...

    @property
    @abstractmethod
    def source_logo_url(self) -> str: ...

    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> list[TrackSearchResult]: ...

    @abstractmethod
    async def get_stream_url(self, source_id: str) -> StreamInfo: ...
