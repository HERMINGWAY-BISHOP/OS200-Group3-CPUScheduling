import xml.etree.ElementTree as ET
from pathlib import Path


def generate_gantt_chart(timeline, output_file="gantt_chart.svg"):
    """
    Generate an SVG Gantt chart from MLFQ timeline segments.

    Each segment must contain:
        (label, start_time, end_time)
    """

    if not timeline:
        raise ValueError("Timeline cannot be empty.")

    for segment in timeline:
        if len(segment) != 3:
            raise ValueError("Each timeline segment must have 3 values.")

        label, start, end = segment

        if not isinstance(label, str) or not label:
            raise ValueError("Segment labels must be non-empty strings.")

        if (
            not isinstance(start, int)
            or not isinstance(end, int)
            or start < 0
            or end <= start
        ):
            raise ValueError("Invalid timeline start or end time.")

    previous_end = 0

    for label, start, end in timeline:
        if start != previous_end:
            raise ValueError("Timeline segments must be continuous and ordered.")
        previous_end = end

    chart_width = 1000
    left_margin = 90
    right_margin = 40
    top_margin = 100
    bar_height = 65

    total_time = timeline[-1][2]
    usable_width = chart_width - left_margin - right_margin
    scale = usable_width / total_time

    chart_height = 230

    svg = ET.Element(
        "svg",
        {
            "xmlns": "http://www.w3.org/2000/svg",
            "width": str(chart_width),
            "height": str(chart_height),
            "viewBox": f"0 0 {chart_width} {chart_height}",
        },
    )

    def add_text(x, y, value, size=14, weight="normal"):
        ET.SubElement(
            svg,
            "text",
            {
                "x": str(x),
                "y": str(y),
                "font-family": "Arial, sans-serif",
                "font-size": str(size),
                "font-weight": weight,
                "text-anchor": "middle",
                "fill": "#222222",
            },
        ).text = str(value)

    add_text(chart_width / 2, 35, "MLFQ CPU SCHEDULING GANTT CHART", 20, "bold")

    add_text(left_margin / 2, top_margin + 40, "CPU", 16, "bold")

    colors = {
        "CS": "#F4B942",
        "IDLE": "#D9D9D9",
    }

    for label, start, end in timeline:
        x = left_margin + start * scale
        width = (end - start) * scale

        if label in colors:
            fill = colors[label]
        else:
            fill = "#8CC7E8"

        ET.SubElement(
            svg,
            "rect",
            {
                "x": f"{x:.2f}",
                "y": str(top_margin),
                "width": f"{width:.2f}",
                "height": str(bar_height),
                "fill": fill,
                "stroke": "#333333",
                "stroke-width": "1",
            },
        )

        if width >= 35:
            add_text(
                x + width / 2,
                top_margin + 39,
                label,
                12,
                "bold",
            )

    axis_y = top_margin + bar_height

    ET.SubElement(
        svg,
        "line",
        {
            "x1": str(left_margin),
            "y1": str(axis_y),
            "x2": str(chart_width - right_margin),
            "y2": str(axis_y),
            "stroke": "#222222",
        },
    )

    tick_interval = max(1, total_time // 10)

    ticks = list(range(0, total_time, tick_interval))

    if not ticks or ticks[-1] != total_time:
        ticks.append(total_time)

    for tick in ticks:
        x = left_margin + tick * scale

        ET.SubElement(
            svg,
            "line",
            {
                "x1": f"{x:.2f}",
                "y1": str(axis_y),
                "x2": f"{x:.2f}",
                "y2": str(axis_y + 8),
                "stroke": "#222222",
            },
        )

        add_text(x, axis_y + 27, tick, 12)

    add_text(chart_width / 2, 215, "Time (ms)", 14, "bold")

    tree = ET.ElementTree(svg)
    ET.indent(tree, space="  ")

    tree.write(
        output_file,
        encoding="unicode",
        xml_declaration=True,
    )

    print(f"\nGraphical Gantt chart saved to: {Path(output_file).resolve()}")


if __name__ == "__main__":
    sample_timeline = [
        ("P1(Q0)", 0, 3),
        ("CS", 3, 5),
        ("P2(Q0)", 5, 8),
        ("IDLE", 8, 10),
    ]

    generate_gantt_chart(sample_timeline)
