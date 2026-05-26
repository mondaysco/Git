#!/usr/bin/env python3
"""
Banker's Algorithm for Deadlock Avoidance

Implements:
- Safety Algorithm: Determines if system is in safe state
- Resource-Request Algorithm: Handles process resource requests
- Deadlock detection via need matrix analysis

Data Structures:
- Available: Vector of length m (available resources of each type)
- Max: n x m matrix (max demand of each process)
- Allocation: n x m matrix (currently allocated resources)
- Need: n x m matrix (remaining resource needs) = Max - Allocation
"""

from typing import List, Tuple, Optional
from copy import deepcopy
import numpy as np


class BankersAlgorithm:
    """Banker's Algorithm for deadlock avoidance."""

    def __init__(self, num_processes: int, num_resources: int, available: List[int]):
        self.n = num_processes  # Number of processes
        self.m = num_resources  # Number of resource types

        # Available resources
        self.available = available[:]

        # Matrices
        self.max_demand = [[0] * self.m for _ in range(self.n)]
        self.allocation = [[0] * self.m for _ in range(self.n)]
        self.need = [[0] * self.m for _ in range(self.n)]

        # Process states
        self.finished = [False] * self.n
        self.process_names = [f"P{i}" for i in range(self.n)]

    def set_max_demand(self, process_id: int, max_resources: List[int]):
        """Set maximum demand for a process."""
        if len(max_resources) != self.m:
            raise ValueError(f"Max resources must have length {self.m}")
        self.max_demand[process_id] = max_resources[:]
        self._update_need(process_id)

    def set_allocation(self, process_id: int, allocated: List[int]):
        """Set current allocation for a process."""
        if len(allocated) != self.m:
            raise ValueError(f"Allocation must have length {self.m}")
        self.allocation[process_id] = allocated[:]
        self._update_need(process_id)

    def _update_need(self, process_id: int):
        """Update need matrix for a process."""
        for j in range(self.m):
            self.need[process_id][j] = self.max_demand[process_id][j] - self.allocation[process_id][j]

    def is_safe_state(self) -> Tuple[bool, List[int], str]:
        """
        Safety Algorithm: Check if current state is safe.

        Returns:
            (is_safe, safe_sequence, explanation)
        """
        work = self.available[:]
        finish = [False] * self.n
        safe_sequence = []

        step_log = []
        step_log.append("SAFETY ALGORITHM EXECUTION")
        step_log.append("-" * 50)
        step_log.append(f"Initial Work (Available): {work}")
        step_log.append("")

        found = True
        while found and len(safe_sequence) < self.n:
            found = False
            for i in range(self.n):
                if not finish[i]:
                    # Check if Need[i] <= Work
                    can_allocate = all(self.need[i][j] <= work[j] for j in range(self.m))

                    if can_allocate:
                        # Simulate allocation completion
                        step_log.append(f"Process {self.process_names[i]}: Need {self.need[i]} <= Work {work}")
                        step_log.append(f"  -> Can execute. Releasing resources: {self.allocation[i]}")

                        for j in range(self.m):
                            work[j] += self.allocation[i][j]

                        finish[i] = True
                        safe_sequence.append(i)
                        found = True

                        step_log.append(f"  -> New Work: {work}")
                        step_log.append("")
                        break

        is_safe = all(finish)

        if is_safe:
            sequence_names = [self.process_names[i] for i in safe_sequence]
            explanation = "\n".join(step_log)
            explanation += f"\n\nSAFE STATE: Sequence {' < '.join(sequence_names)}"
            return True, safe_sequence, explanation
        else:
            # Find processes that couldn't finish
            deadlocked = [self.process_names[i] for i in range(self.n) if not finish[i]]
            explanation = "\n".join(step_log)
            explanation += f"\n\nUNSAFE STATE: Processes {deadlocked} could not finish"
            return False, safe_sequence, explanation

    def request_resources(self, process_id: int, request: List[int]) -> Tuple[bool, str]:
        """
        Resource-Request Algorithm: Handle a resource request.

        Returns:
            (granted, explanation)
        """
        log = []
        log.append(f"RESOURCE REQUEST by {self.process_names[process_id]}")
        log.append(f"Request: {request}")
        log.append("-" * 50)

        # Step 1: Check if request <= Need
        if any(request[j] > self.need[process_id][j] for j in range(self.m)):
            log.append(f"ERROR: Request {request} > Need {self.need[process_id]}")
            log.append("Process exceeded maximum claim - REQUEST DENIED (Process must be terminated)")
            return False, "\n".join(log)

        # Step 2: Check if request <= Available
        if any(request[j] > self.available[j] for j in range(self.m)):
            log.append(f"Request {request} > Available {self.available}")
            log.append("Not enough resources available - PROCESS MUST WAIT")
            return False, "\n".join(log)

        # Step 3: Pretend to allocate and check safety
        log.append("Request is valid. Simulating allocation...")

        # Save current state
        old_available = self.available[:]
        old_allocation = [row[:] for row in self.allocation]
        old_need = [row[:] for row in self.need]

        # Tentatively allocate
        for j in range(self.m):
            self.available[j] -= request[j]
            self.allocation[process_id][j] += request[j]
            self.need[process_id][j] -= request[j]

        log.append(f"Temporary state - Available: {self.available}")
        log.append(f"  Allocation[{self.process_names[process_id]}]: {self.allocation[process_id]}")
        log.append(f"  Need[{self.process_names[process_id]}]: {self.need[process_id]}")
        log.append("")

        # Check safety
        is_safe, sequence, safety_log = self.is_safe_state()
        log.append(safety_log)

        if is_safe:
            log.append(f"\nREQUEST GRANTED to {self.process_names[process_id]}")
            return True, "\n".join(log)
        else:
            # Rollback
            log.append(f"\nREQUEST DENIED - Would lead to unsafe state")
            log.append("Rolling back temporary allocation...")

            self.available = old_available
            self.allocation = old_allocation
            self.need = old_need

            log.append(f"Restored - Available: {self.available}")
            return False, "\n".join(log)

    def release_resources(self, process_id: int, release: List[int]):
        """Release resources from a process."""
        for j in range(self.m):
            if release[j] > self.allocation[process_id][j]:
                raise ValueError(f"Cannot release more than allocated")
            self.available[j] += release[j]
            self.allocation[process_id][j] -= release[j]
            self.need[process_id][j] += release[j]

    def get_state_summary(self) -> str:
        """Get formatted state summary."""
        lines = []
        lines.append("=" * 60)
        lines.append("SYSTEM STATE")
        lines.append("=" * 60)
        lines.append(f"Processes: {self.n}, Resource Types: {self.m}")
        lines.append(f"Available: {self.available}")
        lines.append("")

        # Table header
        header = f"{'Process':<8} {'Allocation':<20} {'Max':<20} {'Need':<20}"
        lines.append(header)
        lines.append("-" * 60)

        for i in range(self.n):
            alloc_str = str(self.allocation[i])
            max_str = str(self.max_demand[i])
            need_str = str(self.need[i])
            lines.append(f"{self.process_names[i]:<8} {alloc_str:<20} {max_str:<20} {need_str:<20}")

        lines.append("=" * 60)
        return "\n".join(lines)

    def detect_deadlock(self) -> Tuple[bool, List[int], str]:
        """
        Deadlock Detection: Check for actual deadlock (not just unsafe state).
        Uses similar logic to safety algorithm but detects circular wait.
        """
        work = self.available[:]
        finish = [False] * self.n

        # A process can finish if it has no allocated resources or its needs can be met
        for i in range(self.n):
            if all(self.allocation[i][j] == 0 for j in range(self.m)):
                finish[i] = True  # Process with no resources can always finish

        found = True
        while found:
            found = False
            for i in range(self.n):
                if not finish[i]:
                    if all(self.need[i][j] <= work[j] for j in range(self.m)):
                        for j in range(self.m):
                            work[j] += self.allocation[i][j]
                        finish[i] = True
                        found = True

        deadlocked = [i for i in range(self.n) if not finish[i]]

        if deadlocked:
            names = [self.process_names[i] for i in deadlocked]
            return True, deadlocked, f"DEADLOCK DETECTED: Processes {names} are deadlocked"
        else:
            return False, [], "No deadlock detected - all processes can complete"


