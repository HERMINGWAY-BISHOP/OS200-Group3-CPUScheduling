import sys
from loader import load_processes
from module1_fcfs_sjf import fcfs, sjf, srtf, print_result

path = sys.argv[1] if len(sys.argv) > 1 else "inputs/test1_basic.csv"
processes = load_processes(path)
for name, algorithm in (("FCFS", fcfs), ("SJF", sjf), ("SRTF", srtf)):
    print_result(name, algorithm(processes))