import csv
import sys
from collections import deque
from context_switch import ContextSwitch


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


def load_processes(filename, quanta=None):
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


if __name__ == "__main__":

    try:
        csv_file = (
            sys.argv[1]
            if len(sys.argv) > 1
            else DEFAULT_CSV_FILE
        )

        quanta = DEFAULT_QUANTA.copy()
        context_switch_cost = DEFAULT_CONTEXT_SWITCH_COST

        if len(sys.argv) > 2:
            if len(sys.argv) != 6:
                raise ValueError(
                    "Usage: python3 mlfq.py FILE.csv Q0 Q1 Q2 CS_COST"
                )

            quanta = [int(value) for value in sys.argv[2:5]]
            context_switch_cost = int(sys.argv[5])

        if any(q <= 0 for q in quanta):
            raise ValueError("Queue time quanta must be positive.")

        if context_switch_cost < 0:
            raise ValueError("Context-switch cost cannot be negative.")

        processes = load_processes(csv_file, quanta)

        print(f"\nPROCESSES LOADED FROM: {csv_file}")

        for p in processes:
            print(
                f"{p['pid']} | "
                f"Arrival: {p['arrival']} | "
                f"Burst: {p['burst']}"
            )

        simulate_mlfq(
            processes,
            quanta,
            context_switch_cost
        )

    except (FileNotFoundError, ValueError, KeyError) as error:
        print(f"Error: {error}")
