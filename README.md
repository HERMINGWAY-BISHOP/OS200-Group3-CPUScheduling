# OS200-Group3-CPUScheduling
# OS200 Group CPU Scheduling Simulator

## Project Overview

This project is a Python-based CPU Scheduling Simulator developed for the OS200 Operating Systems course.

It implements different CPU scheduling algorithms and compares their performance using process scheduling metrics such as waiting time, turnaround time, response time, and completion time.

## Scheduling Algorithms

### Module 1: Basic CPU Scheduling
- First Come First Served (FCFS)
- Shortest Job First (SJF)
- Shortest Remaining Time First (SRTF)

### Module 2: Advanced CPU Scheduling
- Round Robin (RR)
- Priority Scheduling with Aging

### Module 3: Multilevel Feedback Queue
**Module Owner: Koranteng Kwaku Larbi**
- Multilevel Feedback Queue (MLFQ)
- Three scheduling queues (Q0, Q1, Q2)
- Configurable time quanta
- Context-switch overhead
- Process preemption
- Text-based and graphical Gantt charts

## Project Features

- Supports CSV and JSON process input files.
- Validates process information.
- Simulates multiple CPU scheduling algorithms.
- Calculates waiting, turnaround, response, and completion times.
- Displays scheduling timelines.
- Generates an SVG Gantt chart for MLFQ.
- Supports configurable scheduling parameters.
- Includes automated tests.

## Requirements

- Python 3
- pytest for running the automated test suite.

Install pytest if necessary:

```bash
python3 -m pip install pytest
```

## How to Run

Clone the repository:

```bash
git clone git@github.com:HERMINGWAY-BISHOP/OS200-Group3-CPUScheduling.git
```

Enter the project directory:

```bash
cd OS200-GroupNN-CPUScheduling
```

Run the simulator:

```bash
python3 main.py
```

Run with a specific input file:

```bash
python3 main.py inputs/test1_basic.csv
```

JSON input:

```bash
python3 main.py inputs/test2_mixed.json
```

## Custom Scheduling Parameters

Round Robin quantum:

```bash
python3 main.py inputs/test1_basic.csv --rr-quantum 3
```

Priority aging interval:

```bash
python3 main.py inputs/test1_basic.csv --aging-interval 2
```

MLFQ queue quanta and context-switch cost:

```bash
python3 main.py inputs/test1_basic.csv --quanta 3 5 10 -c 2
```

## Running Tests

Run the complete test suite:

```bash
python3 -m pytest -v
```

## Input Format

### CSV Example

```csv
pid,arrival,burst,priority
P1,0,5,2
P2,1,3,1
P3,2,4,3
```

The priority field is used by priority scheduling and may be omitted where it is not required.

### JSON Example

```json
{
  "processes": [
    {
      "pid": "P1",
      "arrival": 0,
      "burst": 5,
      "priority": 2
    },
    {
      "pid": "P2",
      "arrival": 1,
      "burst": 3,
      "priority": 1
    }
  ]
}
```

## Output Metrics

The simulator reports:

- **Waiting Time:** Time a process spends waiting in the ready queue.
- **Turnaround Time:** Total time from process arrival to completion.
- **Response Time:** Time from arrival until the process first receives CPU time.
- **Completion Time:** Time at which a process finishes execution.

## Team Project

Course: OS200 – Operating Systems

Project: CPU Scheduling Simulator
