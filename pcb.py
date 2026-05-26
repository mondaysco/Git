import time
from enum import Enum
from typing import Dict, List, Optional, Any

class ProcessState(Enum):
    NEW = "NEW"
    READY = "READY"
    RUNNING = "RUNNING"
    WAITING = "WAITING"
    TERMINATED = "TERMINATED"

class PCB:
    """
    Process Control Block - Contains all information about a process.
    """

    _pid_counter = 0

    def __init__(self, name: str, priority: int, burst_time: float, 
                 memory_size: int = 1024, parent_pid: int = 0):
        PCB._pid_counter += 1
        self.pid = PCB._pid_counter
        self.name = name
        self.state = ProcessState.NEW
        self.priority = priority
        self.arrival_time = time.time()
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.waiting_time = 0.0
        self.turnaround_time = 0.0
        self.program_counter = 0
        self.registers: Dict[str, Any] = {'AX': 0, 'BX': 0, 'CX': 0, 'DX': 0}
        self.memory_start = -1
        self.memory_size = memory_size
        self.io_devices: List[str] = []
        self.parent_pid = parent_pid
        self.children_pids: List[int] = []
        self._context_snapshot: Optional[Dict] = None

    def update_state(self, new_state: ProcessState) -> None:
        """Update process state with validation."""
        valid_transitions = {
            ProcessState.NEW: [ProcessState.READY],
            ProcessState.READY: [ProcessState.RUNNING],
            ProcessState.RUNNING: [ProcessState.READY, ProcessState.WAITING, ProcessState.TERMINATED],
            ProcessState.WAITING: [ProcessState.READY],
            ProcessState.TERMINATED: []
        }

        if new_state in valid_transitions.get(self.state, []):
            old_state = self.state
            self.state = new_state
            print(f"  [PCB {self.pid}] {old_state} -> {new_state}")
        else:
            raise ValueError(f"Invalid state transition: {self.state} -> {new_state}")

    def save_context(self, pc: int, registers: Dict[str, Any]) -> None:
        """Save CPU context for context switch."""
        self.program_counter = pc
        self.registers = registers.copy()
        self._context_snapshot = {
            'pc': pc,
            'registers': registers.copy(),
            'timestamp': time.time()
        }

    def restore_context(self) -> Dict[str, Any]:
        """Restore CPU context after context switch."""
        if self._context_snapshot is None:
            return {'pc': 0, 'registers': self.registers.copy()}
        return {
            'pc': self.program_counter,
            'registers': self.registers.copy()
        }

    def add_child(self, child_pid: int) -> None:
        if child_pid not in self.children_pids:
            self.children_pids.append(child_pid)

    def remove_child(self, child_pid: int) -> None:
        if child_pid in self.children_pids:
            self.children_pids.remove(child_pid)

    def decrement_remaining(self, time_slice: float) -> None:
        self.remaining_time = max(0.0, self.remaining_time - time_slice)

    def is_complete(self) -> bool:
        return self.remaining_time <= 0

    def calculate_turnaround(self, current_time: float) -> None:
        self.turnaround_time = current_time - self.arrival_time

    def __lt__(self, other: 'PCB') -> bool:
        if not isinstance(other, PCB):
            return NotImplemented
        return self.priority < other.priority

    def __repr__(self) -> str:
        return (f"PCB(pid={self.pid}, name='{self.name}', state={self.state}, "
                f"priority={self.priority}, remaining={self.remaining_time:.2f})")

    def to_dict(self) -> Dict[str, Any]:
        return {
            'pid': self.pid,
            'name': self.name,
            'state': str(self.state),
            'priority': self.priority,
            'arrival_time': self.arrival_time,
            'burst_time': self.burst_time,
            'remaining_time': self.remaining_time,
            'waiting_time': self.waiting_time,
            'turnaround_time': self.turnaround_time,
            'parent_pid': self.parent_pid,
            'children': self.children_pids.copy()
        }
