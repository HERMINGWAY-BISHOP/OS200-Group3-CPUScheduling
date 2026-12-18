import unittest
from .context_switch import ContextSwitch


class TestContextSwitch(unittest.TestCase):

    def test_initial_values(self):
        switcher = ContextSwitch(1)

        self.assertEqual(switcher.cost, 1)
        self.assertEqual(switcher.get_switch_count(), 0)

    def test_first_process_has_no_switch(self):
        switcher = ContextSwitch(1)

        cost = switcher.perform_switch("P1")

        self.assertEqual(cost, 0)
        self.assertEqual(switcher.get_switch_count(), 0)

    def test_switch_between_processes(self):
        switcher = ContextSwitch(1)

        switcher.perform_switch("P1")
        cost = switcher.perform_switch("P2")

        self.assertEqual(cost, 1)
        self.assertEqual(switcher.get_switch_count(), 1)

    def test_same_process_has_no_switch(self):
        switcher = ContextSwitch(1)

        switcher.perform_switch("P1")
        cost = switcher.perform_switch("P1")

        self.assertEqual(cost, 0)
        self.assertEqual(switcher.get_switch_count(), 0)

    def test_negative_cost_rejected(self):
        with self.assertRaises(ValueError):
            ContextSwitch(-1)

    def test_reset(self):
        switcher = ContextSwitch(1)

        switcher.perform_switch("P1")
        switcher.perform_switch("P2")

        switcher.reset()

        self.assertEqual(switcher.get_switch_count(), 0)
        self.assertIsNone(switcher.last_process)


if __name__ == "__main__":
    unittest.main()
