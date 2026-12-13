import sys
from loader import load_processes

path = sys.argv[1] if len(sys.argv) > 1 else "inputs/test1_basic.csv"
for p in load_processes(path):
    print(p)