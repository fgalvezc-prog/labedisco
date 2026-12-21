import asyncio
import logging
import time

import httpx

from app.core.config import (
    MUSICBRAINZ_BASE_URL,
    MUSICBRAINZ_USER_AGENT,
    MUSICBRAINZ_TIMEOUT,
    MUSICBRAINZ_REQUEST_INTERVAL,
    MUSICBRAINZ_MAX_RETRIES,
    MUSICBRAINZ_BACKOFF_FACTOR,
    MUSICBRAINZ_MAX_RETRY_DELAY,
)
from app.schemas.artist import Artist, ArtistSearchResponse


logger = logging.getLogger("uvicorn.error")

_request_lock = asyncio.Lock()
_last_request = 0.0


async def _wait_for_rate_limit() -> None:
    global _last_request

    async with _request_lock:
        elapsed = time.monotonic() - _last_request
        delay = MUSICBRAINZ_REQUEST_INTERVAL - elapsed

        if delay > 0:
            await asyncio.sleep(delay)

        _last_request = time.monotonic()


async def _request_musicbrainz(
    endpoint: str,
    params: dict,
) -> dict:

    headers = {
        "User-Agent": MUSICBRAINZ_USER_AGENT,
        "Accept": "application/json",
    }

    async with httpx.AsyncClient(
        timeout=MUSICBRAINZ_TIMEOUT,
        headers=headers,
    ) as client:
        for attempt in range(MUSICBRAINZ_MAX_RETRIES + 1):
            await _wait_for_rate_limit()

            response = await client.get(
                f"{MUSICBRAINZ_BASE_URL}/{endpoint}/",
                params=params,
            )

            logger.info(
                "MusicBrainz request | Status: %s | Attempt: %s",
                response.status_code,
                attempt + 1,
            )

            if response.status_code in (429, 503):
                if attempt >= MUSICBRAINZ_MAX_RETRIES:
                    response.raise_for_status()

                delay = MUSICBRAINZ_BACKOFF_FACTOR * (2**attempt)

                retry_after = response.headers.get("Retry-After")

                if retry_after is not None:
                    if not retry_after.isdigit():
                        response.raise_for_status()

                    delay = max(delay, int(retry_after))

                if delay > MUSICBRAINZ_MAX_RETRY_DELAY:
                    response.raise_for_status()

                logger.warning(
                    "MusicBrainz unavailable. Retrying in %s seconds.",
                    delay,
                )

                await asyncio.sleep(delay)
                continue

            response.raise_for_status()

            return response.json()

    raise RuntimeError("Unexpected MusicBrainz request state")


async def search_artists(
    query: str,
    limit: int = 10,
) -> ArtistSearchResponse:

    escaped_query = query.replace("\\", "\\\\").replace('"', '\\"')

    params = {
        "query": f'artist:"{escaped_query}"',
        "fmt": "json",
        "limit": limit,
    }

    data = await _request_musicbrainz(
        endpoint="artist",
        params=params,
    )

    artists = []

    for item in data["artists"]:
        life_span = item.get("life-span") or {}

        artist = Artist(
            id=item["id"],
            name=item["name"],
            sort_name=item.get("sort-name"),
            type=item.get("type"),
            country=item.get("country"),
            begin_date=life_span.get("begin"),
            end_date=life_span.get("end"),
            disambiguation=item.get("disambiguation"),
            score=item.get("score"),
        )

        artists.append(artist)

    return ArtistSearchResponse(
        query=query,
        total=data["count"],
        results=artists,
    )
