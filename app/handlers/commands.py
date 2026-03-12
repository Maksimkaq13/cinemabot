import html

from aiogram import Router, types
from aiogram.filters import Command

from app.storage.base import StorageProtocol


async def handle_history(message: types.Message, storage: StorageProtocol) -> None:
    """Send search history to the user."""
    user = message.from_user
    if user is None:
        return

    rows = await storage.get_history(user.id)
    if not rows:
        await message.reply("Search history is empty.")
        return

    lines: list[str] = []
    for i, row in enumerate(rows):
        query = html.escape(row["query"])
        title = row["title"]
        if title:
            lines.append(f"{i + 1}. {query} → {html.escape(title)}")
        else:
            lines.append(f"{i + 1}. {query} → Nothing found")

    await message.reply("\n".join(lines))


async def handle_stats(message: types.Message, storage: StorageProtocol) -> None:
    """Send search statistics to the user."""
    user = message.from_user
    if user is None:
        return

    rows = await storage.get_stats(user.id)
    if not rows:
        await message.reply("Statistics are empty.")
        return

    lines: list[str] = []
    for row in rows:
        title = html.escape(row["title"] or "")
        count = row["cnt"]
        lines.append(f"{title} - {count}")

    await message.reply("\n".join(lines))


def register_command_handlers(router: Router, storage: StorageProtocol) -> None:
    @router.message(Command("start"))
    async def start(message: types.Message) -> None:
        await message.reply(
            "Hi! Send a movie or series title, and I will help you find where to watch it."
        )

    @router.message(Command("help"))
    async def help_cmd(message: types.Message) -> None:
        await message.reply(
            "Commands:\n"
            "/help - help\n"
            "/history - search history\n"
            "/stats - statistics\n"
            "Just send a movie or series title."
        )

    @router.message(Command("history"))
    async def history_cmd(message: types.Message) -> None:
        await handle_history(message, storage)

    @router.message(Command("stats"))
    async def stats_cmd(message: types.Message) -> None:
        await handle_stats(message, storage)