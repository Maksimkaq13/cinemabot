import html
from urllib.parse import quote_plus

from app.config import CAPTION_LIMIT, JUSTWATCH_SEARCH_URL
from app.models import MovieInfo


def build_watch_link(title: str) -> str:
    """Build a link to search for a title on a streaming aggregator."""
    return f"{JUSTWATCH_SEARCH_URL}{quote_plus(title)}"


def format_message(info: MovieInfo) -> str:
    """Format movie data into a Telegram HTML message."""
    title = html.escape(info.title)
    parts = [f"<b>{title}</b>"]

    if info.year:
        parts.append(f"({html.escape(info.year)})")
    if info.original_title and info.original_title != info.title:
        parts.append(f"Original: {html.escape(info.original_title)}")

    media_type = "Movie" if info.media_type == "movie" else "Series"
    parts.append(f"Type: {media_type}")

    if info.rating is not None:
        parts.append(f"Rating: {info.rating:.1f}/10")

    base = "\n".join(parts)
    watch_link = f'<a href="{html.escape(build_watch_link(info.title))}">Watch</a>'
    overview = html.escape(info.overview) if info.overview else ""

    if overview:
        remaining = CAPTION_LIMIT - len(base) - len(watch_link) - 2
        if remaining > 3 and len(overview) > remaining:
            overview = overview[: remaining - 3] + "..."

    pieces = [base]
    if overview:
        pieces.append(overview)
    pieces.append(watch_link)

    text = "\n".join(pieces)
    if len(text) > CAPTION_LIMIT:
        return "\n".join([base, watch_link])

    return text