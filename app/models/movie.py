from dataclasses import dataclass
from typing import Optional


@dataclass
class MovieInfo:
    """Movie or TV show data prepared for user output."""

    tmdb_id: int
    title: str
    original_title: Optional[str]
    year: Optional[str]
    media_type: str
    rating: Optional[float]
    overview: Optional[str]
    poster_url: Optional[str]