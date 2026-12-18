import csv
import json
import argparse
from pathlib import Path
from collections import deque
try:
    from .context_switch import ContextSwitch
    from .gantt_chart import generate_gantt_chart
except ImportError:
    from context_switch import ContextSwitch
    from gantt_chart import generate_gantt_chart


DEFAULT_QUANTA = [2, 4, 8]
QUEUE_NAMES = ["Q0", "Q1", "Q2"]
DEFAULT_CONTEXT_SWITCH_COST = 1
DEFAULT_CSV_FILE = "processes.csv"


def validate_scheduler_settings(
    quanta=None,
    context_switch_cost=DEFAULT_CONTEXT_SWITCH_COST
):
    """Validate MLFQ queue quanta and context-switch cost."""

    if quanta is None:
        quanta = DEFAULT_QUANTA

    if not isinstance(quanta, (list, tuple)) or len(quanta) != 3:
        raise ValueError("Exactly three queue time quanta are required.")

    if any(type(q) is not int or q <= 0 for q in quanta):
        raise ValueError("Queue time quanta must be positive integers.")

    if type(context_switch_cost) is not int or context_switch_cost < 0:
        raise ValueError(
            "Context-switch cost must be a non-negative integer."
        )

    return list(quanta)


def _load_csv_processes(filename, quanta=None):
    """Load and validate processes from a CSV file."""

    quanta = validate_scheduler_settings(quanta)
    processes = []

    with open(filename, "r", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("CSV file is empty or has no header.")

        # Normalize column names.
        headers = [
            header.strip().lower() if header else ""
            for header in reader.fieldnames
        ]

        if len(headers) != len(set(headers)):
            raise ValueError("CSV contains duplicate column names.")

        required = {"pid", "arrival", "burst"}

        if not required.issubset(headers):
            raise ValueError(
                "CSV must contain pid, arrival and burst columns."
            )

        reader.fieldnames = headers

        for row in reader:
            row_number = reader.line_num

            # Reject rows containing more values than the header.
            if None in row:
                raise ValueError(
                    f"CSV row {row_number} contains extra values."
                )

            pid = (row.get("pid") or "").strip()
            arrival_text = (row.get("arrival") or "").strip()
            burst_text = (row.get("burst") or "").strip()

            if not pid:
                raise ValueError(
                    f"CSV row {row_number}: Process ID cannot be empty."
                )

            if not arrival_text:
                raise ValueError(
                    f"CSV row {row_number}: Arrival time cannot be empty."
                )

            if not burst_text:
                raise ValueError(
                    f"CSV row {row_number}: Burst time cannot be empty."
                )

            try:
                arrival = int(arrival_text)
            except ValueError:
                raise ValueError(
                    f"CSV row {row_number}: Arrival time must be an integer."
                )

            try:
                burst = int(burst_text)
            except ValueError:
                raise ValueError(
                    f"CSV row {row_number}: Burst time must be an integer."
                )

            if arrival < 0:
                raise ValueError(
                    f"CSV row {row_number}: Arrival time cannot be negative."
                )

            if burst <= 0:
                raise ValueError(
                    f"CSV row {row_number}: Burst time must be positive."
                )

            processes.append({
                "pid": pid,
                "arrival": arrival,
                "burst": burst,
                "remaining": burst,
                "queue": 0,
                "quantum_left": quanta[0],
                "completion": None,
                "ready_since": arrival,
                "waiting": 0
            })

    if not processes:
        raise ValueError("No processes found in CSV.")

    pids = [p["pid"] for p in processes]

    if len(pids) != len(set(pids)):
        raise ValueError("Process IDs must be unique.")

    return sorted(
        processes,
        key=lambda p: (p["arrival"], p["pid"])
    )



def _load_json_processes(filename, quanta=None):
    """Load and validate processes from a JSON file."""

    quanta = validate_scheduler_settings(quanta)

    try:
        with open(filename, "r", encoding="utf-8") as file:
            records = json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON in {filename}: {error}"
        )

    # Accept either a list or an object containing a processes list.
    if isinstance(records, dict):
        if "processes" not in records:
            raise ValueError(
                "JSON object must contain a 'processes' list."
            )
        records = records["processes"]

    if not isinstance(records, list):
        raise ValueError("JSON must contain a list of processes.")

    if not records:
        raise ValueError("No processes found in JSON.")

    processes = []

    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            raise ValueError(
                f"JSON process {index} must be an object."
            )

        for field in ("pid", "arrival", "burst"):
            if field not in record:
                raise ValueError(
                    f"JSON process {index}: Missing {field}."
                )

        pid = record["pid"]
        arrival = record["arrival"]
        burst = record["burst"]

        if not isinstance(pid, str) or not pid.strip():
            raise ValueError(
                f"JSON process {index}: Process ID must be a non-empty string."
            )

        if type(arrival) is not int or arrival < 0:
            raise ValueError(
                f"JSON process {index}: Arrival must be a non-negative integer."
            )

        if type(burst) is not int or burst <= 0:
            raise ValueError(
                f"JSON process {index}: Burst must be a positive integer."
            )

        processes.append({
            "pid": pid.strip(),
            "arrival": arrival,
            "burst": burst,
            "remaining": burst,
            "queue": 0,
            "quantum_left": quanta[0],
            "completion": None,
            "ready_since": arrival,
            "waiting": 0
        })

    pids = [process["pid"] for process in processes]

    if len(pids) != len(set(pids)):
        raise ValueError("Process IDs must be unique.")

    return sorted(
        processes,
        key=lambda process: (
            process["arrival"],
            process["pid"]
        )
    )


