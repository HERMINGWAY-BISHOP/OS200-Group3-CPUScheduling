import unittest
import tempfile
from pathlib import Path
import xml.etree.ElementTree as ET

from .gantt_chart import generate_gantt_chart


class TestGanttChart(unittest.TestCase):

    def test_chart_is_generated_successfully(self):
        timeline = [
            ("P1(Q0)", 0, 4),
            ("CS", 4, 5),
            ("P2(Q0)", 5, 9),
            ("IDLE", 9, 10),
        ]

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "chart.svg"
            generate_gantt_chart(timeline, output)

            self.assertTrue(output.exists())

            tree = ET.parse(output)
            root = tree.getroot()

            self.assertTrue(root.tag.endswith("svg"))

            chart_text = " ".join(
                element.text or ""
                for element in root.iter()
            )

            self.assertIn("P1(Q0)", chart_text)
            self.assertIn("P2(Q0)", chart_text)
            self.assertIn("CS", chart_text)
            self.assertIn("IDLE", chart_text)

    def test_empty_timeline_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_gantt_chart([])

    def test_invalid_segment_length_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_gantt_chart([("P1", 0)])

    def test_invalid_time_range_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_gantt_chart([("P1", 5, 3)])

    def test_non_continuous_timeline_is_rejected(self):
        timeline = [
            ("P1", 0, 3),
            ("P2", 5, 8),
        ]

        with self.assertRaises(ValueError):
            generate_gantt_chart(timeline)


if __name__ == "__main__":
    unittest.main()
