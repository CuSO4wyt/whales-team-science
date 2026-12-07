"""Reconcile the six Fig. 3a article curves with Nature's source-data workbook."""
import argparse
import csv
from pathlib import Path
from statistics import mean

from analyze import IMPACT_BANDS


def read_table(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def keyed(rows):
    points = {}
    for row in rows:
        key = (row["stratum"], int(row["team_size"]))
        if key in points:
            raise ValueError(f"Duplicate Fig. 3a observation: {key}")
        points[key] = row
    expected = {(band, size) for band in IMPACT_BANDS for size in range(1, 11)}
    if points.keys() != expected:
        raise ValueError(f"Unexpected Fig. 3a grid: missing {expected - points.keys()}, extra {points.keys() - expected}")
    return points


def reconcile(estimates, published):
    primary = keyed(row for row in estimates if row["panel"] == "3a")
    fractional = keyed(row for row in estimates if row["panel"] == "3a-fractional")
    workbook = keyed(published)
    for band in IMPACT_BANDS:
        for team_size in range(1, 11):
            key = band, team_size
            fitted = float(primary[key]["estimate"])
            weighted = float(fractional[key]["estimate"])
            original = float(workbook[key]["published"])
            yield dict(source=primary[key]["source"], stratum=band, team_size=team_size,
                       n=int(primary[key]["n"]), published=original,
                       midrank=fitted, midrank_minus_published=fitted-original,
                       fractional=weighted, fractional_minus_published=weighted-original)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, default=Path("data/population-summary.csv"))
    parser.add_argument("--published", type=Path, default=Path("data/published-figure3a.csv"))
    parser.add_argument("--out", type=Path, default=Path("outputs/figure3a-comparison.csv"))
    args = parser.parse_args()
    rows = list(reconcile(read_table(args.summary), read_table(args.published)))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("Citation band | Mean absolute difference from published (percentile points)")
    print("              | Midrank | Fractional ties")
    for band in IMPACT_BANDS:
        group = [row for row in rows if row["stratum"] == band]
        errors = [mean(abs(row[key]) for row in group) for key in
                  ("midrank_minus_published", "fractional_minus_published")]
        print(f"{band:>13} | {errors[0]:7.2f} | {errors[1]:.2f}")


if __name__ == "__main__":
    main()
