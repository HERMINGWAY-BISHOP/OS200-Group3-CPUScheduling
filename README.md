
# OS200 Group 3: CPU Scheduling Simulator

Operating Systems group project, Valley View University, Fall 2026.
This is Option 1, a CPU scheduling simulator written in Python.

## Modules and owners

| Module | Algorithms | Owner |
|---|---|---|
| 1 | FCFS, SJF, SRTF | Hermingway Hodoh |
| 2 | Round Robin, Priority with aging | to be added |
| 3 | MLFQ and context-switch cost | to be added |

## Requirements

Python 3.12 or newer. Charts will need matplotlib (`pip install matplotlib`) once the visual display is added.

## Running Module 1

    python main.py inputs/test1_basic.csv
    python main.py inputs/test2_mixed.json
    python main.py inputs/test3_edge.csv

For each algorithm it prints the timeline, a per-process table, and the average waiting, turnaround and response times.

## Input files

Each file lists processes with pid, arrival, burst and priority. CSV and JSON are both accepted.

- `test1_basic.csv`: four processes with staggered arrivals
- `test2_mixed.json`: five processes, one long job and several short ones
- `test3_edge.csv`: idle time in the middle, and three processes arriving together

## Tests

    python -m unittest discover -s tests -v