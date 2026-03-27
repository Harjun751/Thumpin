import asyncio

from app.connectors.base import BaseConnector
from app.logging_config import get_logger
from app.models.track import Source, TrackSearchResult

logger = get_logger(__name__)


class ConnectorRegistry:
    def __init__(self) -> None:
        self._connectors: list[BaseConnector] = []

    def register(self, connector: BaseConnector) -> None:
        self._connectors.append(connector)
        logger.info("Connector registered", extra={"source": connector.source_name})

    async def search_all(self, query: str, limit: int = 10) -> list[TrackSearchResult]:
        if not self._connectors:
            return []

        tasks = [c.search(query, limit) for c in self._connectors]
        results_per_connector = await asyncio.gather(*tasks, return_exceptions=True)

        combined: list[TrackSearchResult] = []
        for connector, result in zip(self._connectors, results_per_connector):
            if isinstance(result, Exception):
                logger.error(
                    "Connector search error",
                    extra={"source": connector.source_name, "error": str(result)},
                )
                continue
            combined.extend(result)

        logger.info(
            "Aggregated search completed",
            extra={"query": query, "total_results": len(combined)},
        )
        return combined

    def get_connector_for_source(self, source: Source) -> BaseConnector | None:
        for connector in self._connectors:
            if connector.source_name.lower() == source.value:
                return connector
        return None


connector_registry = ConnectorRegistry()
