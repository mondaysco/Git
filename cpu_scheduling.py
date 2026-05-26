"""
CPU Scheduling Algorithms - Complete Implementation
===================================================
Includes: FCFS, SJF (NP & Preemptive), Priority (NP & Preemptive), Round Robin
Metrics: Waiting Time, Turnaround Time, Completion Time
Visualization: Gantt Chart PNG export

Run: python cpu_scheduling.py
"""

from dataclasses import dataclass
from typing import List, Dict
import copy
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np


@dataclass
class Process:
    pid: str
    arrival_time: int
    burst_time: int
    priority: int = 0  # Lower = higher priority


@dataclass
class GanttBlock:
    pid: str
    start: int
    end: int


def calculate_metrics(processes: List[Process], completion_times: Dict[str, int], gantt: List[GanttBlock]) -> dict:
    n = len(processes)
    waiting_times = {}
    turnaround_times = {}
    for p in processes:
        turnaround_times[p.pid] = completion_times[p.pid] - p.arrival_time
        waiting_times[p.pid] = turnaround_times[p.pid] - p.burst_time
    return {
        'waiting_times': waiting_times,
        'turnaround_times': turnaround_times,
        'avg_waiting': sum(waiting_times.values()) / n,
        'avg_turnaround': sum(turnaround_times.values()) / n,
        'completion_times': completion_times,
        'gantt': gantt
    }


def fcfs(processes: List[Process]) -> dict:
    """First-Come-First-Serve (Non-Preemptive)."""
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
    """Shortest Job First - Non-Preemptive."""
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
    """Shortest Remaining Time First (Preemptive SJF)."""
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
    """Priority Scheduling - Non-Preemptive (lower number = higher priority)."""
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
    """Priority Scheduling - Preemptive."""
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
    """Round Robin Scheduling with configurable time quantum."""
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


def plot_gantt(result: dict, title: str, filename: str):
    """Generate and save a Gantt chart PNG."""
    gantt = result['gantt']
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


if __name__ == "__main__":
    test_processes = [
        Process("P1", 0, 8, 3),
        Process("P2", 1, 4, 1),
        Process("P3", 2, 9, 4),
        Process("P4", 3, 5, 2),
    ]

    algorithms = {
        "FCFS": lambda p: fcfs(copy.deepcopy(p)),
        "SJF_NonPreemptive": lambda p: sjf_nonpreemptive(copy.deepcopy(p)),
        "SJF_Preemptive": lambda p: sjf_preemptive(copy.deepcopy(p)),
        "Priority_NonPreemptive": lambda p: priority_nonpreemptive(copy.deepcopy(p)),
        "Priority_Preemptive": lambda p: priority_preemptive(copy.deepcopy(p)),
        "RoundRobin_Q2": lambda p: round_robin(copy.deepcopy(p), quantum=2),
        "RoundRobin_Q4": lambda p: round_robin(copy.deepcopy(p), quantum=4),
    }

    for name, algo in algorithms.items():
        result = algo(test_processes)
        print(f"\n{'='*60}")
        print(f"Algorithm: {name}")
        print(f"{'='*60}")
        print("Gantt: ", end="")
        for g in result['gantt']:
            print(f"[{g.pid}:{g.start}-{g.end}]", end=" ")
        print()
        print(f"Completion: {result['completion_times']}")
        print(f"Waiting:    {result['waiting_times']}")
        print(f"Turnaround: {result['turnaround_times']}")
        print(f"Avg WT: {result['avg_waiting']:.2f} | Avg TT: {result['avg_turnaround']:.2f}")
        plot_gantt(result, f"Gantt Chart - {name}", f"gantt_{name.lower()}.png")