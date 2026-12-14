"""
Module 2: Round Robin and Priority with Aging
Owner: <LAMPTEY NII ODARTEI JOSHUA>  (index number: <225CS02000270)

Design decisions (also copied into the README and report):
1. Priority direction: a SMALLER number means HIGHER priority.
2. Round Robin tie rule: if a new process arrives at the same moment a
   quantum expires, the NEW ARRIVAL joins the queue BEFORE the preempted process.
3. Priority scheduling is NON-PREEMPTIVE.
4. Aging: every `aging_interval` time units a process has waited since
   arrival, its priority number drops by 1 (never below 0).
5. Priority ties: earlier arrival first, then smaller pid.
"""

from collections import deque


def _build_result(procs, timeline, first_start, completion):
    """Turn raw scheduling data into the shared result dictionary."""
    rows = []
    for p in sorted(procs, key=lambda p: (p.arrival, p.pid)):
        comp = completion[p.pid]
        turnaround = comp - p.arrival
        rows.append(
            {
                "pid": p.pid,
                "arrival": p.arrival,
                "burst": p.burst,
                "completion": comp,
                "turnaround": turnaround,
                "waiting": turnaround - p.burst,
                "response": first_start[p.pid] - p.arrival,
            }
        )
    n = len(rows)
    return {
        "timeline": timeline,
        "rows": rows,
        "avg_waiting": sum(r["waiting"] for r in rows) / n,
        "avg_turnaround": sum(r["turnaround"] for r in rows) / n,
        "avg_response": sum(r["response"] for r in rows) / n,
    }
