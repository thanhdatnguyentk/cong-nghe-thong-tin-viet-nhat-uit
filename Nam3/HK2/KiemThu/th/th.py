#!/usr/bin/env python3
"""Generate Exercise 3 and 4 deliverables without external packages.

The course plan uses RStudio. This script mirrors the same calculations and
creates the required PDF plots in environments where R is not installed.
"""

from __future__ import annotations

import csv
import math
import statistics
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "lecture12-materials" / "data12.csv"


def fmt_num(value: float) -> str:
    text = f"{value:.10f}".rstrip("0").rstrip(".")
    return text if text else "0"


def pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


class PdfCanvas:
    def __init__(self, width: int = 792, height: int = 612) -> None:
        self.width = width
        self.height = height
        self.commands: list[str] = []

    def raw(self, command: str) -> None:
        self.commands.append(command)

    def text(
        self,
        x: float,
        y: float,
        text: str,
        size: int = 10,
        align: str = "left",
        color: tuple[float, float, float] = (0, 0, 0),
        rotate: int = 0,
    ) -> None:
        escaped = pdf_escape(text)
        approx_width = len(text) * size * 0.53
        if align == "center":
            x -= approx_width / 2
        elif align == "right":
            x -= approx_width

        r, g, b = color
        if rotate == 90:
            matrix = f"0 1 -1 0 {x:.2f} {y:.2f} Tm"
        else:
            matrix = f"1 0 0 1 {x:.2f} {y:.2f} Tm"

        self.raw(
            "BT "
            f"{r:.3f} {g:.3f} {b:.3f} rg /F1 {size} Tf "
            f"{matrix} ({escaped}) Tj ET"
        )

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        color: tuple[float, float, float] = (0, 0, 0),
        width: float = 1,
    ) -> None:
        r, g, b = color
        self.raw(
            f"{width:.2f} w {r:.3f} {g:.3f} {b:.3f} RG "
            f"{x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S"
        )

    def rect(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        fill: tuple[float, float, float] | None = None,
        stroke: tuple[float, float, float] | None = None,
        line_width: float = 0.75,
    ) -> None:
        if fill is not None:
            r, g, b = fill
            self.raw(
                f"{r:.3f} {g:.3f} {b:.3f} rg "
                f"{x:.2f} {y:.2f} {width:.2f} {height:.2f} re f"
            )
        if stroke is not None:
            r, g, b = stroke
            self.raw(
                f"{line_width:.2f} w {r:.3f} {g:.3f} {b:.3f} RG "
                f"{x:.2f} {y:.2f} {width:.2f} {height:.2f} re S"
            )

    def polyline(
        self,
        points: list[tuple[float, float]],
        color: tuple[float, float, float] = (0, 0, 0),
        width: float = 1.5,
    ) -> None:
        if not points:
            return
        r, g, b = color
        path = [f"{points[0][0]:.2f} {points[0][1]:.2f} m"]
        path.extend(f"{x:.2f} {y:.2f} l" for x, y in points[1:])
        self.raw(f"{width:.2f} w {r:.3f} {g:.3f} {b:.3f} RG " + " ".join(path) + " S")

    def save(self, path: Path) -> None:
        stream = ("\n".join(self.commands) + "\n").encode("latin-1")
        objects = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {self.width} {self.height}] "
                "/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"
            ).encode("latin-1"),
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            b"<< /Length " + str(len(stream)).encode("latin-1") + b" >>\nstream\n" + stream + b"endstream",
        ]

        output = bytearray(b"%PDF-1.4\n")
        offsets = [0]
        for index, obj in enumerate(objects, start=1):
            offsets.append(len(output))
            output.extend(f"{index} 0 obj\n".encode("latin-1"))
            output.extend(obj)
            output.extend(b"\nendobj\n")

        xref_offset = len(output)
        output.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
        output.extend(b"0000000000 65535 f \n")
        for offset in offsets[1:]:
            output.extend(f"{offset:010d} 00000 n \n".encode("latin-1"))
        output.extend(
            (
                f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
                f"startxref\n{xref_offset}\n%%EOF\n"
            ).encode("latin-1")
        )
        path.write_bytes(output)


