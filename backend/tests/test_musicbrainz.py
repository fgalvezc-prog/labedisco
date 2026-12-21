import asyncio
from unittest.mock import AsyncMock, call, patch

import httpx
import pytest

from app.services import musicbrainz


def make_response(status_code, data=None, headers=None):
    request = httpx.Request(
        "GET",
        "https://musicbrainz.org/ws/2/artist/",
    )

    return httpx.Response(
        status_code=status_code,
        request=request,
        json=data if data is not None else {},
        headers=headers,
    )


@pytest.fixture(autouse=True)
def reset_rate_limit(monkeypatch):
    monkeypatch.setattr(musicbrainz, "_last_request", 0.0)
    monkeypatch.setattr(musicbrainz, "_request_lock", asyncio.Lock())


def test_search_artists_success():
    response = make_response(
        200,
        {
            "count": 1,
            "artists": [
                {
                    "id": "0383dadf-2a4e-4d10-a46a-e9e041da8eb3",
                    "name": "Queen",
                    "sort-name": "Queen",
                    "type": "Group",
                    "country": "GB",
                    "score": 100,
                    "life-span": {
                        "begin": "1970-06-27",
                        "end": None,
                    },
                }
            ],
        },
    )

    with patch(
        "httpx.AsyncClient.get",
        new_callable=AsyncMock,
        return_value=response,
    ) as mock_get:
        result = asyncio.run(musicbrainz.search_artists("Queen", 5))

    assert result.total == 1
    assert result.results[0].name == "Queen"
    assert result.results[0].country == "GB"
    assert result.results[0].begin_date == "1970-06-27"
    assert result.results[0].end_date is None
    assert result.results[0].score == 100
    assert mock_get.await_count == 1


def test_search_no_results():
    response = make_response(
        200,
        {"count": 0, "artists": []},
    )

    with patch(
        "httpx.AsyncClient.get",
        new_callable=AsyncMock,
        return_value=response,
    ):
        result = asyncio.run(musicbrainz.search_artists("XYZQWERTY938471"))

    assert result.total == 0
    assert result.results == []


def test_artist_missing_optional_fields():
    response = make_response(
        200,
        {
            "count": 1,
            "artists": [
                {
                    "id": "test-artist",
                    "name": "Unknown Artist",
                }
            ],
        },
    )

    with patch(
        "httpx.AsyncClient.get",
        new_callable=AsyncMock,
        return_value=response,
    ):
        result = asyncio.run(musicbrainz.search_artists("Unknown Artist"))

    artist = result.results[0]

    assert artist.country is None
    assert artist.begin_date is None
    assert artist.type is None
    assert artist.score is None


@pytest.mark.parametrize("status", [429, 503])
def test_retry_then_success(status):
    responses = [
        make_response(status, headers={"Retry-After": "1"}),
        make_response(200, {"count": 0, "artists": []}),
    ]

    with (
        patch(
            "httpx.AsyncClient.get",
            new_callable=AsyncMock,
            side_effect=responses,
        ) as mock_get,
        patch(
            "app.services.musicbrainz._wait_for_rate_limit",
            new_callable=AsyncMock,
        ),
        patch(
            "asyncio.sleep",
            new_callable=AsyncMock,
        ) as mock_sleep,
    ):
        result = asyncio.run(musicbrainz.search_artists("Queen"))

    assert result.total == 0
    assert mock_get.await_count == 2
    mock_sleep.assert_awaited_once_with(2)


def test_exponential_backoff():
    responses = [
        make_response(503),
        make_response(503),
        make_response(503),
        make_response(200, {"count": 0, "artists": []}),
    ]

    with (
        patch(
            "httpx.AsyncClient.get",
            new_callable=AsyncMock,
            side_effect=responses,
        ) as mock_get,
        patch(
            "app.services.musicbrainz._wait_for_rate_limit",
            new_callable=AsyncMock,
        ),
        patch(
            "asyncio.sleep",
            new_callable=AsyncMock,
        ) as mock_sleep,
    ):
        asyncio.run(musicbrainz.search_artists("Queen"))

    assert mock_get.await_count == 4
    assert mock_sleep.await_args_list == [
        call(2),
        call(4),
        call(8),
    ]


def test_max_retries_exceeded():
    with (
        patch(
            "httpx.AsyncClient.get",
            new_callable=AsyncMock,
            return_value=make_response(503),
        ) as mock_get,
        patch(
            "app.services.musicbrainz._wait_for_rate_limit",
            new_callable=AsyncMock,
        ),
        patch("asyncio.sleep", new_callable=AsyncMock),
        pytest.raises(httpx.HTTPStatusError),
    ):
        asyncio.run(musicbrainz.search_artists("Queen"))

    assert mock_get.await_count == 4


def test_non_retryable_error():
    with (
        patch(
            "httpx.AsyncClient.get",
            new_callable=AsyncMock,
            return_value=make_response(400),
        ) as mock_get,
        pytest.raises(httpx.HTTPStatusError),
    ):
        asyncio.run(musicbrainz.search_artists("Queen"))

    assert mock_get.await_count == 1


def test_rate_limit():
    with (
        patch(
            "app.services.musicbrainz.time.monotonic",
            return_value=100.0,
        ),
        patch.object(
            musicbrainz,
            "_last_request",
            99.5,
        ),
        patch(
            "asyncio.sleep",
            new_callable=AsyncMock,
        ) as mock_sleep,
    ):
        asyncio.run(musicbrainz._wait_for_rate_limit())

    mock_sleep.assert_awaited_once()

    delay = mock_sleep.await_args.args[0]

    assert delay == pytest.approx(musicbrainz.MUSICBRAINZ_REQUEST_INTERVAL - 0.5)
