import argparse

from loader import load_processes
from module1_fcfs_sjf import fcfs, sjf, srtf, print_result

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

    # Load shared processes for Module 1.
    processes = load_processes(args.file)

    print(f"Processes loaded: {len(processes)}")

    # Run Module 1 algorithms.
    print("\n========== MODULE 1 ==========")

    for name, algorithm in (
        ("FCFS", fcfs),
        ("SJF", sjf),
        ("SRTF", srtf),
    ):
        print_result(name, algorithm(processes))

    # Load fresh process dictionaries for MLFQ.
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

    # Generate the graphical Gantt chart.
    generate_gantt_chart(
        timeline,
        output_file="module3_mlfq/gantt_chart.svg"
    )

    print("\n====================================")
    print("ALL AVAILABLE ALGORITHMS COMPLETED")
    print("====================================")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        print(f"\nError: {error}")
