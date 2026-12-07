"""Re-estimate Fig. 2a/d for articles and test disruption within three citation strata."""
import argparse
import csv
import math
from pathlib import Path
import numpy as np

FIELDS = ["source", "panel", "stratum", "team_size", "n", "estimate_name", "estimate", "ci_low", "ci_high"]
Z = 1.959963984540054


def midpercent(ranked, x):
    left, right = ranked.searchsorted(x, side="left"), ranked.searchsorted(x, side="right")
    return (left.astype(float) + right) * (50.0 / len(ranked))


def tail(ranked, fraction=.05):
    size = len(ranked)
    cut = ranked[size - math.ceil(size * fraction)]
    left, right = ranked.searchsorted(cut), ranked.searchsorted(cut, side="right")
    weight = (size * fraction - (size - right)) / (right - left)
    return cut, weight


def ratio(values, definition):
    cut, weight = definition
    membership = (values > cut).astype(float) + weight * (values == cut)
    mean = membership.mean()
    error = Z * membership.std(ddof=1) / math.sqrt(len(values)) if len(values)>1 else 0.
    return np.array([mean, max(0., mean-error), min(1., mean+error)]) / .05


def mean_interval(x):
    mean = x.mean()
    error = Z * x.std(ddof=1) / math.sqrt(len(x)) if len(x)>1 else 0.
    return np.array([mean, mean-error, mean+error])


def calculate(team, cites, d, source):
    # Input has already passed missingness and range checks. Use all eligible team sizes
    # to define rank and tail reference distributions, then display groups 1 through 10.
    ranked = np.sort(d)
    ordered_c = np.sort(cites)
    d_tail, c_tail = tail(ranked), tail(ordered_c)
    low_c, high_c = np.quantile(ordered_c, [.5,.95], method="inverted_cdf")
    limits = dict(n=len(team), d_tail_cut=float(d_tail[0]), d_boundary_weight=float(d_tail[1]),
                  c_tail_cut=float(c_tail[0]), c_boundary_weight=float(c_tail[1]),
                  median_citation_cut=int(low_c), upper_citation_cut=int(high_c),
                  shown_n=int((team<=10).sum()))
    rows = []
    for size in range(1,11):
        mask = team == size
        group, citation = d[mask], cites[mask]
        n = len(group)
        if n == 0:
            continue

        def add(panel, name, triple, stratum="all", count=n):
            rows.append(dict(zip(FIELDS, [source,panel,stratum,size,count,name,*triple])))

        mean_ci = mean_interval(group)
        add("2a", "mean_D", mean_ci)
        add("2a", "percentile_of_mean_D", midpercent(ranked, mean_ci))
        add("sensitivity", "mean_of_paper_percentiles", mean_interval(midpercent(ranked, group)))
        add("sensitivity", "mean_citations", mean_interval(citation))
        ordered = np.sort(citation)
        # Approximate sign-test order-statistic interval for the population median.
        lower = max(0, int(math.floor((n - Z * math.sqrt(n)) / 2)) - 1)
        upper = min(n-1, int(math.ceil((n + Z * math.sqrt(n)) / 2)))
        add("2a", "median_citations", [np.median(ordered),ordered[lower],ordered[upper]])
        add("2d", "top_D_ratio", ratio(group,d_tail))
        add("2d", "top_citation_ratio", ratio(citation,c_tail))
        for key, sub in [("lower", citation<=low_c), ("middle",(citation>low_c)&(citation<high_c)),
                         ("upper",citation>=high_c)]:
            if sub.any():
                add("3a-check","percentile_of_mean_D",midpercent(ranked,mean_interval(group[sub])),key,int(sub.sum()))
    return rows,limits


def main():
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--name", choices=["full","sample"], required=True)
    parser.add_argument("--out", type=Path, default=Path("outputs"))
    args=parser.parse_args()
    with np.load(args.input, allow_pickle=False) as data:
        rows,limits = calculate(data["team"],data["citations"],data["D"],args.name)
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / f"{args.name}-summary.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    (args.out / f"{args.name}-reference.json").write_text(json.dumps(limits,indent=2)+"\n")
    print(args.name,limits)


if __name__ == "__main__":
    main()
