"""Recompute the authors' article estimators from the prepared Dataverse population."""
import argparse
import csv
import random
from pathlib import Path

import numpy as np


def rank_percentile(sorted_scores, value):
    """SciPy percentileofscore(kind='rank') for a finite, nonempty array."""
    left = int(sorted_scores.searchsorted(value, side="left"))
    right = int(sorted_scores.searchsorted(value, side="right"))
    return (left + right + (left < right)) * 50.0 / len(sorted_scores)


def compute(team, citations, disruption, seed):
    if len(team) < 10000:
        raise ValueError("The notebook uses a 10,000-article reference sample.")
    # Draw from input row order before sorting. The same reference serves 2a and 3a.
    indices = random.Random(seed).sample(range(len(team)), 10000)
    sampled = np.sort(disruption[indices])
    population = np.sort(disruption)
    d_cut = np.percentile(population, 95, method="linear")
    citation_cut = np.percentile(citations, 95, method="linear")
    bands = ["0-10", "10-50", "50-75", "75-90", "90-95", "95-100"]
    rows = []
    for size in range(1, 11):
        group = team == size
        d, c = disruption[group], citations[group]

        def add(panel, stratum, n, metric, value):
            rows.append((panel, stratum, size, n, metric, value))

        def add_disruption(panel, stratum, scores):
            mean = np.mean(scores)
            add(panel, stratum, len(scores), "mean_D", mean)
            add(panel, stratum, len(scores), "D_percentile_full", rank_percentile(population, mean))
            add(panel, stratum, len(scores), "D_percentile_seeded", rank_percentile(sampled, mean))

        add("2a", "all", len(c), "mean_citations", np.mean(c))
        add_disruption("2a", "all", d)
        add("2d", "all", len(d), "top_D_ratio_inclusive", np.mean(d >= d_cut) / .05)
        add("2d", "all", len(c), "top_citation_ratio_inclusive", np.mean(c >= citation_cut) / .05)
        # Positive citations were verified in prepare.py. Cutoffs here reproduce the
        # explicit branches in the authors' Figure 3a cell, including ties at 1.
        membership = np.searchsorted([2, 10, 24, 53, 84], c, side="right")
        for band_index, band in enumerate(bands):
            add_disruption("3a", band, d[membership == band_index])
    return rows, d_cut, citation_cut


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Population arrays written by scripts/prepare.py --full.")
    parser.add_argument("--output", type=Path, default=Path("data/notebook-comparison.csv"))
    parser.add_argument("--seed", type=int, default=2019, help="Seed for one 10,000-score reference.")
    args = parser.parse_args()
    with np.load(args.input, allow_pickle=False) as source:
        rows, d_cut, citation_cut = compute(source["team"], source["citations"], source["D"], args.seed)
    with args.output.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("panel", "stratum", "team_size", "n", "metric", "estimate"))
        writer.writerows(rows)
    print(f"{len(rows)} estimates; inclusive 95th-percentile cutoffs D={d_cut:.12g}, citations={citation_cut:g}; "
          f"10,000-score reference seed={args.seed}")


if __name__ == "__main__":
    main()
