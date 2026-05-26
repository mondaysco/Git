"""
CPU Scheduling Algorithms Implementation
======================================
Implements: FCFS, SJF (Non-Preemptive & Preemptive/SRTF),
            Priority (Non-Preemptive & Preemptive),
            Round Robin

Includes: Gantt chart visualization, performance metrics calculation
Author: CPU Scheduling Module
"""

from dataclasses import dataclass
from typing import List, Dict
import copy
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np


# =============================================================================
# DATA STRUCTURES
# =============================================================================

@dataclass
class Process:
    """Represents a process in the scheduling system."""
    pid: str          # Process ID (e.g., "P1")
    arrival_time: int # Time when process arrives in ready queue
    burst_time: int   # Total CPU time required
    priority: int = 0 # Lower number = higher priority

@dataclass
class GanttBlock:
    """Represents a time block on the Gantt chart."""
    pid: str   # Process ID executing during this block
    start: int # Start time on CPU
    end: int   # End time on CPU


# =============================================================================
# PERFORMANCE METRICS
# =============================================================================

def calculate_metrics(processes: List[Process], 
                       completion_times: Dict[str, int], 
                       gantt: List[GanttBlock]) -> dict:
    """
    Calculate waiting time, turnaround time, and averages.

    Formulas:
        Turnaround Time = Completion Time - Arrival Time
        Waiting Time    = Turnaround Time - Burst Time
    """
    n = len(processes)
    waiting_times = {}
    turnaround_times = {}

    for p in processes:
        turnaround_times[p.pid] = completion_times[p.pid] - p.arrival_time
        waiting_times[p.pid] = turnaround_times[p.pid] - p.burst_time

    avg_waiting = sum(waiting_times.values()) / n
    avg_turnaround = sum(turnaround_times.values()) / n

    return {
        'waiting_times': waiting_times,
        'turnaround_times': turnaround_times,
        'avg_waiting': avg_waiting,
        'avg_turnaround': avg_turnaround,
        'completion_times': completion_times,
        'gantt': gantt
    }


# =============================================================================
# SCHEDULING ALGORITHMS
# =============================================================================

def fcfs(processes: List[Process]) -> dict:
    """
    First-Come-First-Serve (FCFS) Scheduling.
    Non-preemptive. Processes executed strictly in arrival order.
    """
    procs = sorted(processes, key=lambda p: p.arrival_time)
    time = 0
    gantt = []
    completion = {}

    for p in procs:
        if time < p.arrival_time:
            time = p.arrival_time
        start = time
        time += p.burst_time
        gantt.append(GanttBlock(p.pid, start, time))
        completion[p.pid] = time

    return calculate_metrics(processes, completion, gantt)


def sjf_nonpreemptive(processes: List[Process]) -> dict:
    """
    Shortest Job First (SJF) - Non-Preemptive.
    Selects the process with the shortest burst time from arrived processes.
    """
    procs = sorted(processes, key=lambda p: p.arrival_time)
    n = len(procs)
    completed = 0
    time = 0
    gantt = []
    completion = {}
    done = set()

    while completed < n:
        available = [p for p in procs if p.arrival_time <= time and p.pid not in done]
        if not available:
            time += 1
            continue

        shortest = min(available, key=lambda p: p.burst_time)
        start = time
        time += shortest.burst_time
        gantt.append(GanttBlock(shortest.pid, start, time))
        completion[shortest.pid] = time
        done.add(shortest.pid)
        completed += 1

    return calculate_metrics(processes, completion, gantt)


