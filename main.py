import random
from typing import Tuple, List

import matplotlib.pyplot as plt

from cache.Cache import Cache
from cache.FifoCache import FifoCache
from cache.LRUCache import LRUCache
from cache.RandomCache import RandomCache

sot = {}
MIN_KEY = 0
MAX_KEY = 10000


def access(cache: Cache, key: int) -> Tuple[int, bool]:
    value_from_cache = cache.get(key)

    if value_from_cache is None:
        value_from_sot = sot.get(key)

        if value_from_sot is not None:
            cache.put(key=key, value=value_from_sot)

        # print("Cache miss: key =", key, "value =", value_from_sot)
        return value_from_sot, False

    # print("Cache hit: key =", key, "value =", value_from_cache)
    return value_from_cache, True


def sample_execution_for_cache(cache: Cache):
    access(cache=cache, key=0)
    access(cache=cache, key=1)
    access(cache=cache, key=2)
    access(cache=cache, key=0)
    access(cache=cache, key=1)
    access(cache=cache, key=3)
    access(cache=cache, key=0)
    access(cache=cache, key=3)
    access(cache=cache, key=1)
    access(cache=cache, key=2)
    access(cache=cache, key=1)


def sample_execution_for_fifo_cache(cap: int):
    fifo_cache = FifoCache(cap=cap)
    sample_execution_for_cache(cache=fifo_cache)


def sample_execution_for_random_cache(cap: int):
    random_cache = RandomCache(cap=cap)
    sample_execution_for_cache(cache=random_cache)


def sample_execution_for_lru_cache(cap: int):
    lru_cache = LRUCache(cap=cap)
    sample_execution_for_cache(cache=lru_cache)


def initialize_sot():
    for i in range(MIN_KEY - 1, MAX_KEY):
        sot[i] = i


def get_unique_keys(n: int) -> List[int]:
    """
    Select n keys randomly from the SOT hash map
    :param n: number of unique keys that must be selected
    :return: a list with n keys randomly selected from the SOT
    """
    key_subset = set()

    while len(key_subset) < n:
        key_subset.add(random.randint(MIN_KEY, MAX_KEY + 1))

    return list(key_subset)


def random_workload(workload_size: int) -> List[int]:
    """
    Generates a workload with the specified number of items such that:

    - 100 keys are selected from the SOT.
    - workload_size items are randomly selected from the subset above to be part of the workload.
    :param workload_size: number of the item in the workload.
    :return: a workload like the above.
    """
    # Select 100 items from the SOT
    hundred_unique_keys = get_unique_keys(n=100)
    # The workload must contain keys selected randomly from the subset above
    return [hundred_unique_keys[random.randint(0, 99)] for _ in range(workload_size)]


def twenty_eighty_workload(workload_size: int) -> List[int]:
    """
    Generates a 20-80 workload with the specified size. This workload selects 100 keys from the SOT such that 80% of the
    items correspond to 20% of the selected keys and the remaining 20% of the workload correspond to 80% of the selected
    keys.
    :param workload_size: number of the item in the workload.
    :return: a workload like the above.
    """
    # Select 100 items from the SOT
    hundred_unique_keys = get_unique_keys(n=100)

    # Split the dataset such that we have one subset with 20% and another one with 80%
    twenty_percent_keys = hundred_unique_keys[0:20]
    eighty_percent_keys = hundred_unique_keys[21:100]

    # The 80% of the workload keys must correspond to 20% of the selected keys, and the remaining 20%
    # must correspond to 80% of the keys.
    workload = ([random.choice(eighty_percent_keys) for _ in range(0, int(0.2 * workload_size))] +
                [random.choice(twenty_percent_keys) for _ in range(int(0.2 * workload_size), workload_size)])

    random.shuffle(workload)
    return workload


def loop_workload(size_loop: int, number_loops: int) -> List[int]:
    """
    Generates a workload looping through the size_loop first keys of the SOT number_loops times. For size_loop = 50 and
    number_loops = 200, the resulting workload is something like [0, 1, 2, ..., 49, 0, 1, 2, ..., 49, 0, 1, ...].
    :param size_loop: the number of items the loops iterates over.
    :param number_loops: the number of loops within the resulting workload.
    :return: The looping workload described above.
    """
    return [j for _ in range(0, number_loops) for j in range(0, size_loop)]


def process_workload(cache: Cache, workload: List[int]) -> float:
    """
    Accesses all the items in the workload list, trying to fetch it from the cache.
    :param cache: cache instance to be used
    :param workload: list of items that will try to be fetched from the cache
    :return: hit ratio obtained when processing the items from the workload
    """
    hits = 0
    misses = 0

    for item in workload:
        _, cache_hit = access(cache=cache, key=item)

        if cache_hit:
            hits += 1
        else:
            misses += 1

    return hits / (hits + misses)


def experiment_with_workload(workload: List[int], plot_title: str):
    """
    Processes the workload using three eviction policies:

    - FIFO policy
    - Random policy
    - LRU policy

    The cache size varies from 1 to 100 for this experiment to demonstrate how the cache hit ratio is affected by this +
    the chosen policy. A plot with the results is displayed at the end of the run.
    :param workload: workload with the items to be accessed
    :param plot_title: title for the plot with the results of the experiment
    """
    fifo_cache_hit_values = []
    random_cache_hit_values = []
    lru_cache_hit_values = []
    cap_values = []

    for cap in range(1, 101):
        print("Process workloads with cap =", cap)
        cap_values.append(cap)

        # Test with FIFO cache
        fifo_cache = FifoCache(cap=cap)
        fifo_cache_hit_values.append(process_workload(cache=fifo_cache, workload=workload))

        # Test with random cache
        random_cache = RandomCache(cap=cap)
        random_cache_hit_values.append(process_workload(cache=random_cache, workload=workload))

        # Test with LRU cache
        lru_cache = LRUCache(cap=cap)
        lru_cache_hit_values.append(process_workload(cache=lru_cache, workload=workload))

    # Plot the results
    fig, ax = plt.subplots()
    ax.plot(cap_values, fifo_cache_hit_values, color="red", label="FIFO")
    ax.plot(cap_values, random_cache_hit_values, color="blue", label="Random")
    ax.plot(cap_values, lru_cache_hit_values, color="green", label="LRU")
    ax.legend()
    ax.set_title(plot_title)
    ax.set_xlabel("Cache size")
    ax.set_ylabel("Cache hit ratio")
    plt.show()


if __name__ == "__main__":
    initialize_sot()

    experiment_with_workload(workload=random_workload(workload_size=10000), plot_title="Random workload")
    experiment_with_workload(workload=twenty_eighty_workload(workload_size=10000), plot_title="Twenty-eighty workload")
    experiment_with_workload(workload=loop_workload(size_loop=50, number_loops=200), plot_title="Loop workload")
