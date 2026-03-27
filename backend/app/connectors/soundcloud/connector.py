import asyncio
from functools import partial

import yt_dlp

from app.connectors.base import BaseConnector
from app.logging_config import get_logger
from app.models.track import Source, StreamInfo, TrackSearchResult

logger = get_logger(__name__)

_SEARCH_TIMEOUT = 15.0
_STREAM_TIMEOUT = 15.0


class SoundCloudConnector(BaseConnector):
    @property
    def source_name(self) -> str:
        return "SoundCloud"

    @property
    def source_logo_url(self) -> str:
        return "/assets/soundcloud-logo.svg"

    async def search(self, query: str, limit: int = 10) -> list[TrackSearchResult]:
        logger.info("SoundCloud search", extra={"query": query, "limit": limit})
        ydl_opts = {
            "extract_flat": True,
            "quiet": True,
            "no_warnings": True,
        }
        search_url = f"scsearch{limit}:{query}"
        loop = asyncio.get_event_loop()

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = await asyncio.wait_for(
                    loop.run_in_executor(None, partial(ydl.extract_info, search_url, download=False)),
                    timeout=_SEARCH_TIMEOUT,
                )
        except asyncio.TimeoutError:
            logger.warning("SoundCloud search timed out", extra={"query": query})
            return []
        except Exception as exc:
            logger.error("SoundCloud search failed", extra={"query": query, "error": str(exc)})
            return []

        results: list[TrackSearchResult] = []
        for entry in (info or {}).get("entries", []):
            if not entry:
                continue
            # SoundCloud entries may include a webpage_url for stream extraction
            source_id = entry.get("webpage_url") or entry.get("url") or entry.get("id", "")
            results.append(
                TrackSearchResult(
                    source=Source.SOUNDCLOUD,
                    source_id=source_id,
                    title=entry.get("title", "Unknown"),
                    artist=entry.get("uploader") or entry.get("creator") or "Unknown",
                    album=entry.get("album") or "",
                    duration_ms=int(entry.get("duration") or 0) * 1000,
                    thumbnail_url=entry.get("thumbnail") or "",
                    source_name=self.source_name,
                    source_logo_url=self.source_logo_url,
                )
            )

        logger.info(
            "SoundCloud search completed",
            extra={"query": query, "result_count": len(results)},
        )
        return results

    async def get_stream_url(self, source_id: str) -> StreamInfo:
        logger.info("SoundCloud stream URL extraction", extra={"source_id": source_id})
        ydl_opts = {
            "format": "bestaudio/best",
            "quiet": True,
            "no_warnings": True,
        }
        loop = asyncio.get_event_loop()

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = await asyncio.wait_for(
                    loop.run_in_executor(None, partial(ydl.extract_info, source_id, download=False)),
                    timeout=_STREAM_TIMEOUT,
                )
        except asyncio.TimeoutError:
            raise RuntimeError(f"SoundCloud stream extraction timed out for {source_id}")
        except Exception as exc:
            raise RuntimeError(f"SoundCloud stream extraction failed for {source_id}: {exc}") from exc

        stream_url = info.get("url") or ""
        if not stream_url:
            for fmt in reversed(info.get("formats", [])):
                if fmt.get("url"):
                    stream_url = fmt["url"]
                    break

        if not stream_url:
            raise RuntimeError(f"No stream URL found for SoundCloud track {source_id}")

        logger.info("SoundCloud stream URL extracted", extra={"source_id": source_id})
        return StreamInfo(
            url=stream_url,
            format=info.get("ext", "unknown"),
            expires_at=None,
        )