def load_processes(filename, quanta=None):
    """Load processes automatically from CSV or JSON."""

    extension = Path(filename).suffix.lower()

    if extension == ".csv":
        return _load_csv_processes(filename, quanta)

    if extension == ".json":
        return _load_json_processes(filename, quanta)

    raise ValueError(
        "Unsupported file format. Please use a .csv or .json file."
    )


def simulate_mlfq(
    processes,
    quanta=None,
    context_switch_cost=DEFAULT_CONTEXT_SWITCH_COST
):
    quanta = validate_scheduler_settings(quanta, context_switch_cost)

    queues = [deque(), deque(), deque()]
    timeline = []

    time = 0
    completed = 0
    total = len(processes)

    arrival_index = 0
    running = None

    switcher = ContextSwitch(context_switch_cost)

    def add_arrivals():
        nonlocal arrival_index

        while (
            arrival_index < len(processes)
            and processes[arrival_index]["arrival"] <= time
        ):
            p = processes[arrival_index]

            p["queue"] = 0
            p["quantum_left"] = quanta[0]
            p["ready_since"] = p["arrival"]

            queues[0].append(p)

            print(
                f"Time {time}: {p['pid']} arrives and enters Q0"
            )

            arrival_index += 1

    def highest_queue():
        for index, queue in enumerate(queues):
            if queue:
                return index

        return None

    def add_segment(label, start, end):
        if start == end:
            return

        if (
            timeline
            and timeline[-1][0] == label
            and timeline[-1][2] == start
        ):
            timeline[-1] = (
                label,
                timeline[-1][1],
                end
            )
        else:
            timeline.append((label, start, end))

    print("\nMLFQ CPU SCHEDULING SIMULATOR")
    print("=" * 45)

    print("\nQUEUE SETTINGS")

    for i, quantum in enumerate(quanta):
        print(f"{QUEUE_NAMES[i]}: {quantum} ms")

    print(f"Context-switch cost: {context_switch_cost} ms")

    while completed < total:

        add_arrivals()

        # Higher-priority queues can preempt lower-priority processes.
        if running is not None:
            higher = highest_queue()

            if higher is not None and higher < running["queue"]:
                print(f"Time {time}: {running['pid']} PREEMPTED")

                running["ready_since"] = time
                queues[running["queue"]].appendleft(running)
                running = None

        if running is None:
            selected_queue = highest_queue()

            if selected_queue is None:
                if arrival_index < total:
                    next_time = processes[arrival_index]["arrival"]

                    add_segment("IDLE", time, next_time)
                    time = next_time
                    switcher.set_current_process(None)
                    continue

                break

            candidate = queues[selected_queue][0]

            if switcher.needs_switch(candidate["pid"]):
                previous = switcher.last_process
                cost = switcher.begin_switch()

                print(
                    f"Time {time}: CONTEXT SWITCH "
                    f"({previous} to another process)"
                )

                add_segment("CS", time, time + cost)

                for _ in range(cost):
                    time += 1
                    add_arrivals()

                selected_queue = highest_queue()

            if selected_queue is None:
                continue

            running = queues[selected_queue].popleft()

            switcher.set_current_process(running["pid"])

            running["waiting"] += time - running["ready_since"]

        pid = running["pid"]
        queue_name = QUEUE_NAMES[running["queue"]]

        print(f"Time {time}: Running {pid} in {queue_name}")

        add_segment(
            f"{pid}({queue_name})",
            time,
            time + 1
        )

        running["remaining"] -= 1
        running["quantum_left"] -= 1

        time += 1
        add_arrivals()

        if running["remaining"] == 0:
            running["completion"] = time
            completed += 1

            print(f"Time {time}: {pid} COMPLETED")
            running = None

        elif running["quantum_left"] == 0:
            old_queue = running["queue"]

            if running["queue"] < 2:
                running["queue"] += 1

            running["quantum_left"] = quanta[running["queue"]]

            print(
                f"Time {time}: {pid} quantum expired; "
                f"moves from {QUEUE_NAMES[old_queue]} "
                f"to {QUEUE_NAMES[running['queue']]}"
            )

            running["ready_since"] = time
            queues[running["queue"]].append(running)

            running = None

    print("\n" + "=" * 45)
    print("SIMULATION RESULTS")
    print("=" * 45)

    print("\nGANTT CHART")

    for label, start, end in timeline:
        print(f"| {label} {start}-{end} ", end="")

    print("|")

    print(f"\nTotal elapsed time: {time} ms")
    print(f"Context switches: {switcher.get_switch_count()}")

    total_waiting = 0
    total_turnaround = 0

    print("\nPROCESS METRICS")

    for p in processes:
        turnaround = p["completion"] - p["arrival"]

        total_waiting += p["waiting"]
        total_turnaround += turnaround

        print(
            f"{p['pid']} | "
            f"Waiting: {p['waiting']} ms | "
            f"Turnaround: {turnaround} ms | "
            f"Completion: {p['completion']} ms"
        )

    print(
        f"\nAverage waiting time: "
        f"{total_waiting / total:.2f} ms"
    )

    print(
        f"Average turnaround time: "
        f"{total_turnaround / total:.2f} ms"
    )

    return timeline


