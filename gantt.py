"""
Gantt chart for any scheduler result (timeline of (pid, start, end)).
Owner: <LAMPTEY NII ODARTEI JOSHUA>  (shared task: visual display)
"""

import sys
import matplotlib.pyplot as plt
from loader import load_processes
from module1_fcfs_sjf import fcfs, sjf, srtf
from module2_rr_priority import round_robin, priority_aging


def draw_gantt(result, title="Gantt chart"):
    timeline = result["timeline"]
    pids = sorted({pid for pid, _, _ in timeline if pid != "IDLE"})
    palette = plt.cm.tab10
    color_of = {pid: palette(i % 10) for i, pid in enumerate(pids)}

    fig, ax = plt.subplots(figsize=(11, 2.5))
    for pid, start, end in timeline:
        color = "lightgray" if pid == "IDLE" else color_of[pid]
        ax.barh(0, end - start, left=start, color=color, edgecolor="black")
        ax.text((start + end) / 2, 0, pid, ha="center", va="center")

    boundaries = sorted({s for _, s, _ in timeline} | {timeline[-1][2]})
    ax.set_xticks(boundaries)
    ax.set_yticks([])
    ax.set_xlabel("Time")
    ax.set_title(title)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    # usage: python gantt.py <file> <fcfs|sjf|srtf|rr|priority> [parameter]
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/test1_basic.csv"
    algo = sys.argv[2] if len(sys.argv) > 2 else "rr"
    param = int(sys.argv[3]) if len(sys.argv) > 3 else 2

    procs = load_processes(path)
    if algo == "fcfs":
        result = fcfs(procs)
    elif algo == "sjf":
        result = sjf(procs)
    elif algo == "srtf":
        result = srtf(procs)
    elif algo == "priority":
        result = priority_aging(procs, param)
    else:
        result = round_robin(procs, param)

    draw_gantt(result, f"{algo.upper()} on {path} (parameter={param})")
