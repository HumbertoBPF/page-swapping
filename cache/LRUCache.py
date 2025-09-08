from typing import Optional, Dict, Tuple

from cache.Cache import Cache


class LinkedListNode:
    def __init__(self, value: int):
        self.value: int = value
        self.next: Optional['LinkedListNode'] = None
        self.previous: Optional['LinkedListNode'] = None


class LRUCache(Cache):
    def __init__(self, cap: int):
        self.cache: Dict[int, Tuple[int, LinkedListNode]] = {}
        self.cap: int = cap
        self.head: Optional[LinkedListNode] = None
        self.tail: Optional[LinkedListNode] = None

    def _traverse_doubly_linked_list(self):
        current_node = self.head
        print("Starting traversal ==============================================================")

        while current_node is not None:
            print("key = ", current_node.value)
            current_node = current_node.next

    def get(self, key: int) -> Optional[int]:
        if key in self.cache:
            self._update_existing_key_in_doubly_linked_list(key=key)
            value, _ = self.cache[key]
            return value

        return None

    def _evict(self):
        evicted_node = self.head
        evicted_key = evicted_node.value

        next_node = evicted_node.next

        # Detach the evicted node from the doubly linked list
        evicted_node.next = None

        # Replace the head of the doubly linked list
        self.head = next_node

        if next_node is not None:
            next_node.previous = None

        # print("Evicted key:", evicted_key)
        # Remove from the hash map
        del self.cache[evicted_key]

    def _update_existing_key_in_doubly_linked_list(self, key: int) -> LinkedListNode:
        # Find target node
        _, target_node = self.cache[key]

        # Place the target node at the tail of the doubly linked list if it is not already there
        if target_node.value != self.tail.value:
            # Move the target node to the end of the doubly linked list
            previous_node = target_node.previous
            next_node = target_node.next

            # Detach target node from the linked list
            target_node.previous = None
            target_node.next = None

            # Target node is the head
            if previous_node is None:
                self.head = next_node
                next_node.previous = None
            else:
                previous_node.next = next_node
                next_node.previous = previous_node

            # Place the target node at the tail of the doubly linked list
            old_tail = self.tail
            old_tail.next = target_node
            target_node.previous = old_tail
            self.tail = target_node

        return target_node

    def _insert_key_in_doubly_linked_list(self, key: int) -> LinkedListNode:
        linked_list_node = LinkedListNode(value=key)

        if len(self.cache) == 0:
            # Insert the first entry
            self.head = linked_list_node
            self.tail = linked_list_node
        else:
            # The new node goes at the end of the doubly linked list
            old_tail = self.tail
            old_tail.next = linked_list_node
            linked_list_node.previous = old_tail
            self.tail = linked_list_node

        return linked_list_node

    def put(self, key: int, value: int):
        # Existing key
        if key in self.cache:
            node = self._update_existing_key_in_doubly_linked_list(key=key)
            self.cache[key] = (value, node)
        # New key
        else:
            if len(self.cache) == self.cap:
                # Eviction policy
                self._evict()

            node = self._insert_key_in_doubly_linked_list(key=key)
            self.cache[key] = (value, node)