def positive_integer(value):
    """Accept only positive integers."""
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"{value!r} is not a valid integer."
        )

    if number <= 0:
        raise argparse.ArgumentTypeError(
            "Queue time quanta must be positive integers."
        )

    return number


def non_negative_integer(value):
    """Accept only non-negative integers."""
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"{value!r} is not a valid integer."
        )

    if number < 0:
        raise argparse.ArgumentTypeError(
            "Context-switch cost cannot be negative."
        )

    return number


def parse_arguments():
    """Read and validate command-line arguments."""

    parser = argparse.ArgumentParser(
        description="Multilevel Feedback Queue CPU Scheduling Simulator"
    )

    parser.add_argument(
        "file",
        nargs="?",
        default=DEFAULT_CSV_FILE,
        help="CSV or JSON file containing process information "
             "(default: processes.csv)"
    )

    parser.add_argument(
        "quanta",
        nargs="*",
        type=positive_integer,
        metavar="QUANTUM",
        help="Exactly three queue quanta: Q0 Q1 Q2"
    )

    parser.add_argument(
        "--context-switch-cost",
        "-c",
        type=non_negative_integer,
        default=DEFAULT_CONTEXT_SWITCH_COST,
        help="Context-switch cost in milliseconds "
             "(default: 1)"
    )

    args = parser.parse_args()

    if len(args.quanta) not in (0, 3):
        parser.error(
            "Provide either no queue quanta or exactly three: Q0 Q1 Q2."
        )

    if args.quanta:
        args.quanta = args.quanta
    else:
        args.quanta = DEFAULT_QUANTA.copy()

    return args


def main():
    """Run the MLFQ simulator from command-line arguments."""

    args = parse_arguments()

    processes = load_processes(args.file, args.quanta)

    print(f"\nPROCESSES LOADED FROM: {args.file}")

    for process in processes:
        print(
            f"{process['pid']} | "
            f"Arrival: {process['arrival']} | "
            f"Burst: {process['burst']}"
        )

    timeline = simulate_mlfq(
        processes,
        args.quanta,
        args.context_switch_cost
    )

    generate_gantt_chart(timeline)


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, ValueError, KeyError) as error:
        print(f"Error: {error}")
