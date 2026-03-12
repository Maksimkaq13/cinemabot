from typing import Any, Optional, Protocol


class StorageProtocol(Protocol):
    async def initialize(self) -> None:
        ...

    async def log_search(
        self,
        user_id: int,
        query: str,
        tmdb_id: Optional[int],
        title: Optional[str],
    ) -> None:
        ...

    async def get_history(self, user_id: int) -> list[Any]:
        ...

    async def get_stats(self, user_id: int) -> list[Any]:
        ...