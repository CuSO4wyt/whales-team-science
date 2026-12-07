"""Conditional article bootstrap of the disruption and citation tail ratios."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np


def intervals(sample, reference, repetitions=1000, seed=2019):
    rng = np.random.default_rng(seed)
    for field, label, cutoff, weight in (
        ("D", "top_D_ratio", reference["d_tail_cut"], reference["d_boundary_weight"]),
        ("citations", "top_citation_ratio", reference["c_tail_cut"], reference["c_boundary_weight"]),
    ):
        for team_size in range(1, 11):
            score = sample[field][sample["team"] == team_size]
            n = len(score)
            counts = np.array([(score < cutoff).sum(), (score == cutoff).sum(), (score > cutoff).sum()])
            # The statistic depends only on these three counts. Multinomial draws
            # have exactly the same law as resampling n individual articles.
            draws = rng.multinomial(n, counts / n, size=repetitions)
            ratios = (draws[:, 2] + weight * draws[:, 1]) / (n * .05)
            lo, hi = np.quantile(ratios, [.025, .975])
            yield (label, team_size, n, (counts[2] + weight*counts[1])/(n*.05), lo, hi, repetitions, seed)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sample", type=Path, default=Path("data/articles-sample.npz"))
    p.add_argument("--out", type=Path, default=Path("outputs"))
    args = p.parse_args()
    ref = json.loads((args.out/"sample-reference.json").read_text())
    with np.load(args.sample) as sample, (args.out/"sample-tail-bootstrap.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("estimate_name","team_size","n","estimate","ci_low","ci_high","repetitions","seed"))
        writer.writerows(intervals(sample, ref))