def sjf_preemptive(processes: List[Process]) -> dict:
    """
    Shortest Remaining Time First (SRTF) - Preemptive SJF.
    Preempts current process if a newly arrived process has shorter remaining time.
    """
    procs = sorted(processes, key=lambda p: p.arrival_time)
    n = len(procs)
    remaining = {p.pid: p.burst_time for p in procs}
    completion = {}
    gantt = []
    time = 0
    completed = 0
    done = set()
    current_pid = None
    current_start = 0

    while completed < n:
        available = [p for p in procs if p.arrival_time <= time and p.pid not in done]
        if not available:
            if current_pid:
                gantt.append(GanttBlock(current_pid, current_start, time))
                current_pid = None
            time += 1
            continue

        shortest = min(available, key=lambda p: remaining[p.pid])

        if current_pid != shortest.pid:
            if current_pid:
                gantt.append(GanttBlock(current_pid, current_start, time))
            current_pid = shortest.pid
            current_start = time

        remaining[shortest.pid] -= 1
        time += 1

        if remaining[shortest.pid] == 0:
            gantt.append(GanttBlock(current_pid, current_start, time))
            completion[shortest.pid] = time
            done.add(shortest.pid)
            completed += 1
            current_pid = None

    return calculate_metrics(processes, completion, gantt)


def priority_nonpreemptive(processes: List[Process]) -> dict:
    """
    Priority Scheduling - Non-Preemptive.
    Lower priority number = higher priority.
    """
    procs = sorted(processes, key=lambda p: p.arrival_time)
    n = len(procs)
    completed = 0
    time = 0
    gantt = []
    completion = {}
    done = set()

    while completed < n:
        available = [p for p in procs if p.arrival_time <= time and p.pid not in done]
        if not available:
            time += 1
            continue

        highest = min(available, key=lambda p: p.priority)
        start = time
        time += highest.burst_time
        gantt.append(GanttBlock(highest.pid, start, time))
        completion[highest.pid] = time
        done.add(highest.pid)
        completed += 1

    return calculate_metrics(processes, completion, gantt)


def priority_preemptive(processes: List[Process]) -> dict:
    """
    Priority Scheduling - Preemptive.
    Preempts current process if higher priority process arrives.
    """
    procs = sorted(processes, key=lambda p: p.arrival_time)
    n = len(procs)
    remaining = {p.pid: p.burst_time for p in procs}
    completion = {}
    gantt = []
    time = 0
    completed = 0
    done = set()
    current_pid = None
    current_start = 0

    while completed < n:
        available = [p for p in procs if p.arrival_time <= time and p.pid not in done]
        if not available:
            if current_pid:
                gantt.append(GanttBlock(current_pid, current_start, time))
                current_pid = None
            time += 1
            continue

        highest = min(available, key=lambda p: p.priority)

        if current_pid != highest.pid:
            if current_pid:
                gantt.append(GanttBlock(current_pid, current_start, time))
            current_pid = highest.pid
            current_start = time

        remaining[highest.pid] -= 1
        time += 1

        if remaining[highest.pid] == 0:
            gantt.append(GanttBlock(current_pid, current_start, time))
            completion[highest.pid] = time
            done.add(highest.pid)
            completed += 1
            current_pid = None

    return calculate_metrics(processes, completion, gantt)


def round_robin(processes: List[Process], quantum: int = 2) -> dict:
    """
    Round Robin Scheduling.
    Each process gets a fixed time slice (quantum). Preemptive, fair allocation.
    """
    procs = sorted(processes, key=lambda p: p.arrival_time)
    n = len(procs)
    remaining = {p.pid: p.burst_time for p in procs}
    completion = {}
    gantt = []
    time = 0
    completed = 0
    done = set()
    queue = []

    for p in procs:
        if p.arrival_time <= time:
            queue.append(p.pid)

    while completed < n:
        if not queue:
            next_arrivals = [p for p in procs if p.arrival_time > time and p.pid not in done]
            if next_arrivals:
                time = min(next_arrivals, key=lambda p: p.arrival_time).arrival_time
                for p in procs:
                    if p.arrival_time <= time and p.pid not in done and p.pid not in queue:
                        queue.append(p.pid)
            continue

        pid = queue.pop(0)
        if pid in done:
            continue

        start = time
        exec_time = min(quantum, remaining[pid])
        time += exec_time
        remaining[pid] -= exec_time
        gantt.append(GanttBlock(pid, start, time))

        for p in procs:
            if p.arrival_time > start and p.arrival_time <= time and p.pid not in done and p.pid not in queue:
                queue.append(p.pid)

        if remaining[pid] > 0:
            queue.append(pid)
        else:
            completion[pid] = time
            done.add(pid)
            completed += 1

    return calculate_metrics(processes, completion, gantt)


