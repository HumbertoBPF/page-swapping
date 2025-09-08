import random
from typing import Optional, Dict

from cache.Cache import Cache


class RandomCache(Cache):
    def __init__(self, cap: int):
        self.cache: Dict[int, int] = {}
        self.cap: int = cap

    def get(self, key: int) -> Optional[int]:
        return self.cache.get(key)

    def _evict(self):
        random_key = random.randint(0, self.cap - 1)
        keys = list(self.cache.keys())
        random_key = keys[random_key]
        # print("Evicted key:", random_key)
        del self.cache[random_key]

    def put(self, key: int, value: int):
        # New key and cache is full
        if (key not in self.cache) and (len(self.cache) == self.cap):
            self._evict()

        self.cache[key] = value
