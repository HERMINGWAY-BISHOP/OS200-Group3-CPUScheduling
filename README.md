
# OS200 Group 3: CPU Scheduling Simulator

Operating Systems group project, Valley View University, Fall 2026.
This is Option 1, a CPU scheduling simulator written in Python.

## Modules and owners

| Module | Algorithms | Owner |
|---|---|---|
| 1 | FCFS, SJF, SRTF | Hermingway Hodoh |
| 2 | Round Robin, Priority with aging, comparison table | LAMPTEY NII ODARTEI JOSHUA |
| 3 | MLFQ and context-switch cost | to be added |

## Requirements

Python 3.12 or newer. Charts will need matplotlib (`pip install matplotlib`) once the visual display is added.
Module 2 tests use pytest (`pip install pytest`).

## Running Module 1

    python main.py inputs/test1_basic.csv
    python main.py inputs/test2_mixed.json
    python main.py inputs/test3_edge.csv

For each algorithm it prints the timeline, a per-process table, and the average waiting, turnaround and response times.


## Module 2: Round Robin and Priority with Aging

Owner: LAMPTEY NII ODARTEI JOSHUA

Design decisions:

- Smaller priority number = higher priority.
- Round Robin: a new arrival joins the queue before a process whose quantum just expired.
- Priority scheduling is non-preemptive.
- Aging: every `aging_interval` time units a process has waited, its priority number drops by 1 (minimum 0).
- Priority ties: earlier arrival first, then smaller pid.

Run the comparison table (arguments: input file, time quantum, aging interval):

    python comparison.py inputs/test1_basic.csv 2 3
    python comparison.py inputs/test1_basic.csv 4 3

Draw a Gantt chart (arguments: input file, algorithm, parameter):

    python gantt.py inputs/test1_basic.csv rr 2
    python gantt.py inputs/test1_basic.csv priority 3

Run Module 2 tests:

    python -m pytest tests

AI use: I used Claude (an AI assistant) while working on Module 2. It explained Round Robin, priority scheduling and aging, helped me plan the Git workflow, and provided draft code for `module2_rr_priority.py`, `comparison.py`, `gantt.py` and `tests/test_module2.py`. The codewas run on all three input files, fixed problems (for example, merging consecutive Round Robin segments in the timeline).





## Input files

Each file lists processes with pid, arrival, burst and priority. CSV and JSON are both accepted.

- `test1_basic.csv`: four processes with staggered arrivals
- `test2_mixed.json`: five processes, one long job and several short ones
- `test3_edge.csv`: idle time in the middle, and three processes arriving together

## Tests

    python -m unittest discover -s tests -v