import asyncio
from unittest.mock import AsyncMock

import httpx
import pytest
from cachetools import TTLCache

from app.schemas.artist import Artist, ArtistSearchResponse
from app.services import artist_cache as service


@pytest.fixture
def source(monkeypatch):
    clock = [0.0]
    cache = TTLCache(
        service.MAX_SEARCHES, service.CACHE_SECONDS, timer=lambda: clock[0]
    )
    monkeypatch.setattr(service, "_cache", cache)
    result = ArtistSearchResponse(
        query="Queen", total=1, results=[Artist(id="1", name="Queen")]
    )
    mock = AsyncMock(return_value=result)
    monkeypatch.setattr(service.musicbrainz, "search_artists", mock)
    return mock, clock


def search(q="Queen", limit=5):
    return asyncio.run(service.search_artists(q, limit))


def test_case_spaces_and_copy(source):
    mock, _ = source
    search(" Queen ").results.clear()
    hit = search("QUEEN")
    assert hit.query == "QUEEN"
    assert hit.results[0].name == "Queen"
    mock.assert_awaited_once_with("Queen", 5)


def test_cache_key(source):
    mock, _ = source
    search("Los   Prisioneros")
    search("los prisioneros")
    search("Los Prisioneros", 10)
    search("Queen")
    assert mock.await_count == 3


def test_expiration(source):
    mock, clock = source
    search()
    clock[0] = 1799
    search()
    assert mock.await_count == 1
    clock[0] = 1800
    search()
    assert mock.await_count == 2


def test_errors_are_not_cached(source):
    mock, _ = source
    response = httpx.Response(503, request=httpx.Request("GET", "https://example.org"))
    mock.side_effect = [
        httpx.HTTPStatusError("busy", request=response.request, response=response),
        mock.return_value,
    ]
    with pytest.raises(httpx.HTTPStatusError):
        search()
    assert search().total == 1
    assert mock.await_count == 2


def test_empty_result(source):
    mock, _ = source
    mock.return_value = ArtistSearchResponse(query="xyz", total=0, results=[])
    assert search("xyz").total == 0
    assert search("xyz").results == []
    assert mock.await_count == 1


def test_concurrent_calls(source):
    mock, _ = source

    async def slow(*args):
        await asyncio.sleep(0)
        return mock.return_value

    async def run():
        return await asyncio.gather(
            service.search_artists("Queen"), service.search_artists("queen")
        )

    mock.side_effect = slow
    first, second = asyncio.run(run())
    assert (first.query, second.query) == ("Queen", "queen")
    assert mock.await_count == 1
