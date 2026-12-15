"""
Comparison table: runs every algorithm on the same input.
Owner: <LAMPTEY NII ODARTEI JOSHUA>  (shared task, Module 2 owner)

Each algorithm is a (name, function) pair. The function takes a list of
Process objects and returns the shared result dictionary:
timeline, rows, avg_waiting, avg_turnaround, avg_response.
"""

import sys
from loader import load_processes
from module1_fcfs_sjf import fcfs, sjf, srtf
from module2_rr_priority import round_robin, priority_aging

# MLFQ row is added by Member 3 once simulate_mlfq returns the shared
# result dictionary.


def get_algorithms(quantum=2, aging_interval=3):
    """List of (name, function) pairs. Append new modules here."""
    return [
        ("FCFS", fcfs),
        ("SJF", sjf),
        ("SRTF", srtf),
        (f"RR q={quantum}", lambda p: round_robin(p, quantum)),
        (
            f"Priority aging={aging_interval}",
            lambda p: priority_aging(p, aging_interval),
        ),
    ]


def print_comparison(path, quantum=2, aging_interval=3):
    print(f"\nInput: {path}  (quantum={quantum}, aging interval={aging_interval})")
    print(f"{'Algorithm':<24}{'Avg Wait':>10}{'Avg TAT':>10}{'Avg Resp':>10}")
    print("-" * 54)
    for name, func in get_algorithms(quantum, aging_interval):
        procs = load_processes(path)  # fresh copy for each algorithm
        r = func(procs)
        print(
            f"{name:<24}{r['avg_waiting']:>10.2f}"
            f"{r['avg_turnaround']:>10.2f}{r['avg_response']:>10.2f}"
        )


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/test1_basic.csv"
    q = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    a = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    print_comparison(path, q, a)
