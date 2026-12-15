import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from loader import Process
from module1_fcfs_sjf import fcfs, sjf, srtf


def sample():
    return [
        Process("P1", 0, 8, 3),
        Process("P2", 1, 4, 1),
        Process("P3", 2, 9, 4),
        Process("P4", 3, 5, 2),
    ]


class TestModule1(unittest.TestCase):
    def test_fcfs(self):
        result = fcfs(sample())
        self.assertAlmostEqual(result["avg_waiting"], 8.75)
        self.assertAlmostEqual(result["avg_turnaround"], 15.25)

    def test_sjf(self):
        result = sjf(sample())
        self.assertAlmostEqual(result["avg_waiting"], 7.75)
        self.assertAlmostEqual(result["avg_turnaround"], 14.25)

    def test_srtf(self):
        result = srtf(sample())
        self.assertAlmostEqual(result["avg_waiting"], 6.5)
        self.assertAlmostEqual(result["avg_turnaround"], 13.0)

    def test_idle_gap(self):
        result = fcfs([Process("A", 0, 2), Process("B", 10, 3)])
        self.assertEqual(result["timeline"][1][0], "IDLE")
        self.assertEqual(result["rows"][1]["completion"], 13)


if __name__ == "__main__":
    unittest.main()