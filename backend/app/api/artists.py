import httpx
from fastapi import APIRouter, HTTPException, Query, Response

from app.schemas.artist import ArtistSearchResponse
from app.services.artist_cache import cache_status, search_artists

router = APIRouter(
    prefix="/api/v1/artists",
    tags=["Artists"],
)


@router.get(
    "/search",
    response_model=ArtistSearchResponse,
    summary="Search musical artists",
)
async def search_artist(
    response: Response,
    q: str = Query(
        ...,
        min_length=1,
        max_length=100,
        description="Artist name",
    ),
    limit: int = Query(
        10,
        ge=1,
        le=25,
        description="Maximum number of results",
    ),
):
    query = q.strip()

    if not query:
        raise HTTPException(
            status_code=422,
            detail="Artist name cannot be empty.",
        )

    try:
        token = cache_status.set(None)
        try:
            result = await search_artists(query, limit)
            status = cache_status.get()
        finally:
            cache_status.reset(token)
        if status:
            response.headers["X-Cache"] = status
        response.headers["Cache-Control"] = "no-store"
        return result

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="MusicBrainz request timed out.",
        )

    except httpx.HTTPStatusError as exc:
        if exc.response.status_code in (429, 503):
            raise HTTPException(
                status_code=503,
                detail="MusicBrainz is temporarily unavailable.",
            )

        raise HTTPException(
            status_code=502,
            detail="MusicBrainz returned an error.",
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to MusicBrainz.",
        )

    except (ValueError, KeyError, TypeError, AttributeError):
        raise HTTPException(
            status_code=502,
            detail="Invalid response from MusicBrainz.",
        )
