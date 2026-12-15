from loader import Process


def _add(timeline, pid, start, end):
    if timeline and timeline[-1][0] == pid and timeline[-1][2] == start:
        timeline[-1] = (pid, timeline[-1][1], end)
    else:
        timeline.append((pid, start, end))


def _result(processes, timeline):
    first_start = {}
    finish = {}
    for pid, start, end in timeline:
        if pid == "IDLE":
            continue
        first_start.setdefault(pid, start)
        finish[pid] = end
    rows = []
    for p in processes:
        turnaround = finish[p.pid] - p.arrival
        rows.append({
            "pid": p.pid,
            "arrival": p.arrival,
            "burst": p.burst,
            "completion": finish[p.pid],
            "turnaround": turnaround,
            "waiting": turnaround - p.burst,
            "response": first_start[p.pid] - p.arrival,
        })
    n = len(rows)
    return {
        "timeline": timeline,
        "rows": rows,
        "avg_waiting": sum(r["waiting"] for r in rows) / n,
        "avg_turnaround": sum(r["turnaround"] for r in rows) / n,
        "avg_response": sum(r["response"] for r in rows) / n,
    }


def fcfs(processes):
    timeline = []
    time = 0
    for p in sorted(processes, key=lambda p: (p.arrival, p.pid)):
        if time < p.arrival:
            _add(timeline, "IDLE", time, p.arrival)
            time = p.arrival
        _add(timeline, p.pid, time, time + p.burst)
        time += p.burst
    return _result(processes, timeline)


def sjf(processes):
    pending = sorted(processes, key=lambda p: (p.arrival, p.pid))
    timeline = []
    time = 0
    while pending:
        ready = [p for p in pending if p.arrival <= time]
        if not ready:
            next_arrival = min(p.arrival for p in pending)
            _add(timeline, "IDLE", time, next_arrival)
            time = next_arrival
            continue
        chosen = min(ready, key=lambda p: (p.burst, p.arrival, p.pid))
        _add(timeline, chosen.pid, time, time + chosen.burst)
        time += chosen.burst
        pending.remove(chosen)
    return _result(processes, timeline)


def srtf(processes):
    remaining = {p.pid: p.burst for p in processes}
    timeline = []
    time = 0
    done = 0
    while done < len(processes):
        ready = [p for p in processes if p.arrival <= time and remaining[p.pid] > 0]
        if not ready:
            _add(timeline, "IDLE", time, time + 1)
            time += 1
            continue
        chosen = min(ready, key=lambda p: (remaining[p.pid], p.arrival, p.pid))
        _add(timeline, chosen.pid, time, time + 1)
        remaining[chosen.pid] -= 1
        time += 1
        if remaining[chosen.pid] == 0:
            done += 1
    return _result(processes, timeline)


def print_result(name, result):
    print(f"\n=== {name} ===")
    print("Timeline: " + " ".join(f"[{s}-{e} {pid}]" for pid, s, e in result["timeline"]))
    print(f"{'PID':<6}{'Arrival':<9}{'Burst':<7}{'Done':<7}{'TAT':<6}{'WT':<6}{'RT':<6}")
    for r in result["rows"]:
        print(f"{r['pid']:<6}{r['arrival']:<9}{r['burst']:<7}{r['completion']:<7}"
              f"{r['turnaround']:<6}{r['waiting']:<6}{r['response']:<6}")
    print(f"Average waiting: {result['avg_waiting']:.2f}")
    print(f"Average turnaround: {result['avg_turnaround']:.2f}")
    print(f"Average response: {result['avg_response']:.2f}")