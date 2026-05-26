#!/usr/bin/env python3
"""
Readers-Writers Problem Implementation
Three Variants:
1. First Readers-Writers (Reader Priority) - can starve writers
2. Second Readers-Writers (Writer Priority) - can starve readers  
3. Fair Readers-Writers (No starvation)

Demonstrates:
- Shared read access vs exclusive write access
- Priority inversion handling
- Starvation prevention
"""

import threading
import time
import random
from typing import List
from enum import Enum


class RWVariant(Enum):
    READER_PRIORITY = 1
    WRITER_PRIORITY = 2
    FAIR = 3


class ReadersWriters:
    """Readers-Writers problem with configurable priority."""

    def __init__(self, variant: RWVariant = RWVariant.FAIR):
        self.variant = variant
        self.data = 0
        self.read_count = 0

        # Synchronization primitives
        self.resource = threading.Semaphore(1)      # For writers / exclusive access
        self.rmutex = threading.Semaphore(1)        # Protects read_count
        self.service_queue = threading.Semaphore(1) # For fairness (FIFO ordering)

        # Writer priority additions
        self.write_count = 0
        self.wmutex = threading.Semaphore(1)        # Protects write_count
        self.read_try = threading.Semaphore(1)    # Blocks readers when writer waiting

        # Metrics
        self.reads_completed = 0
        self.writes_completed = 0
        self.metrics_lock = threading.Lock()

    def _reader_priority_read(self, reader_id: int):
        """First variant: Readers have priority (writers may starve)."""
        self.rmutex.acquire()
        self.read_count += 1
        if self.read_count == 1:
            self.resource.acquire()  # First reader locks out writers
        self.rmutex.release()

        # Critical section: READ
        print(f"[READER {reader_id}] Reading data = {self.data} | Active readers: {self.read_count}")
        time.sleep(random.uniform(0.1, 0.3))

        self.rmutex.acquire()
        self.read_count -= 1
        if self.read_count == 0:
            self.resource.release()  # Last reader releases writers
        self.rmutex.release()

        with self.metrics_lock:
            self.reads_completed += 1

    def _writer_priority_read(self, reader_id: int):
        """Second variant: Writers have priority (readers may starve)."""
        self.read_try.acquire()  # Wait if writer is waiting
        self.rmutex.acquire()
        self.read_count += 1
        if self.read_count == 1:
            self.resource.acquire()
        self.rmutex.release()
        self.read_try.release()

        # Critical section: READ
        print(f"[READER {reader_id}] Reading data = {self.data} | Active readers: {self.read_count}")
        time.sleep(random.uniform(0.1, 0.3))

        self.rmutex.acquire()
        self.read_count -= 1
        if self.read_count == 0:
            self.resource.release()
        self.rmutex.release()

        with self.metrics_lock:
            self.reads_completed += 1

    def _fair_read(self, reader_id: int):
        """Fair variant: FIFO ordering via service queue."""
        self.service_queue.acquire()  # Enter queue
        self.read_try.acquire()
        self.rmutex.acquire()
        self.read_count += 1
        if self.read_count == 1:
            self.resource.acquire()
        self.rmutex.release()
        self.read_try.release()
        self.service_queue.release()  # Release queue position

        # Critical section: READ
        print(f"[READER {reader_id}] Reading data = {self.data} | Active readers: {self.read_count}")
        time.sleep(random.uniform(0.1, 0.3))

        self.rmutex.acquire()
        self.read_count -= 1
        if self.read_count == 0:
            self.resource.release()
        self.rmutex.release()

        with self.metrics_lock:
            self.reads_completed += 1

    def _reader_priority_write(self, writer_id: int):
        """First variant: Writers wait for all readers."""
        self.resource.acquire()

        # Critical section: WRITE
        old_data = self.data
        self.data = random.randint(1, 1000)
        print(f"[WRITER {writer_id}] Writing: {old_data} -> {self.data}")
        time.sleep(random.uniform(0.2, 0.5))

        self.resource.release()

        with self.metrics_lock:
            self.writes_completed += 1

    def _writer_priority_write(self, writer_id: int):
        """Second variant: Writers get priority over waiting readers."""
        self.wmutex.acquire()
        self.write_count += 1
        if self.write_count == 1:
            self.read_try.acquire()  # Block new readers
        self.wmutex.release()

        self.resource.acquire()

        # Critical section: WRITE
        old_data = self.data
        self.data = random.randint(1, 1000)
        print(f"[WRITER {writer_id}] Writing: {old_data} -> {self.data}")
        time.sleep(random.uniform(0.2, 0.5))

        self.resource.release()

        self.wmutex.acquire()
        self.write_count -= 1
        if self.write_count == 0:
            self.read_try.release()  # Allow readers again
        self.wmutex.release()

        with self.metrics_lock:
            self.writes_completed += 1

    def _fair_write(self, writer_id: int):
        """Fair variant: FIFO ordering via service queue."""
        self.service_queue.acquire()  # Enter queue
        self.resource.acquire()
        self.service_queue.release()  # Release queue position

        # Critical section: WRITE
        old_data = self.data
        self.data = random.randint(1, 1000)
        print(f"[WRITER {writer_id}] Writing: {old_data} -> {self.data}")
        time.sleep(random.uniform(0.2, 0.5))

        self.resource.release()

        with self.metrics_lock:
            self.writes_completed += 1

    def read(self, reader_id: int):
        """Public read method - dispatches to variant."""
        if self.variant == RWVariant.READER_PRIORITY:
            self._reader_priority_read(reader_id)
        elif self.variant == RWVariant.WRITER_PRIORITY:
            self._writer_priority_read(reader_id)
        else:
            self._fair_read(reader_id)

    def write(self, writer_id: int):
        """Public write method - dispatches to variant."""
        if self.variant == RWVariant.READER_PRIORITY:
            self._reader_priority_write(writer_id)
        elif self.variant == RWVariant.WRITER_PRIORITY:
            self._writer_priority_write(writer_id)
        else:
            self._fair_write(writer_id)


