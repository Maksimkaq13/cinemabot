from aiogram import Bot, Dispatcher, Router

from app.handlers.commands import register_command_handlers
from app.handlers.search import register_search_handlers
from app.storage.base import StorageProtocol


def create_bot(token: str) -> Bot:
    """Create a Telegram bot instance."""
    return Bot(token=token)


def create_dispatcher(
    api_key: str,
    storage: StorageProtocol,
) -> Dispatcher:
    """Configure dispatcher with all handlers."""
    dispatcher = Dispatcher()
    router = Router()

    register_command_handlers(router, storage)
    register_search_handlers(router, dispatcher, api_key, storage)

    dispatcher.include_router(router)
    return dispatcher