# =============================================================================
# GANTT CHART VISUALIZATION
# =============================================================================

def plot_gantt(result: dict, title: str, filename: str):
    """
    Generate and save a Gantt chart from scheduling results.
    """
    gantt = result['gantt']

    # Merge consecutive same-pid blocks for cleaner visualization
    merged = []
    for g in gantt:
        if merged and merged[-1].pid == g.pid:
            merged[-1] = GanttBlock(g.pid, merged[-1].start, g.end)
        else:
            merged.append(g)

    pids = sorted(set(g.pid for g in merged))
    colors = plt.cm.tab10(np.linspace(0, 1, max(len(pids), 4)))
    color_map = {pid: colors[i] for i, pid in enumerate(pids)}

    fig, ax = plt.subplots(figsize=(12, 3))
    y_pos = 0.5
    height = 0.4

    for g in merged:
        ax.barh(y_pos, g.end - g.start, left=g.start, height=height,
                color=color_map[g.pid], edgecolor='black', linewidth=1)
        mid = (g.start + g.end) / 2
        ax.text(mid, y_pos, g.pid, ha='center', va='center',
                fontsize=10, fontweight='bold', color='white')

    ax.set_xlim(0, max(g.end for g in merged) + 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel('Time', fontsize=12)
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_yticks([])
    ax.grid(axis='x', alpha=0.3)

    legend_patches = [mpatches.Patch(color=color_map[pid], label=pid) for pid in pids]
    ax.legend(handles=legend_patches, loc='upper right', fontsize=9)

    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"Saved: {filename}")


def print_results(name: str, result: dict):
    """Pretty-print scheduling results."""
    print(f"\n{'='*60}")
    print(f"Algorithm: {name}")
    print(f"{'='*60}")
    print("Gantt Chart: ", end="")
    for g in result['gantt']:
        print(f"[{g.pid}: {g.start}-{g.end}] ", end="")
    print()
    print(f"Completion Times: {result['completion_times']}")
    print(f"Waiting Times:    {result['waiting_times']}")
    print(f"Turnaround Times: {result['turnaround_times']}")
    print(f"Avg Waiting Time:    {result['avg_waiting']:.2f}")
    print(f"Avg Turnaround Time: {result['avg_turnaround']:.2f}")


# =============================================================================
# MAIN / DEMO
# =============================================================================

if __name__ == "__main__":
    # Test process set
    test_processes = [
        Process("P1", 0, 8, 3),
        Process("P2", 1, 4, 1),
        Process("P3", 2, 9, 4),
        Process("P4", 3, 5, 2),
    ]

    # Run all algorithms
    algorithms = [
        ("FCFS", lambda: fcfs(copy.deepcopy(test_processes))),
        ("SJF (Non-Preemptive)", lambda: sjf_nonpreemptive(copy.deepcopy(test_processes))),
        ("SJF (Preemptive / SRTF)", lambda: sjf_preemptive(copy.deepcopy(test_processes))),
        ("Priority (Non-Preemptive)", lambda: priority_nonpreemptive(copy.deepcopy(test_processes))),
        ("Priority (Preemptive)", lambda: priority_preemptive(copy.deepcopy(test_processes))),
        ("Round Robin (Q=2)", lambda: round_robin(copy.deepcopy(test_processes), quantum=2)),
        ("Round Robin (Q=4)", lambda: round_robin(copy.deepcopy(test_processes), quantum=4)),
    ]

    all_results = {}
    for name, fn in algorithms:
        result = fn()
        all_results[name] = result
        print_results(name, result)
        plot_gantt(result, f"Gantt Chart - {name}", f"gantt_{name.replace(' ', '_').replace('/', '_').replace('=', '').replace('(', '').replace(')', '').replace('-', '_')}.png")

    print("\n" + "="*60)
    print("SUMMARY COMPARISON")
    print("="*60)
    print(f"{'Algorithm':<30} {'Avg WT':>8} {'Avg TT':>8}")
    print("-" * 60)
    for name, result in all_results.items():
        print(f"{name:<30} {result['avg_waiting']:>8.2f} {result['avg_turnaround']:>8.2f}")
