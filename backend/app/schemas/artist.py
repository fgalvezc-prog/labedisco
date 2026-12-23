from pydantic import BaseModel


class Artist(BaseModel):
    id: str
    name: str
    sort_name: str | None = None
    type: str | None = None
    country: str | None = None
    begin_date: str | None = None
    end_date: str | None = None
    disambiguation: str | None = None
    score: int | None = None


class ArtistSearchResponse(BaseModel):
    query: str
    total: int
    results: list[Artist]
