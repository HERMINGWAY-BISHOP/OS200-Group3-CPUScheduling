import argparse

from loader import load_processes
from module1_fcfs_sjf import fcfs, sjf, srtf, print_result
from module2_rr_priority import round_robin, priority_aging

from module3_mlfq.mlfq import (
    load_processes as load_mlfq_processes,
    simulate_mlfq,
    DEFAULT_CONTEXT_SWITCH_COST,
)

from module3_mlfq.gantt_chart import generate_gantt_chart


def main():
    parser = argparse.ArgumentParser(
        description="CPU Scheduling Simulator"
    )

    parser.add_argument(
        "file",
        nargs="?",
        default="inputs/test1_basic.csv",
        help="CSV or JSON process input file"
    )

    parser.add_argument(
        "--rr-quantum",
        type=int,
        default=2,
        help="Round Robin time quantum"
    )

    parser.add_argument(
        "--aging-interval",
        type=int,
        default=3,
        help="Priority scheduling aging interval"
    )

    parser.add_argument(
        "--quanta",
        nargs=3,
        type=int,
        help="MLFQ queue time quanta"
    )

    parser.add_argument(
        "-c",
        "--context-switch-cost",
        type=int,
        default=DEFAULT_CONTEXT_SWITCH_COST,
        help="MLFQ context-switch cost"
    )

    args = parser.parse_args()

    print("\n====================================")
    print("     CPU SCHEDULING SIMULATOR")
    print("====================================")
    print(f"Input file: {args.file}")

    # Load shared processes.
    processes = load_processes(args.file)

    print(f"Processes loaded: {len(processes)}")

    # Module 1
    print("\n========== MODULE 1 ==========")

    for name, algorithm in (
        ("FCFS", fcfs),
        ("SJF", sjf),
        ("SRTF", srtf),
    ):
        print_result(name, algorithm(processes))

    # Module 2
    print("\n========== MODULE 2 ==========")

    rr_result = round_robin(
        processes,
        args.rr_quantum
    )
    print_result(
        f"ROUND ROBIN (Quantum={args.rr_quantum})",
        rr_result
    )

    priority_result = priority_aging(
        processes,
        args.aging_interval
    )
    print_result(
        f"PRIORITY WITH AGING (Interval={args.aging_interval})",
        priority_result
    )

    # Module 3
    print("\n========== MODULE 3: MLFQ ==========")

    mlfq_processes = load_mlfq_processes(
        args.file,
        args.quanta
    )

    timeline = simulate_mlfq(
        mlfq_processes,
        quanta=args.quanta,
        context_switch_cost=args.context_switch_cost
    )

    # Generate graphical MLFQ Gantt chart.
    generate_gantt_chart(
        timeline,
        output_file="module3_mlfq/gantt_chart.svg"
    )

    print("\n====================================")
    print("ALL SCHEDULING ALGORITHMS COMPLETED")
    print("====================================")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        print(f"\nError: {error}")
