"""
PyNovaOS — Simulated Operating System Prototype
Entry point for running the OS simulation.

Usage:
    python main.py              # Launch GUI
    python main.py --cli       # Run CLI demo
    python main.py --test      # Run all tests
"""

import sys
import argparse


def run_gui():
    from src.gui.main_window import main
    main()


def run_cli_demo():
    """Run a command-line demonstration of all OS modules."""
    print("=" * 70)
    print("           PyNovaOS — Command Line Demonstration")
    print("=" * 70)

    from src.kernel.kernel import PyNovaOSKernel, SystemConfig
    from src.kernel.pcb import ProcessState
    from src.kernel.scheduler import (FCFSScheduler, SJFScheduler, 
                                     PriorityScheduler, RoundRobinScheduler)
    from src.memory.page_replacement import FIFO, LRU, Optimal
    from src.io.io_manager import IOManager, SCAN, CSCAN, SSTF

    # Boot kernel
    print("\n[1] Booting PyNovaOS Kernel...")
    kernel = PyNovaOSKernel()
    config = SystemConfig()
    kernel.boot(config)
    print("    ✓ Kernel initialized")
    print(f"    ✓ Memory: {config.memory_size} units")
    print(f"    ✓ Max Processes: {config.max_processes}")

    # Process Management
    print("\n[2] Process Management Demo")
    pm = kernel.get_process_manager()
    p1 = pm.create_process(burst_time=8, priority=2, memory_required=128)
    p2 = pm.create_process(burst_time=4, priority=1, memory_required=64)
    p3 = pm.create_process(burst_time=9, priority=3, memory_required=256)
    p4 = pm.create_process(burst_time=5, priority=2, memory_required=100)
    print(f"    ✓ Created P{p1.pid} (BT=8, PR=2)")
    print(f"    ✓ Created P{p2.pid} (BT=4, PR=1)")
    print(f"    ✓ Created P{p3.pid} (BT=9, PR=3)")
    print(f"    ✓ Created P{p4.pid} (BT=5, PR=2)")

    # CPU Scheduling
    print("\n[3] CPU Scheduling Demo")
    processes = pm.get_all_processes()
    scheduler = kernel.get_scheduler()

    for algo_class, name in [(FCFSScheduler, "FCFS"), 
                              (SJFScheduler, "SJF"),
                              (PriorityScheduler, "Priority"),
                              (RoundRobinScheduler, "Round Robin")]:
        if name == "Round Robin":
            scheduler.set_algorithm(algo_class(time_quantum=3))
        else:
            scheduler.set_algorithm(algo_class())
        completed = scheduler.run_schedule(processes)
        metrics = scheduler.calculate_metrics()
        print(f"    {name:12s} → Avg WT: {metrics.avg_waiting_time:6.2f} | Avg TAT: {metrics.avg_turnaround_time:6.2f}")

    # Memory Management
    print("\n[4] Memory Management Demo")
    mm = kernel.get_memory_manager()
    addr1 = mm.allocate(128, p1.pid)
    addr2 = mm.allocate(64, p2.pid)
    print(f"    ✓ Allocated 128 units to P{p1.pid} at address {addr1}")
    print(f"    ✓ Allocated 64 units to P{p2.pid} at address {addr2}")
    frag = mm.get_fragmentation()
    print(f"    ✓ External Fragmentation: {frag['external']} units")

    # Page Replacement
    print("\n[5] Page Replacement Demo")
    pages = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
    for algo_class, name in [(FIFO, "FIFO"), (LRU, "LRU"), (Optimal, "Optimal")]:
        algo = algo_class(3)
        algo.replace(pages)
        print(f"    {name:10s} → Page Faults: {algo.get_fault_count()}/12")

    # File System
    print("\n[6] File System Demo")
    fs = kernel.get_filesystem()
    fs.create_file("readme.txt", "Welcome to PyNovaOS!")
    fs.create_file("data.csv", "id,name,value\n1,test,100")
    fs.create_directory("docs")
    print(f"    ✓ Created readme.txt")
    print(f"    ✓ Created data.csv")
    print(f"    ✓ Created docs/ directory")
    print(f"    ✓ Current path: {fs.get_current_path()}")
    print(f"    ✓ Files: {fs.traverse()}")

    # Disk Scheduling
    print("\n[7] Disk Scheduling Demo")
    io = kernel.get_io_manager()
    for cyl in [98, 183, 37, 122, 14, 124, 65, 67]:
        io.add_request(cyl, 'read', 0, 0)
    for algo_class, name in [(SCAN, "SCAN"), (CSCAN, "C-SCAN"), (SSTF, "SSTF")]:
        io.set_scheduler(algo_class())
        result = io.process_requests()
        print(f"    {name:10s} → Total Seek: {result['total_seek']:4d} | Avg: {result['average_seek']}")
        io.clear_queue()
        for cyl in [98, 183, 37, 122, 14, 124, 65, 67]:
            io.add_request(cyl, 'read', 0, 0)

    # Concurrency
    print("\n[8] Concurrency & Synchronization Demo")
    sm = kernel.get_sync_manager()

    pc_result = sm.run_producer_consumer(buffer_size=5, items_to_produce=8)
    print(f"    ✓ Producer-Consumer: {pc_result['items_produced']} items processed")

    rw_result = sm.run_readers_writers(num_readers=2, num_writers=1)
    print(f"    ✓ Readers-Writers: {rw_result['total_reads']} reads, {rw_result['total_writes']} writes")

    banker_result = sm.run_bankers(
        num_processes=5, num_resources=3,
        available=[3, 3, 2],
        maximum=[[7,5,3],[3,2,2],[9,0,2],[2,2,2],[4,3,3]],
        request_process=1, request=[1, 0, 2]
    )
    print(f"    ✓ Banker's Algorithm: Request granted = {banker_result['granted']}")

    # Shutdown
    print("\n[9] Shutting down...")
    kernel.shutdown()
    print("    ✓ System shutdown complete")

    print("\n" + "=" * 70)
    print("              PyNovaOS Demo Completed Successfully!")
    print("=" * 70)


def run_tests():
    """Run unit tests for all modules."""
    import unittest
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Discover and run tests
    try:
        from tests.test_process_manager import TestProcessManager
        from tests.test_scheduler import TestScheduler
        from tests.test_memory import TestMemory
        from tests.test_filesystem import TestFileSystem
        from tests.test_sync import TestSync

        suite.addTests(loader.loadTestsFromTestCase(TestProcessManager))
        suite.addTests(loader.loadTestsFromTestCase(TestScheduler))
        suite.addTests(loader.loadTestsFromTestCase(TestMemory))
        suite.addTests(loader.loadTestsFromTestCase(TestFileSystem))
        suite.addTests(loader.loadTestsFromTestCase(TestSync))
    except ImportError as e:
        print(f"Warning: Could not load some tests: {e}")

    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)


def main():
    parser = argparse.ArgumentParser(description="PyNovaOS — Simulated Operating System")
    parser.add_argument("--cli", action="store_true", help="Run CLI demo")
    parser.add_argument("--test", action="store_true", help="Run unit tests")
    args = parser.parse_args()

    if args.test:
        run_tests()
    elif args.cli:
        run_cli_demo()
    else:
        run_gui()


if __name__ == "__main__":
    main()
