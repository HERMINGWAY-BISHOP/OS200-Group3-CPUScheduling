import unittest
import tempfile
import os
import io
from contextlib import redirect_stdout

from .mlfq import (
    load_processes,
    simulate_mlfq,
    validate_scheduler_settings
)


class TestMLFQ(unittest.TestCase):

    def create_csv(self, content):
        """Create a temporary CSV file for testing."""
        temp = tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".csv",
            delete=False
        )
        temp.write(content)
        temp.close()
        self.addCleanup(os.unlink, temp.name)
        return temp.name
    def create_json(self, content):
        """Create a temporary JSON file for testing."""
        temp = tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".json",
            delete=False
        )
        temp.write(content)
        temp.close()
        self.addCleanup(os.unlink, temp.name)
        return temp.name

    def test_load_processes_from_json(self):
        filename = self.create_json(
            '[{"pid":"P1","arrival":0,"burst":5},'
            '{"pid":"P2","arrival":2,"burst":3}]'
        )

        processes = load_processes(filename)

        self.assertEqual(len(processes), 2)
        self.assertEqual(processes[0]["pid"], "P1")
        self.assertEqual(processes[1]["pid"], "P2")
        self.assertEqual(processes[0]["remaining"], 5)

    def test_load_processes_from_wrapped_json(self):
        filename = self.create_json(
            '{"processes": ['
            '{"pid":"P1","arrival":0,"burst":5},'
            '{"pid":"P2","arrival":2,"burst":3}'
            ']}'
        )

        processes = load_processes(filename)

        self.assertEqual(len(processes), 2)
        self.assertEqual(processes[0]["pid"], "P1")
        self.assertEqual(processes[1]["pid"], "P2")
        self.assertEqual(processes[0]["remaining"], 5)

    def test_json_processes_are_sorted_by_arrival(self):
        filename = self.create_json(
            '[{"pid":"P2","arrival":5,"burst":3},'
            '{"pid":"P1","arrival":0,"burst":4}]'
        )

        processes = load_processes(filename)

        self.assertEqual(processes[0]["pid"], "P1")
        self.assertEqual(processes[1]["pid"], "P2")

    def test_reject_invalid_json(self):
        filename = self.create_json(
            '[{"pid":"P1","arrival":0,"burst":5}'
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_empty_json_list(self):
        filename = self.create_json("[]")

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_json_missing_pid(self):
        filename = self.create_json(
            '[{"arrival":0,"burst":5}]'
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_negative_json_arrival(self):
        filename = self.create_json(
            '[{"pid":"P1","arrival":-1,"burst":5}]'
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_zero_json_burst(self):
        filename = self.create_json(
            '[{"pid":"P1","arrival":0,"burst":0}]'
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_duplicate_json_process_ids(self):
        filename = self.create_json(
            '[{"pid":"P1","arrival":0,"burst":5},'
            '{"pid":"P1","arrival":2,"burst":3}]'
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_unsupported_file_format(self):
        filename = self.create_json(
            '[{"pid":"P1","arrival":0,"burst":5}]'
        )

        with self.assertRaises(ValueError):
            load_processes(filename + ".txt")

    def test_load_processes_from_csv(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,5\n"
            "P2,2,3\n"
        )

        processes = load_processes(filename)

        self.assertEqual(len(processes), 2)
        self.assertEqual(processes[0]["pid"], "P1")
        self.assertEqual(processes[1]["pid"], "P2")

    def test_reject_negative_arrival(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,-1,5\n"
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_zero_burst(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,0\n"
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_duplicate_process_ids(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,5\n"
            "P1,2,3\n"
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_processes_are_sorted_by_arrival(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P2,5,3\n"
            "P1,0,4\n"
        )

        processes = load_processes(filename)

        self.assertEqual(processes[0]["pid"], "P1")
        self.assertEqual(processes[1]["pid"], "P2")

    def test_process_demoted_after_q0_quantum(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,3\n"
        )

        processes = load_processes(filename)

        output = io.StringIO()

        with redirect_stdout(output):
            simulate_mlfq(processes)

        result = output.getvalue()

        self.assertIn("moves from Q0 to Q1", result)
        self.assertIn("P1 COMPLETED", result)

    def test_all_processes_complete(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,2\n"
            "P2,0,3\n"
        )

        processes = load_processes(filename)

        output = io.StringIO()

        with redirect_stdout(output):
            simulate_mlfq(processes)

        result = output.getvalue()

        self.assertIn("P1 COMPLETED", result)
        self.assertIn("P2 COMPLETED", result)
        self.assertIn("SIMULATION RESULTS", result)


    def test_hand_calculated_single_process_result(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,2\n"
        )

        processes = load_processes(filename)
        output = io.StringIO()

        with redirect_stdout(output):
            simulate_mlfq(processes)

        result = output.getvalue()

        self.assertIn(
            "P1 | Waiting: 0 ms | Turnaround: 2 ms | Completion: 2 ms",
            result
        )
        self.assertIn("Total elapsed time: 2 ms", result)
        self.assertIn("Context switches: 0", result)
        self.assertIn("Average waiting time: 0.00 ms", result)
        self.assertIn("Average turnaround time: 2.00 ms", result)


    def test_single_process_returns_correct_timeline(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,2\n"
        )

        processes = load_processes(filename)
        output = io.StringIO()

        with redirect_stdout(output):
            timeline = simulate_mlfq(processes)

        self.assertEqual(timeline, [("P1(Q0)", 0, 2)])


    def test_q0_arrival_preempts_running_q1_process(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,8\n"
            "P2,3,2\n"
        )

        processes = load_processes(filename)
        output = io.StringIO()

        with redirect_stdout(output):
            simulate_mlfq(
                processes,
                quanta=[2, 4, 8],
                context_switch_cost=0
            )

        result = output.getvalue()

        self.assertIn("P1 PREEMPTED", result)
        self.assertIn("Running P2 in Q0", result)

        preemption_position = result.index("P1 PREEMPTED")
        p2_position = result.index("Running P2 in Q0")

        self.assertLess(preemption_position, p2_position)
        self.assertIn("P1 COMPLETED", result)
        self.assertIn("P2 COMPLETED", result)

    def test_q0_arrival_during_context_switch_gets_priority(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,4\n"
            "P2,0,4\n"
            "P3,7,1\n"
        )

        processes = load_processes(filename)
        output = io.StringIO()

        with redirect_stdout(output):
            simulate_mlfq(
                processes,
                quanta=[2, 4, 8],
                context_switch_cost=2
            )

        result = output.getvalue()

        self.assertIn("P3 arrives and enters Q0", result)
        self.assertIn("Time 8: Running P3 in Q0", result)

        p3_position = result.index("Time 8: Running P3 in Q0")
        p1_position = result.index("Running P1 in Q1")

        self.assertLess(p3_position, p1_position)
        self.assertIn("P3 COMPLETED", result)


    def test_reject_missing_csv_headers(self):
        filename = self.create_csv("")

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_incorrect_csv_columns(self):
        filename = self.create_csv(
            "pid,start,duration\n"
            "P1,0,5\n"
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_empty_process_id(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            ",0,5\n"
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_missing_arrival(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,,5\n"
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_missing_burst(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,\n"
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_non_numeric_arrival(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,abc,5\n"
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_non_numeric_burst(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,abc\n"
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_duplicate_csv_headers(self):
        filename = self.create_csv(
            "pid,arrival,arrival\n"
            "P1,0,5\n"
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_reject_extra_csv_values(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,5,unexpected\n"
        )

        with self.assertRaises(ValueError):
            load_processes(filename)

    def test_accept_blank_lines_between_processes(self):
        filename = self.create_csv(
            "pid,arrival,burst\n"
            "P1,0,5\n"
            "\n"
            "P2,2,3\n"
        )

        processes = load_processes(filename)

        self.assertEqual(len(processes), 2)
        self.assertEqual(processes[0]["pid"], "P1")
        self.assertEqual(processes[1]["pid"], "P2")

    def test_reject_wrong_number_of_quanta(self):
        with self.assertRaises(ValueError):
            validate_scheduler_settings([2, 4])

    def test_reject_zero_quantum(self):
        with self.assertRaises(ValueError):
            validate_scheduler_settings([2, 0, 8])

    def test_reject_negative_quantum(self):
        with self.assertRaises(ValueError):
            validate_scheduler_settings([2, -4, 8])

    def test_reject_non_integer_quantum(self):
        with self.assertRaises(ValueError):
            validate_scheduler_settings([2, 4.5, 8])

    def test_reject_negative_context_switch_cost(self):
        with self.assertRaises(ValueError):
            validate_scheduler_settings([2, 4, 8], -1)

    def test_reject_non_integer_context_switch_cost(self):
        with self.assertRaises(ValueError):
            validate_scheduler_settings([2, 4, 8], 1.5)

    def test_accept_zero_context_switch_cost(self):
        settings = validate_scheduler_settings([2, 4, 8], 0)
        self.assertEqual(settings, [2, 4, 8])


if __name__ == "__main__":
    unittest.main()
