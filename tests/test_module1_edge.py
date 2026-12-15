import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from loader import load_processes
from module1_fcfs_sjf import fcfs, sjf, srtf


def edge_processes():
    return load_processes(os.path.join(ROOT, "inputs", "test3_edge.csv"))


class TestEdgeCase(unittest.TestCase):
    def test_fcfs_edge(self):
        result = fcfs(edge_processes())
        self.assertAlmostEqual(result["avg_waiting"], 2.0)
        self.assertAlmostEqual(result["avg_turnaround"], 4.6)

    def test_sjf_edge(self):
        result = sjf(edge_processes())
        self.assertAlmostEqual(result["avg_waiting"], 1.2)
        self.assertAlmostEqual(result["avg_turnaround"], 3.8)

    def test_srtf_edge(self):
        result = srtf(edge_processes())
        self.assertAlmostEqual(result["avg_waiting"], 1.2)
        self.assertAlmostEqual(result["avg_turnaround"], 3.8)

    def test_idle_gap_is_shown(self):
        result = fcfs(edge_processes())
        idle = [entry for entry in result["timeline"] if entry[0] == "IDLE"]
        self.assertIn(("IDLE", 12, 20), idle)


if __name__ == "__main__":
    unittest.main()