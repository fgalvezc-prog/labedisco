import httpx

from fastapi import APIRouter, HTTPException, Query

from app.schemas.artist import ArtistSearchResponse
from app.services.musicbrainz import search_artists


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
        return await search_artists(query, limit)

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