def reader_task(rw: ReadersWriters, reader_id: int, num_reads: int):
    """Reader thread function."""
    for _ in range(num_reads):
        rw.read(reader_id)
        time.sleep(random.uniform(0.05, 0.2))


def writer_task(rw: ReadersWriters, writer_id: int, num_writes: int):
    """Writer thread function."""
    for _ in range(num_writes):
        rw.write(writer_id)
        time.sleep(random.uniform(0.3, 0.8))


def run_readers_writers(
    variant: RWVariant = RWVariant.FAIR,
    num_readers: int = 5,
    num_writers: int = 2,
    reads_per_reader: int = 3,
    writes_per_writer: int = 2
):
    """Run the readers-writers simulation."""
    variant_names = {
        RWVariant.READER_PRIORITY: "READER PRIORITY (may starve writers)",
        RWVariant.WRITER_PRIORITY: "WRITER PRIORITY (may starve readers)",
        RWVariant.FAIR: "FAIR / NO STARVATION (FIFO ordering)"
    }

    print("=" * 65)
    print(f"READERS-WRITERS PROBLEM - {variant_names[variant]}")
    print("=" * 65)
    print(f"Readers: {num_readers} (each reads {reads_per_reader}x)")
    print(f"Writers: {num_writers} (each writes {writes_per_writer}x)")
    print("-" * 65)

    rw = ReadersWriters(variant)
    threads = []

    # Create reader threads
    for i in range(num_readers):
        t = threading.Thread(
            target=reader_task,
            args=(rw, i, reads_per_reader),
            name=f"Reader-{i}"
        )
        threads.append(t)

    # Create writer threads
    for i in range(num_writers):
        t = threading.Thread(
            target=writer_task,
            args=(rw, i, writes_per_writer),
            name=f"Writer-{i}"
        )
        threads.append(t)

    # Shuffle to interleave readers and writers
    random.shuffle(threads)

    start_time = time.time()
    for t in threads:
        t.start()

    for t in threads:
        t.join()

    elapsed = time.time() - start_time

    print("-" * 65)
    print("SIMULATION COMPLETE")
    print(f"Total reads completed: {rw.reads_completed}")
    print(f"Total writes completed: {rw.writes_completed}")
    print(f"Final data value: {rw.data}")
    print(f"Elapsed time: {elapsed:.2f}s")
    print("=" * 65)


if __name__ == "__main__":
    # Run all three variants for comparison
    for variant in [RWVariant.READER_PRIORITY, RWVariant.WRITER_PRIORITY, RWVariant.FAIR]:
        run_readers_writers(
            variant=variant,
            num_readers=4,
            num_writers=2,
            reads_per_reader=2,
            writes_per_writer=2
        )
        print("\n")
