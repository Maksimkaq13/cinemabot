import re
from difflib import SequenceMatcher
from typing import Any, Dict, Optional

import aiohttp

from app.config import TMDB_BASE_URL, TMDB_IMAGE_BASE
from app.models import MovieInfo


async def fetch_json(
    session: aiohttp.ClientSession,
    url: str,
    params: Dict[str, Any],
) -> Dict[str, Any]:
    """Fetch JSON data from the given URL."""
    async with session.get(url, params=params) as response:
        response.raise_for_status()
        return await response.json()


def normalize_title(text: str) -> str:
    """Normalize text for matching."""
    text = text.lower().replace("ё", "е")
    text = re.sub(r"[^0-9a-zа-я]+", " ", text)
    return " ".join(text.split())


def title_score(query: str, candidate: str) -> float:
    """Compute a similarity score between query and candidate."""
    if not query or not candidate:
        return 0.0
    return SequenceMatcher(None, query, candidate).ratio()


async def search_tmdb(
    session: aiohttp.ClientSession,
    api_key: str,
    query: str,
) -> Optional[MovieInfo]:
    """Search TMDB for a movie or TV show and return the best match."""
    search = await fetch_json(
        session,
        f"{TMDB_BASE_URL}/search/multi",
        {
            "api_key": api_key,
            "query": query,
            "language": "en-EN",
            "include_adult": "false",
        },
    )

    results = [
        item
        for item in search.get("results", [])
        if item.get("media_type") in {"movie", "tv"}
    ]
    if not results:
        return None

    normalized_query = normalize_title(query)
    scored = []

    for item in results:
        title = item.get("title") or item.get("name") or ""
        original = item.get("original_title") or item.get("original_name") or ""
        score = max(
            title_score(normalized_query, normalize_title(title)),
            title_score(normalized_query, normalize_title(original)),
        )
        scored.append((score, item))

    scored.sort(
        key=lambda pair: (
            pair[0],
            pair[1].get("vote_count", 0),
            pair[1].get("popularity", 0.0),
        ),
        reverse=True,
    )

    best = scored[0][1]
    media_type = best["media_type"]

    details = await fetch_json(
        session,
        f"{TMDB_BASE_URL}/{media_type}/{best['id']}",
        {
            "api_key": api_key,
            "language": "en-EN",
        },
    )

    title = details.get("title") or details.get("name") or ""
    original_title = details.get("original_title") or details.get("original_name")
    release_date = details.get("release_date") or details.get("first_air_date") or ""
    year = release_date.split("-", 1)[0] if release_date else None
    rating = details.get("vote_average")
    overview = details.get("overview") or None
    poster_path = details.get("poster_path") or best.get("poster_path")
    poster_url = f"{TMDB_IMAGE_BASE}{poster_path}" if poster_path else None

    return MovieInfo(
        tmdb_id=details["id"],
        title=title,
        original_title=original_title,
        year=year,
        media_type=media_type,
        rating=rating,
        overview=overview,
        poster_url=poster_url,
    )