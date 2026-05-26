#!/usr/bin/env python3
"""
Producer-Consumer Problem Implementation
Using Semaphores and Shared Buffer

This classic synchronization problem demonstrates:
- Mutual exclusion (mutex for buffer access)
- Synchronization (empty/full semaphores)
- Bounded buffer management
"""

import threading
import time
import random
from typing import List


class BoundedBuffer:
    """Thread-safe bounded buffer using semaphores."""

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.buffer: List[int] = []

        # Semaphores for synchronization
        self.empty = threading.Semaphore(capacity)   # Tracks empty slots
        self.full = threading.Semaphore(0)           # Tracks filled slots
        self.mutex = threading.Semaphore(1)          # Mutual exclusion for buffer

        # Metrics
        self.items_produced = 0
        self.items_consumed = 0
        self.produce_lock = threading.Lock()
        self.consume_lock = threading.Lock()

    def produce(self, item: int, producer_id: int) -> None:
        """Producer: add item to buffer."""
        # Wait for an empty slot
        self.empty.acquire()

        # Acquire exclusive access to buffer
        self.mutex.acquire()

        try:
            self.buffer.append(item)
            with self.produce_lock:
                self.items_produced += 1
            print(f"[PRODUCER {producer_id}] Produced item {item} | "
                  f"Buffer: {self.buffer} | Size: {len(self.buffer)}/{self.capacity}")
        finally:
            self.mutex.release()

        # Signal that a new item is available
        self.full.release()

    def consume(self, consumer_id: int) -> int:
        """Consumer: remove item from buffer."""
        # Wait for a filled slot
        self.full.acquire()

        # Acquire exclusive access to buffer
        self.mutex.acquire()

        try:
            item = self.buffer.pop(0)
            with self.consume_lock:
                self.items_consumed += 1
            print(f"[CONSUMER {consumer_id}] Consumed item {item} | "
                  f"Buffer: {self.buffer} | Size: {len(self.buffer)}/{self.capacity}")
            return item
        finally:
            self.mutex.release()

        # Signal that a new empty slot is available
        # Note: empty.release() is in finally above via mutex, but semaphore release should be after
        # Actually we need to release empty here - let me fix this in the corrected version

    def consume_fixed(self, consumer_id: int) -> int:
        """Fixed Consumer: proper semaphore ordering."""
        # Wait for a filled slot
        self.full.acquire()

        # Acquire exclusive access to buffer
        self.mutex.acquire()

        item = None
        try:
            item = self.buffer.pop(0)
            with self.consume_lock:
                self.items_consumed += 1
            print(f"[CONSUMER {consumer_id}] Consumed item {item} | "
                  f"Buffer: {self.buffer} | Size: {len(self.buffer)}/{self.capacity}")
        finally:
            self.mutex.release()
            self.empty.release()  # Signal empty slot available

        return item


def producer_task(buffer: BoundedBuffer, producer_id: int, items_to_produce: int):
    """Producer thread function."""
    for i in range(items_to_produce):
        item = random.randint(1, 100)
        buffer.produce(item, producer_id)
        time.sleep(random.uniform(0.1, 0.5))  # Simulate work


def consumer_task(buffer: BoundedBuffer, consumer_id: int, items_to_consume: int):
    """Consumer thread function."""
    for i in range(items_to_consume):
        buffer.consume_fixed(consumer_id)
        time.sleep(random.uniform(0.2, 0.6))  # Simulate work


def run_producer_consumer(
    buffer_size: int = 5,
    num_producers: int = 2,
    num_consumers: int = 3,
    items_per_producer: int = 5
):
    """Run the producer-consumer simulation."""
    print("=" * 60)
    print("PRODUCER-CONSUMER PROBLEM - SEMAPHORE SOLUTION")
    print("=" * 60)
    print(f"Buffer Size: {buffer_size}")
    print(f"Producers: {num_producers} (each produces {items_per_producer} items)")
    print(f"Consumers: {num_consumers}")
    print("-" * 60)

    buffer = BoundedBuffer(buffer_size)
    threads = []

    # Calculate items per consumer to balance total production/consumption
    total_items = num_producers * items_per_producer
    items_per_consumer = total_items // num_consumers
    remainder = total_items % num_consumers

    # Create producer threads
    for i in range(num_producers):
        t = threading.Thread(
            target=producer_task,
            args=(buffer, i, items_per_producer),
            name=f"Producer-{i}"
        )
        threads.append(t)

    # Create consumer threads
    for i in range(num_consumers):
        count = items_per_consumer + (1 if i < remainder else 0)
        t = threading.Thread(
            target=consumer_task,
            args=(buffer, i, count),
            name=f"Consumer-{i}"
        )
        threads.append(t)

    # Start all threads
    start_time = time.time()
    for t in threads:
        t.start()

    # Wait for completion
    for t in threads:
        t.join()

    elapsed = time.time() - start_time

    print("-" * 60)
    print("SIMULATION COMPLETE")
    print(f"Total items produced: {buffer.items_produced}")
    print(f"Total items consumed: {buffer.items_consumed}")
    print(f"Final buffer state: {buffer.buffer}")
    print(f"Elapsed time: {elapsed:.2f}s")
    print("=" * 60)


if __name__ == "__main__":
    run_producer_consumer(
        buffer_size=5,
        num_producers=2,
        num_consumers=3,
        items_per_producer=5
    )