def demo_bankers_algorithm():
    """Demonstrate Banker's Algorithm with a classic example."""
    print("=" * 70)
    print("BANKER'S ALGORITHM - DEADLOCK AVOIDANCE DEMO")
    print("=" * 70)
    print()

    # Classic example: 5 processes, 3 resource types
    # Available: [3, 3, 2]
    banker = BankersAlgorithm(5, 3, [3, 3, 2])

    # Set maximum demands
    banker.set_max_demand(0, [7, 5, 3])  # P0
    banker.set_max_demand(1, [3, 2, 2])  # P1
    banker.set_max_demand(2, [9, 0, 2])  # P2
    banker.set_max_demand(3, [2, 2, 2])  # P3
    banker.set_max_demand(4, [4, 3, 3])  # P4

    # Set current allocations
    banker.set_allocation(0, [0, 1, 0])
    banker.set_allocation(1, [2, 0, 0])
    banker.set_allocation(2, [3, 0, 2])
    banker.set_allocation(3, [2, 1, 1])
    banker.set_allocation(4, [0, 0, 2])

    print(banker.get_state_summary())
    print()

    # Check initial safety
    print("-" * 70)
    print("STEP 1: CHECK INITIAL SAFETY")
    print("-" * 70)
    is_safe, sequence, explanation = banker.is_safe_state()
    print(explanation)
    print()

    # Request 1: P1 requests [1, 0, 2]
    print("-" * 70)
    print("STEP 2: P1 REQUESTS [1, 0, 2]")
    print("-" * 70)
    granted, log = banker.request_resources(1, [1, 0, 2])
    print(log)
    print()

    if granted:
        print(banker.get_state_summary())
        print()

        # Request 2: P4 requests [3, 3, 0] - should be denied
        print("-" * 70)
        print("STEP 3: P4 REQUESTS [3, 3, 0]")
        print("-" * 70)
        granted2, log2 = banker.request_resources(4, [3, 3, 0])
        print(log2)
        print()

        # Request 3: P0 requests [0, 2, 0] - should be denied (unsafe)
        print("-" * 70)
        print("STEP 4: P0 REQUESTS [0, 2, 0]")
        print("-" * 70)
        granted3, log3 = banker.request_resources(0, [0, 2, 0])
        print(log3)
        print()

    # Final state
    print("=" * 70)
    print("FINAL SYSTEM STATE")
    print("=" * 70)
    print(banker.get_state_summary())

    # Deadlock detection
    print()
    print("-" * 70)
    print("DEADLOCK DETECTION CHECK")
    print("-" * 70)
    has_deadlock, deadlocked, msg = banker.detect_deadlock()
    print(msg)
    print("=" * 70)


def demo_deadlock_scenario():
    """Demonstrate a scenario that leads to deadlock."""
    print("\n")
    print("=" * 70)
    print("DEADLOCK SCENARIO DEMONSTRATION")
    print("=" * 70)
    print()

    # Simple 2-process, 2-resource deadlock
    banker = BankersAlgorithm(2, 2, [0, 0])

    banker.set_max_demand(0, [1, 1])
    banker.set_max_demand(1, [1, 1])

    # P0 holds resource 0, needs resource 1
    banker.set_allocation(0, [1, 0])
    # P1 holds resource 1, needs resource 0
    banker.set_allocation(1, [0, 1])

    print(banker.get_state_summary())
    print()

    print("-" * 70)
    print("SAFETY CHECK")
    print("-" * 70)
    is_safe, sequence, explanation = banker.is_safe_state()
    print(explanation)
    print()

    print("-" * 70)
    print("DEADLOCK DETECTION")
    print("-" * 70)
    has_deadlock, deadlocked, msg = banker.detect_deadlock()
    print(msg)
    print("=" * 70)


if __name__ == "__main__":
    demo_bankers_algorithm()
    demo_deadlock_scenario()