def nice_number(value: float, should_round: bool) -> float:
    if value == 0:
        return 0
    exponent = math.floor(math.log10(abs(value)))
    fraction = abs(value) / (10**exponent)
    if should_round:
        if fraction < 1.5:
            nice_fraction = 1
        elif fraction < 3:
            nice_fraction = 2
        elif fraction < 7:
            nice_fraction = 5
        else:
            nice_fraction = 10
    else:
        if fraction <= 1:
            nice_fraction = 1
        elif fraction <= 2:
            nice_fraction = 2
        elif fraction <= 5:
            nice_fraction = 5
        else:
            nice_fraction = 10
    return math.copysign(nice_fraction * (10**exponent), value)


def nice_ticks(data_min: float, data_max: float, tick_count: int = 6) -> list[float]:
    if data_min == data_max:
        return [data_min]
    nice_range = nice_number(data_max - data_min, False)
    spacing = nice_number(nice_range / (tick_count - 1), True)
    graph_min = math.floor(data_min / spacing) * spacing
    graph_max = math.ceil(data_max / spacing) * spacing
    ticks = []
    value = graph_min
    while value <= graph_max + spacing / 2:
        ticks.append(0 if abs(value) < spacing / 1000 else value)
        value += spacing
    return ticks


def quantile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def read_data() -> tuple[list[int], list[int]]:
    with DATA_FILE.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    return [int(row["CC"]) for row in rows], [int(row["BUG"]) for row in rows]


def draw_axes(
    canvas: PdfCanvas,
    title: str,
    x_label: str,
    y_label: str,
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
) -> tuple[float, float, float, float, callable, callable]:
    left, bottom, width, height = 78.0, 82.0, 660.0, 418.0
    right = left + width
    top = bottom + height

    def x_map(value: float) -> float:
        return left + (value - x_min) / (x_max - x_min) * width

    def y_map(value: float) -> float:
        return bottom + (value - y_min) / (y_max - y_min) * height

    canvas.text(canvas.width / 2, 562, title, size=18, align="center")
    canvas.text(canvas.width / 2, 38, x_label, size=12, align="center")
    canvas.text(24, canvas.height / 2, y_label, size=12, align="center", rotate=90)

    for tick in nice_ticks(y_min, y_max):
        if tick < y_min - 1e-9 or tick > y_max + 1e-9:
            continue
        y = y_map(tick)
        canvas.line(left, y, right, y, color=(0.86, 0.86, 0.86), width=0.5)
        canvas.text(left - 10, y - 3, fmt_num(tick), size=9, align="right", color=(0.2, 0.2, 0.2))

    for tick in nice_ticks(x_min, x_max):
        if tick < x_min - 1e-9 or tick > x_max + 1e-9:
            continue
        x = x_map(tick)
        canvas.line(x, bottom, x, top, color=(0.86, 0.86, 0.86), width=0.5)
        canvas.line(x, bottom, x, bottom - 4, color=(0, 0, 0), width=0.75)
        canvas.text(x, bottom - 20, fmt_num(tick), size=9, align="center", color=(0.2, 0.2, 0.2))

    canvas.line(left, bottom, right, bottom, width=1)
    canvas.line(left, bottom, left, top, width=1)
    return left, bottom, width, height, x_map, y_map


def create_histogram_pdf(values: list[float], output_file: Path) -> None:
    bin_count = math.ceil(math.log2(len(values)) + 1)
    x_min = min(values)
    x_max = max(values)
    bin_width = (x_max - x_min) / bin_count
    counts = [0] * bin_count
    for value in values:
        index = int((value - x_min) / bin_width)
        if index == bin_count:
            index -= 1
        counts[index] += 1

    y_max = max(nice_ticks(0, max(counts)))
    canvas = PdfCanvas()
    _, bottom, _, _, x_map, y_map = draw_axes(
        canvas,
        "Histogram of log(CC)",
        "log(CC)",
        "Frequency",
        x_min,
        x_max,
        0,
        y_max,
    )

    for index, count in enumerate(counts):
        start = x_min + index * bin_width
        end = start + bin_width
        x1 = x_map(start) + 1.5
        x2 = x_map(end) - 1.5
        bar_height = y_map(count) - bottom
        canvas.rect(
            x1,
            bottom,
            max(0.5, x2 - x1),
            bar_height,
            fill=(0.60, 0.40, 0.80),
            stroke=(0.30, 0.10, 0.50),
        )

    canvas.text(738, 508, f"n = {len(values)}", size=9, align="right", color=(0.25, 0.25, 0.25))
    canvas.save(output_file)


