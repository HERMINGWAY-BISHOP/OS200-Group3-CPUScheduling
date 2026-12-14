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


def round_robin(processes, quantum):
    """Round Robin with a settable time quantum."""
    if quantum <= 0:
        raise ValueError("quantum must be greater than 0")
    if not processes:
        raise ValueError("no processes given")

    procs = sorted(processes, key=lambda p: (p.arrival, p.pid))
    n = len(procs)
    remaining = {p.pid: p.burst for p in procs}
    first_start, completion = {}, {}
    timeline = []
    queue = deque()
    t = 0
    i = 0  # index of the next process that has not yet arrived

    while len(completion) < n:
        # admit everything that has arrived by time t
        while i < n and procs[i].arrival <= t:
            queue.append(procs[i])
            i += 1

        if not queue:  # CPU idle: jump to the next arrival
            nxt = procs[i].arrival
            timeline.append(("IDLE", t, nxt))
            t = nxt
            continue

        p = queue.popleft()
        run = min(quantum, remaining[p.pid])
        start = t
        t += run
        first_start.setdefault(p.pid, start)
        remaining[p.pid] -= run
        timeline.append((p.pid, start, t))

        # new arrivals go in BEFORE the preempted process (tie rule)
        while i < n and procs[i].arrival <= t:
            queue.append(procs[i])
            i += 1

        if remaining[p.pid] > 0:
            queue.append(p)
        else:
            completion[p.pid] = t

    return _build_result(procs, timeline, first_start, completion)


def priority_aging(processes, aging_interval):
    """Non-preemptive priority scheduling with aging (smaller number = higher priority)."""
    if aging_interval <= 0:
        raise ValueError("aging_interval must be greater than 0")
    if not processes:
        raise ValueError("no processes given")

    procs = sorted(processes, key=lambda p: (p.arrival, p.pid))
    n = len(procs)
    waiting_list = []
    first_start, completion = {}, {}
    timeline = []
    t = 0
    i = 0

    def effective(p):
        return max(0, p.priority - (t - p.arrival) // aging_interval)

    while len(completion) < n:
        while i < n and procs[i].arrival <= t:
            waiting_list.append(procs[i])
            i += 1

        if not waiting_list:  # idle gap
            nxt = procs[i].arrival
            timeline.append(("IDLE", t, nxt))
            t = nxt
            continue

        # lowest effective priority; ties -> earlier arrival, then smaller pid
        p = min(waiting_list, key=lambda p: (effective(p), p.arrival, p.pid))
        waiting_list.remove(p)

        start = t
        t += p.burst
        first_start[p.pid] = start
        completion[p.pid] = t
        if timeline and timeline[-1][0] == p.pid and timeline[-1][2] == start:
            timeline[-1] = (p.pid, timeline[-1][1], t)   # extend previous segment
        else:
            timeline.append((p.pid, start, t))

    return _build_result(procs, timeline, first_start, completion)
