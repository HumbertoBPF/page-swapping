import queue
from typing import Optional, Dict

from cache.Cache import Cache


class FifoCache(Cache):
    def __init__(self, cap: int):
        self.cache: Dict[int, int] = {}
        self.queue = queue.Queue(maxsize=cap)
        self.cap: int = cap

    def get(self, key: int) -> Optional[int]:
        return self.cache.get(key)

    def _evict(self):
        key_to_drop = self.queue.get()
        # print("Evicted key:", key_to_drop)
        del self.cache[key_to_drop]

    def put(self, key: int, value: int):
        # New key and cache is full
        if (key not in self.cache) and (len(self.cache) == self.cap):
            self._evict()

        self.queue.put(item=key)
        self.cache[key] = value
