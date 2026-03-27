import asyncio
from functools import partial

import yt_dlp

from app.connectors.base import BaseConnector
from app.logging_config import get_logger
from app.models.track import Source, StreamInfo, TrackSearchResult

logger = get_logger(__name__)

_SEARCH_TIMEOUT = 15.0
_STREAM_TIMEOUT = 15.0


class YouTubeConnector(BaseConnector):
    @property
    def source_name(self) -> str:
        return "YouTube"

    @property
    def source_logo_url(self) -> str:
        return "/assets/youtube-logo.svg"

    async def search(self, query: str, limit: int = 10) -> list[TrackSearchResult]:
        logger.info("YouTube search", extra={"query": query, "limit": limit})
        ydl_opts = {
            "extract_flat": True,
            "quiet": True,
            "no_warnings": True,
        }
        search_url = f"ytsearch{limit}:{query}"
        loop = asyncio.get_event_loop()

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = await asyncio.wait_for(
                    loop.run_in_executor(None, partial(ydl.extract_info, search_url, download=False)),
                    timeout=_SEARCH_TIMEOUT,
                )
        except asyncio.TimeoutError:
            logger.warning("YouTube search timed out", extra={"query": query})
            return []
        except Exception as exc:
            logger.error("YouTube search failed", extra={"query": query, "error": str(exc)})
            return []

        results: list[TrackSearchResult] = []
        for entry in (info or {}).get("entries", []):
            if not entry:
                continue
            results.append(
                TrackSearchResult(
                    source=Source.YOUTUBE,
                    source_id=entry.get("id", ""),
                    title=entry.get("title", "Unknown"),
                    artist=entry.get("uploader") or entry.get("channel") or "Unknown",
                    album="",
                    duration_ms=int(entry.get("duration") or 0) * 1000,
                    thumbnail_url=entry.get("thumbnail") or "",
                    source_name=self.source_name,
                    source_logo_url=self.source_logo_url,
                )
            )

        logger.info("YouTube search completed", extra={"query": query, "result_count": len(results)})
        return results

    async def get_stream_url(self, source_id: str) -> StreamInfo:
        logger.info("YouTube stream URL extraction", extra={"source_id": source_id})
        ydl_opts = {
            "format": "bestaudio/best",
            "quiet": True,
            "no_warnings": True,
        }
        url = f"https://www.youtube.com/watch?v={source_id}"
        loop = asyncio.get_event_loop()

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = await asyncio.wait_for(
                    loop.run_in_executor(None, partial(ydl.extract_info, url, download=False)),
                    timeout=_STREAM_TIMEOUT,
                )
        except asyncio.TimeoutError:
            raise RuntimeError(f"YouTube stream extraction timed out for {source_id}")
        except Exception as exc:
            raise RuntimeError(f"YouTube stream extraction failed for {source_id}: {exc}") from exc

        stream_url = info.get("url") or ""
        if not stream_url:
            # Some formats nest the URL in `formats`
            for fmt in reversed(info.get("formats", [])):
                if fmt.get("url"):
                    stream_url = fmt["url"]
                    break

        if not stream_url:
            raise RuntimeError(f"No stream URL found for YouTube video {source_id}")

        logger.info("YouTube stream URL extracted", extra={"source_id": source_id})
        return StreamInfo(
            url=stream_url,
            format=info.get("ext", "unknown"),
            expires_at=None,
        )
