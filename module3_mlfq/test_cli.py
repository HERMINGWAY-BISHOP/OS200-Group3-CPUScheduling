import subprocess
import sys
import unittest
from pathlib import Path


MODULE_DIR = Path(__file__).resolve().parent
SIMULATOR = MODULE_DIR / "mlfq.py"


class TestCommandLineInterface(unittest.TestCase):

    def run_command(self, *arguments):
        return subprocess.run(
            [sys.executable, str(SIMULATOR), *arguments],
            cwd=MODULE_DIR,
            capture_output=True,
            text=True
        )

    def test_help_option(self):
        result = self.run_command("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("Multilevel Feedback Queue", result.stdout)
        self.assertIn("--context-switch-cost", result.stdout)

    def test_default_settings(self):
        result = self.run_command()

        self.assertEqual(result.returncode, 0)
        self.assertIn("Q0: 2 ms", result.stdout)
        self.assertIn("Q1: 4 ms", result.stdout)
        self.assertIn("Q2: 8 ms", result.stdout)

    def test_custom_queue_quanta(self):
        result = self.run_command(
            "test_cases/normal.csv", "3", "5", "10"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("Q0: 3 ms", result.stdout)
        self.assertIn("Q1: 5 ms", result.stdout)
        self.assertIn("Q2: 10 ms", result.stdout)

    def test_custom_context_switch_cost(self):
        result = self.run_command(
            "test_cases/normal.csv",
            "3", "5", "10",
            "--context-switch-cost", "2"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("Context-switch cost: 2 ms", result.stdout)

    def test_short_context_switch_option(self):
        result = self.run_command(
            "test_cases/normal.csv",
            "3", "5", "10",
            "-c", "2"
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("Context-switch cost: 2 ms", result.stdout)

    def test_zero_quantum_is_rejected(self):
        result = self.run_command(
            "test_cases/normal.csv", "0", "5", "10"
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("positive integers", result.stderr)

    def test_wrong_number_of_quanta_is_rejected(self):
        result = self.run_command(
            "test_cases/normal.csv", "3", "5"
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("exactly three", result.stderr)

    def test_negative_context_switch_cost_is_rejected(self):
        result = self.run_command(
            "test_cases/normal.csv",
            "3", "5", "10",
            "-c", "-1"
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("cannot be negative", result.stderr)


if __name__ == "__main__":
    unittest.main()
