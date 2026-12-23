from unittest.mock import AsyncMock, patch

import httpx
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.artist import Artist, ArtistSearchResponse

client = TestClient(app)

SEARCH_URL = "/api/v1/artists/search"


def test_search_artist_success():
    mock_response = ArtistSearchResponse(
        query="Queen",
        total=1,
        results=[
            Artist(
                id="0383dadf-2a4e-4d10-a46a-e9e041da8eb3",
                name="Queen",
                type="Group",
                country="GB",
                begin_date="1970-06-27",
                score=100,
            )
        ],
    )

    with patch(
        "app.api.artists.search_artists",
        new_callable=AsyncMock,
        return_value=mock_response,
    ) as mock_search:
        response = client.get(
            SEARCH_URL,
            params={"q": "Queen", "limit": 5},
        )

        mock_search.assert_awaited_once_with("Queen", 5)

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["results"][0]["name"] == "Queen"
    assert data["results"][0]["country"] == "GB"


def test_search_empty_query():
    response = client.get(
        SEARCH_URL,
        params={"q": ""},
    )

    assert response.status_code == 422


def test_search_whitespace_query():
    response = client.get(
        SEARCH_URL,
        params={"q": "   "},
    )

    assert response.status_code == 422


def test_search_invalid_limit():
    response = client.get(
        SEARCH_URL,
        params={"q": "Queen", "limit": 100},
    )

    assert response.status_code == 422


def test_search_negative_limit():
    response = client.get(
        SEARCH_URL,
        params={"q": "Queen", "limit": -1},
    )

    assert response.status_code == 422


def test_search_no_results():
    with patch(
        "app.api.artists.search_artists",
        new_callable=AsyncMock,
        return_value=ArtistSearchResponse(
            query="XYZQWERTY938471",
            total=0,
            results=[],
        ),
    ):
        response = client.get(
            SEARCH_URL,
            params={"q": "XYZQWERTY938471"},
        )

    assert response.status_code == 200
    assert response.json()["results"] == []
    assert response.json()["total"] == 0


def test_musicbrainz_timeout():
    with patch(
        "app.api.artists.search_artists",
        new_callable=AsyncMock,
        side_effect=httpx.ReadTimeout("Timeout"),
    ):
        response = client.get(
            SEARCH_URL,
            params={"q": "Queen"},
        )

    assert response.status_code == 504


def test_musicbrainz_unavailable():
    request = httpx.Request(
        "GET",
        "https://musicbrainz.org/ws/2/artist/",
    )

    error = httpx.HTTPStatusError(
        "Service unavailable",
        request=request,
        response=httpx.Response(503, request=request),
    )

    with patch(
        "app.api.artists.search_artists",
        new_callable=AsyncMock,
        side_effect=error,
    ):
        response = client.get(
            SEARCH_URL,
            params={"q": "Queen"},
        )

    assert response.status_code == 503
