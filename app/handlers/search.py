import aiohttp
from aiogram import Dispatcher, Router, types

from app.services.formatter import format_message
from app.services.tmdb import search_tmdb
from app.storage.base import StorageProtocol


async def handle_query(
    message: types.Message,
    session: aiohttp.ClientSession,
    api_key: str,
    storage: StorageProtocol,
) -> None:
    """Handle user query and respond with movie info."""
    query = (message.text or "").strip()
    if not query or query.startswith("/"):
        return

    try:
        info = await search_tmdb(session, api_key, query)
    except aiohttp.ClientResponseError as e:
        print("ClientResponseError:", repr(e))
        await message.reply(f"Failed to fetch data: {e.status}")
        return
    except aiohttp.ClientError as e:
        print("ClientError:", repr(e))
        await message.reply("Network error. Try again later.")
        return
    except Exception as e:
        print("Unexpected error:", repr(e))
        await message.reply("Unexpected error.")
        return

    user = message.from_user
    if user is None:
        return

    await storage.log_search(
        user_id=user.id,
        query=query,
        tmdb_id=info.tmdb_id if info else None,
        title=info.title if info else None,
    )

    if info is None:
        await message.reply("Nothing found. Try another title.")
        return

    text = format_message(info)
    if info.poster_url:
        await message.answer_photo(info.poster_url, caption=text, parse_mode="HTML")
    else:
        await message.reply(text, parse_mode="HTML", disable_web_page_preview=False)


def register_search_handlers(
    router: Router,
    dispatcher: Dispatcher,
    api_key: str,
    storage: StorageProtocol,
) -> None:
    @router.message()
    async def text_handler(message: types.Message) -> None:
        session = dispatcher["session"]
        await handle_query(message, session, api_key, storage)