# Module 3: Multilevel Feedback Queue (MLFQ) CPU Scheduling

## 1. Overview

This module implements a Multilevel Feedback Queue (MLFQ) CPU scheduling simulator.

MLFQ uses multiple priority queues. Processes begin in the highest-priority queue and move to lower-priority queues when they use their allocated time quantum without completing.

This implementation also supports context-switch overhead, CSV process input, text-based and graphical SVG Gantt charts, and process performance metrics.

## 2. Features

- Three priority queues: Q0, Q1, and Q2.
- Configurable time quantum for each queue.
- Configurable context-switch cost.
- Process information loaded from CSV and JSON files.
- Process arrival and burst-time tracking.
- Automatic process demotion between queues.
- Preemption when a higher-priority process arrives.
- CPU idle-time tracking.
- Text-based Gantt chart.
- Automatic graphical SVG Gantt chart generation.
- Gantt chart validation tests.
- Waiting time and turnaround time calculations.
- Completion-time reporting.
- Command-line help and argument validation.
- Unit tests for scheduling and context switching.

## 3. Project Files

| File or Folder | Description |
|---|---|
| mlfq.py | Main MLFQ scheduling simulator |
| context_switch.py | Context-switch management |
| gantt_chart.py | Graphical SVG Gantt chart generation |
| test_gantt_chart.py | Graphical Gantt chart unit tests |
| test_cli.py | Command-line interface tests |
| test_mlfq.py | MLFQ unit tests |
| test_context_switch.py | Context-switch unit tests |
| processes.csv | Default process input |
| test_cases/normal.csv | Normal arrival scenario |
| test_cases/normal.json | Normal arrival scenario in JSON format |
| test_cases/simultaneous_arrivals.csv | Simultaneous arrival scenario |
| test_cases/late_arrival.csv | Late arrival scenario |

## 4. Requirements

- Python 3
- No external Python packages are required.

Check your Python version:

    python3 --version

## 5. Running the Simulator

Navigate to the module directory:

    cd module3_mlfq

Run with the default process file and settings:

    python3 mlfq.py

Run with a selected CSV or JSON file:

    python3 mlfq.py test_cases/normal.csv

Run using a JSON file:

    python3 mlfq.py test_cases/normal.json 3 5 10 -c 2

Display command-line help:

    python3 mlfq.py --help

Every successful simulation also generates a graphical SVG Gantt chart named `gantt_chart.svg` in the module directory. Open it with:

    xdg-open gantt_chart.svg

## 6. Custom Scheduling Parameters

The simulator accepts three optional queue time quanta after the CSV or JSON filename.

Example:

    python3 mlfq.py test_cases/normal.csv 3 5 10

This configures:

- Q0 time quantum: 3 ms
- Q1 time quantum: 5 ms
- Q2 time quantum: 10 ms

The context-switch cost can be changed using the --context-switch-cost option or its shorter form -c.

Example:

    python3 mlfq.py test_cases/normal.csv 3 5 10 --context-switch-cost 2

Or:

    python3 mlfq.py test_cases/normal.csv 3 5 10 -c 2

This sets the context-switch cost to 2 ms.

All queue time quanta must be positive integers. The context-switch cost must be a non-negative integer.

## 7. Input File Formats

CSV files must contain these three columns:

    pid,arrival,burst
    P1,0,10
    P2,1,5
    P3,2,8

| Column | Meaning |
|---|---|
| pid | Unique process identifier |
| arrival | Process arrival time in milliseconds |
| burst | Total CPU execution time required |

Arrival times cannot be negative, and burst times must be greater than zero. Process IDs must be unique.

JSON files must contain a list of process objects. Each object must have three fields: pid, arrival, and burst.

Example JSON format:

    [
        {
            "pid": "P1",
            "arrival": 0,
            "burst": 10
        },
        {
            "pid": "P2",
            "arrival": 1,
            "burst": 5
        }
    ]

Both CSV and JSON inputs are validated before scheduling.

## 8. Test Scenarios

Three input scenarios are provided.

### Normal arrivals

    python3 mlfq.py test_cases/normal.csv 3 5 10

Tests processes arriving at different times.

### Simultaneous arrivals

    python3 mlfq.py test_cases/simultaneous_arrivals.csv 3 5 10

Tests multiple processes arriving at the same time.

### Late arrivals

    python3 mlfq.py test_cases/late_arrival.csv 3 5 10

Tests CPU idle periods between process arrivals.

You can add a context-switch cost to any scenario using:

    --context-switch-cost 2

## 9. Running Unit Tests

Run all module tests:

    python3 -m unittest discover -v

The current test suite contains 56 passing tests covering:

- CSV and JSON loading and validation.
- Invalid arrival and burst values.
- Duplicate process identifiers and headers.
- Process ordering.
- Queue demotion.
- Process completion.
- Higher-priority process preemption.
- Context-switch arrival handling.
- Hand-calculated scheduling results.
- Context-switch counting and reset.
- Invalid scheduling parameters.
- Graphical Gantt chart generation and input validation.

## 10. Performance Metrics

### Completion Time

The time at which a process finishes execution.

### Turnaround Time

    Turnaround Time = Completion Time - Arrival Time

### Waiting Time

    Waiting Time = Turnaround Time - Burst Time

The simulator includes context-switch overhead in elapsed time and waiting-time calculations.

### Average Waiting Time

    Average Waiting Time = Total Waiting Time / Number of Processes

### Average Turnaround Time

    Average Turnaround Time = Total Turnaround Time / Number of Processes

### Context Switches

The number of switches between different processes. Transitions from idle to a process are not counted.

## 11. Output

The simulator displays:

- Queue configuration.
- Process arrival messages.
- Scheduling activity.
- Queue demotion messages.
- Context-switch events.
- Gantt chart.
- Total elapsed time.
- Number of context switches.
- Individual waiting and turnaround times.
- Average waiting and turnaround times.

## 12. Testing Status

The module currently has 56 passing unit tests.

Run the unit-test command above to verify the results.
