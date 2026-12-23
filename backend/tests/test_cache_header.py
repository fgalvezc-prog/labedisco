from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from app.main import app
from app.schemas.artist import ArtistSearchResponse
from app.services import artist_cache


def test_cache_header_and_cors(monkeypatch):
    upstream = AsyncMock(
        return_value=ArtistSearchResponse(query="Queen", total=0, results=[])
    )
    monkeypatch.setattr(artist_cache.musicbrainz, "search_artists", upstream)
    monkeypatch.setattr(artist_cache, "_cache", {})
    with TestClient(app) as client:
        for query, expected in [("Queen", "MISS"), ("queen", "HIT")]:
            response = client.get(
                "/api/v1/artists/search",
                params={"q": query},
                headers={"Origin": "http://localhost:3000"},
            )
            assert response.status_code == 200
            assert response.headers["X-Cache"] == expected
            assert (
                "x-cache" in response.headers["access-control-expose-headers"].lower()
            )
            assert response.json() == {"query": query, "total": 0, "results": []}
    upstream.assert_awaited_once_with("Queen", 10)
