"""Compare the vector lines in Wu et al.'s print Fig. 2f with its source workbook."""
import argparse
import csv
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


def workbook_series(workbook):
    # Resolve 'f' through the workbook relationships, independent of sheet order.
    with zipfile.ZipFile(workbook) as archive:
        book = ET.fromstring(archive.read("xl/workbook.xml"))
        sheet = next(s for s in book.findall(".//{*}sheet") if s.get("name") == "f")
        relation_id = next(v for k, v in sheet.attrib.items() if k.endswith("}id"))
        relations = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        target = next(r.get("Target") for r in relations if r.get("Id") == relation_id)
        content = ET.fromstring(archive.read("xl/" + target))
    cells = {c.get("r"): c.findtext("{*}v") for c in content.findall(".//{*}c")}
    return [(int(cells[f"D{i}"]), float(cells[f"C{i}"]), float(cells[f"B{i}"]))
            for i in range(2, 12)]


def plot_geometry(pdf):
    # In the linked print edition the vector artwork on PDF page 3 is form Xf3.
    # qpdf exposes its decoded PDF drawing commands without rasterizing any marks.
    def qpdf(*args):
        return subprocess.check_output(["qpdf", *args, str(pdf)]).decode("latin1")

    pages = qpdf("--show-pages")
    page_id = re.search(r"^page 3: (\d+) 0 R", pages, re.MULTILINE)[1]
    form_id = re.search(r"/Xf3 (\d+) 0 R", qpdf("--show-object=" + page_id))[1]
    stream = qpdf("--show-object=" + form_id, "--filtered-stream-data")

    # Identify the bottom-right chart by its clipping rectangle, in PDF page points.
    # The rectangle's lower-left corner is (size 1, ratio 0), upper-right (10, 3).
    clip = re.search(r"\n(386\.79[\d]*) (562\.23[\d]*) ([\d.]+) ([\d.]+) re\s+W\s+n\s+", stream)
    if clip is None:
        raise ValueError("Panel 2f clipping rectangle missing in the supplied print PDF.")
    x0, y0, width, height = map(float, clip.groups())
    panel = stream[clip.end():].split("Q\nQ", 1)[0]
    paths = {}
    for ink, metric in [(r"\.067 \.467 \.2", "disruption"), (r"\.533 \.133 \.333", "citation")]:
        match = re.search(ink + r" scn\s+q\s+1 0 0 1 ([\d.]+) ([\d.]+) cm\s+(.*?)\nh\s+f", panel, re.S)
        if match is None:
            raise ValueError(f"Missing {metric} stroke in panel 2f.")
        tx, ty = map(float, match.groups()[:2])
        paths[metric] = [(tx + float(x), ty + float(y))
                         for x, y in re.findall(r"([\d.\-]+) ([\d.\-]+) [ml]", match[3])]
    return (x0, y0, width, height), paths


def stroke_midpoint(outline, x):
    crossings = [y1 + (x - x1) * (y2 - y1) / (x2 - x1)
                 for (x1, y1), (x2, y2) in zip(outline, outline[1:] + outline[:1])
                 if min(x1, x2) < x < max(x1, x2)]
    if len(crossings) != 2:
        raise ValueError("Expected two edges of one continuous stroke.")
    return sum(crossings) / 2


def vertex_ratio(outline, axes, size):
    x0, y0, width, height = axes
    x = x0 + (size - 1) * width / 9
    sides = ([1] if size == 1 else [-1] if size == 10 else [-1, 1])
    # The curves are filled outlines with beveled joins. Extrapolate each straight
    # centerline to the tick from two points clear of the join and average the sides.
    vertices = [2 * stroke_midpoint(outline, x + side)
                - stroke_midpoint(outline, x + 2 * side) for side in sides]
    return 3 * (sum(vertices) / len(vertices) - y0) / height


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="Published print PDF with vector artwork.")
    parser.add_argument("xlsx", type=Path, help="Nature Source Data Fig. 2 workbook.")
    parser.add_argument("--output", type=Path, default=Path("data/figure2f-scale-audit.csv"))
    args = parser.parse_args()
    axes, paths = plot_geometry(args.pdf)
    rows = []
    for size, disruption, citation in workbook_series(args.xlsx):
        green = vertex_ratio(paths["disruption"], axes, size)
        red = vertex_ratio(paths["citation"], axes, size)
        rows.append((size, disruption, green, disruption / 14, citation, red))
    with args.output.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("team_size", "workbook_disruption", "pdf_disruption",
                         "workbook_div_14", "workbook_citation", "pdf_citation"))
        for size, d, g, d14, c, r in rows:
            writer.writerow((size, d, f"{g:.8f}", f"{d14:.8f}", c, f"{r:.8f}"))
    # Fit the unrounded coordinates through the origin before checking the fixed divisor.
    divisor = sum(g * d for _, d, g, _, _, _ in rows) / sum(g * g for _, _, g, _, _, _ in rows)
    green_error = max(abs(g - d14) for _, _, g, d14, _, _ in rows)
    red_error = max(abs(r - c) for _, _, _, _, c, r in rows)
    caption_error = max(abs(g - d * .05 / .69) for _, d, g, _, _, _ in rows)
    print(f"Best-fitting green divisor: {divisor:.6f}")
    print(f"Max absolute differences: green with divisor 14 = {green_error:.8f}, "
          f"red unchanged = {red_error:.8f}, green with 0.05/0.69 = {caption_error:.8f}")


if __name__ == "__main__":
    main()
