"""Cross-check fresh reproduction outputs against the bundled article records and workbook extracts."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np


def reproduction_evidence(directory):
    with np.load("data/articles-sample.npz") as sample:
        score = sample["D"]
        solo = score[sample["team"] == 1]
        boundary = len(score) - math.ceil(.05 * len(score))
        cutoff = float(np.partition(score, boundary)[boundary])
        tie_weight = (.05 * len(score) - (score > cutoff).sum()) / (score == cutoff).sum()
        group_n = len(solo)
        hits = int((solo >= cutoff).sum())
        sample_n = len(score)
    ref = json.loads((directory / "sample-reference.json").read_text())
    with (directory / "sample-summary.csv").open(newline="") as stream:
        row = next(r for r in csv.DictReader(stream) if r["team_size"] == "1" and r["estimate_name"] == "top_D_ratio")
    weighted = ((solo > cutoff).sum() + tie_weight * (solo == cutoff).sum()) / (group_n * .05)
    if (ref["n"] != sample_n or ref["d_tail_cut"] != cutoff or not np.isclose(ref["d_boundary_weight"], tie_weight) or int(row["n"]) != group_n
            or not np.isclose(float(row["estimate"]), weighted)):
        raise ValueError("Sample count, disruption cutoff or tail estimate disagrees with article records.")
    def points(path):
        with path.open(newline="") as stream:
            return {(r["stratum"], r["team_size"]): float(r["published"]) for r in csv.DictReader(stream)}
    if points(directory / "figure3a-comparison.csv") != points(Path("data/published-figure3a.csv")):
        raise ValueError("Figure 3a comparison disagrees with the publisher data.")
    with (directory / "report.pdf").open("rb") as document:
        if document.read(5) != b"%PDF-":
            raise ValueError("Missing PDF report.")
    return f"In the sample, {hits:,} of {group_n:,} solo papers met or exceeded the disruption cutoff ({100*hits/group_n:.2f}%)."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Reproduction results directory or saved cohort run.")
    parser.add_argument("--cohort-data", type=Path, help="Recheck a saved cohort run against these article records.")
    args = parser.parse_args()
    if args.cohort_data:
        from cohort_evidence import verify
        print(verify(args.output/"results", args.cohort_data, (args.output/"answer.md").read_text()))
    else:
        print(reproduction_evidence(args.output))
