import os
from dataclasses import dataclass
from dotenv import load_dotenv


load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w500"
JUSTWATCH_SEARCH_URL = "https://www.justwatch.com/ru/%D0%BF%D0%BE%D0%B8%D1%81%D0%BA?q="
HISTORY_LIMIT = 10
STATS_LIMIT = 10
CAPTION_LIMIT = 900


@dataclass
class Settings:
    bot_token: str
    tmdb_api_key: str
    db_path: str


def load_settings() -> Settings:
    bot_token = os.getenv("BOT_TOKEN")
    tmdb_api_key = os.getenv("TMDB_API_KEY")
    db_path = os.path.join(BASE_DIR, "cinemabot.db")

    if not bot_token:
        raise RuntimeError("BOT_TOKEN is required")
    if not tmdb_api_key:
        raise RuntimeError("TMDB_API_KEY is required")

    return Settings(
        bot_token=bot_token,
        tmdb_api_key=tmdb_api_key,
        db_path=db_path,
    )