def create_density_pdf(values: list[float], output_file: Path) -> float:
    n = len(values)
    stddev = statistics.stdev(values)
    iqr = quantile(values, 0.75) - quantile(values, 0.25)
    scale = min(stddev, iqr / 1.34)
    if scale <= 0:
        scale = stddev if stddev > 0 else (max(values) - min(values)) / 4
    bandwidth = 0.9 * scale * (n ** (-0.2))
    if bandwidth <= 0:
        bandwidth = (max(values) - min(values)) / 100

    x_min = min(values) - 3 * bandwidth
    x_max = max(values) + 3 * bandwidth
    grid_count = 240
    xs = [x_min + (x_max - x_min) * i / (grid_count - 1) for i in range(grid_count)]
    coefficient = 1 / (n * bandwidth * math.sqrt(2 * math.pi))
    density = [
        coefficient * sum(math.exp(-0.5 * ((x - value) / bandwidth) ** 2) for value in values)
        for x in xs
    ]

    y_max = max(nice_ticks(0, max(density)))
    canvas = PdfCanvas()
    _, _, _, _, x_map, y_map = draw_axes(
        canvas,
        "Kernel Density of log(CC)",
        "log(CC)",
        "Density",
        x_min,
        x_max,
        0,
        y_max,
    )
    canvas.polyline([(x_map(x), y_map(y)) for x, y in zip(xs, density)], color=(0.90, 0.20, 0.30), width=2.5)
    canvas.text(
        738,
        508,
        f"Gaussian KDE, bw = {fmt_num(bandwidth)}",
        size=9,
        align="right",
        color=(0.25, 0.25, 0.25),
    )
    canvas.save(output_file)
    return bandwidth


def write_results(
    cc_values: list[int],
    bug_values: list[int],
    log_label: str,
    bandwidth: float,
) -> None:
    buggy = [cc for cc, bug in zip(cc_values, bug_values) if bug == 1]
    non_buggy = [cc for cc, bug in zip(cc_values, bug_values) if bug == 0]

    text = f"""# Exercise 3 & 4 Results

Dataset: lecture12-materials/data12.csv

- Data rows: {len(cc_values)}
- Minimum CC: {min(cc_values)}
- Maximum CC: {max(cc_values)}
- Log transform used for plots: {log_label}

## Exercise 3

- cc_histogram.pdf: histogram of {log_label}
- cc_density.pdf: kernel density estimation of {log_label} using Gaussian KDE, bandwidth {fmt_num(bandwidth)}

## Exercise 4

| Module group | Count | Mean CC | Median CC |
|---|---:|---:|---:|
| Buggy (BUG == 1) | {len(buggy)} | {fmt_num(statistics.mean(buggy))} | {fmt_num(statistics.median(buggy))} |
| Non-buggy (BUG == 0) | {len(non_buggy)} | {fmt_num(statistics.mean(non_buggy))} | {fmt_num(statistics.median(non_buggy))} |
"""
    (ROOT / "exercise_3_4_results.md").write_text(text, encoding="utf-8")


def main() -> None:
    cc_values, bug_values = read_data()
    has_zero = any(value == 0 for value in cc_values)
    log_values = [math.log(value + 1) if has_zero else math.log(value) for value in cc_values]
    log_label = "log(CC + 1)" if has_zero else "log(CC)"

    create_histogram_pdf(log_values, ROOT / "cc_histogram.pdf")
    bandwidth = create_density_pdf(log_values, ROOT / "cc_density.pdf")
    write_results(cc_values, bug_values, log_label, bandwidth)

    buggy = [cc for cc, bug in zip(cc_values, bug_values) if bug == 1]
    non_buggy = [cc for cc, bug in zip(cc_values, bug_values) if bug == 0]
    print(f"Generated cc_histogram.pdf and cc_density.pdf using {log_label}.")
    print(f"Data rows: {len(cc_values)}; min CC: {min(cc_values)}; max CC: {max(cc_values)}")
    print(f"BUG==1 mean CC: {fmt_num(statistics.mean(buggy))}; median CC: {fmt_num(statistics.median(buggy))}")
    print(
        "BUG==0 mean CC: "
        f"{fmt_num(statistics.mean(non_buggy))}; median CC: {fmt_num(statistics.median(non_buggy))}"
    )


if __name__ == "__main__":
    main()