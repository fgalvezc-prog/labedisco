"""Process-local cache for a single asyncio event loop."""

import asyncio
import logging
from contextvars import ContextVar
from weakref import WeakValueDictionary

from cachetools import TTLCache

from app.schemas.artist import ArtistSearchResponse
from app.services import musicbrainz

logger = logging.getLogger("uvicorn.error")
cache_status: ContextVar[str | None] = ContextVar("artist_cache_status", default=None)
CACHE_SECONDS = 30 * 60
MAX_SEARCHES = 500
Key = tuple[str, int]

_cache = TTLCache(maxsize=MAX_SEARCHES, ttl=CACHE_SECONDS)
_locks: WeakValueDictionary[Key, asyncio.Lock] = WeakValueDictionary()


async def search_artists(query: str, limit: int = 10) -> ArtistSearchResponse:
    clean = " ".join(query.split())
    key = (clean.lower(), limit)
    # Only identical concurrent searches need to wait for one another.
    lock = _locks.setdefault(key, asyncio.Lock())
    async with lock:
        result = _cache.get(key)
        if result is None:
            logger.info("Artist cache MISS | limit=%d", limit)
            result = await musicbrainz.search_artists(clean, limit)
            _cache[key] = result
            cache_status.set("MISS")
        else:
            cache_status.set("HIT")
            logger.info("Artist cache HIT | limit=%d", limit)

        # Keep the caller's spelling and isolate mutable nested model data.
        return result.model_copy(update={"query": query.strip()}, deep=True)
