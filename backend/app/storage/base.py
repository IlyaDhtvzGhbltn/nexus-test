from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncIterator


@dataclass(frozen=True)
class StoredBlob:

    key: str
    size: int
    sha256: str


class IStorageProvider(ABC):

    @abstractmethod
    async def upload_file(self, key: str, stream: AsyncIterator[bytes]) -> StoredBlob:
        ...

    @abstractmethod
    def download_file(self, key: str) -> AsyncIterator[bytes]:
        ...

    @abstractmethod
    async def exists(self, key: str) -> bool:
        ...

    @abstractmethod
    async def delete_file(self, key: str) -> None:
        ...
