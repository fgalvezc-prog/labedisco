import asyncio
import time

import httpx

from app.core.config import (
    MUSICBRAINZ_BASE_URL,
    MUSICBRAINZ_USER_AGENT,
    MUSICBRAINZ_TIMEOUT,
    MUSICBRAINZ_REQUEST_INTERVAL,
)
from app.schemas.artist import Artist, ArtistSearchResponse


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


async def search_artists(
    query: str,
    limit: int = 10,
) -> ArtistSearchResponse:

    headers = {
        "User-Agent": MUSICBRAINZ_USER_AGENT,
        "Accept": "application/json",
    }

    escaped_query = query.replace("\\", "\\\\").replace('"', '\\"')

    params = {
        "query": f'artist:"{escaped_query}"',
        "fmt": "json",
        "limit": limit,
    }

    async with httpx.AsyncClient(
        timeout=MUSICBRAINZ_TIMEOUT,
        headers=headers,
    ) as client:
        await _wait_for_rate_limit()

        response = await client.get(
            f"{MUSICBRAINZ_BASE_URL}/artist/",
            params=params,
        )

        response.raise_for_status()
        data = response.json()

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
