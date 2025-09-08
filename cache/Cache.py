from abc import ABC, abstractmethod
from typing import Optional


class Cache(ABC):
    @abstractmethod
    def get(self, key: int) -> Optional[int]:
        pass

    @abstractmethod
    def _evict(self):
        pass

    @abstractmethod
    def put(self, key: int, value: int):
        pass
