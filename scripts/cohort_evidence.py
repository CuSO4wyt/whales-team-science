"""Compute and verify an agent-selected publication-era comparison from article records."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np


def calculate(data, breaks, teams, percentile, reference):
    with np.load(data, allow_pickle=False) as source:
        year, team, score = (source[key] for key in ("year", "team", "D"))
    if not 50 < percentile < 100 or reference not in ("period", "pooled"):
        raise ValueError("Choose an upper-tail percentile and a period or pooled reference.")
    if breaks != sorted(set(breaks)) or len(breaks) < 3 or breaks[0] > year.min() or breaks[-1] <= year.max():
        raise ValueError("Use increasing year boundaries covering the data, ending after the final year.")
    if len(teams) != 2 or any(lo < 1 or hi < lo for lo, hi in teams) or teams[0][1] >= teams[1][0]:
        raise ValueError("Choose two ordered, non-overlapping inclusive team-size ranges.")
    pooled = float(np.percentile(score, percentile)) if reference == "pooled" else None
    rows = []
    for start, stop in zip(breaks, breaks[1:]):
        period = (year >= start) & (year < stop)
        if not period.any():
            raise ValueError(f"No papers in {start}-{stop - 1}.")
        cutoff = pooled if pooled is not None else float(np.percentile(score[period], percentile))
        for lo, hi in teams:
            group = score[period & (team >= lo) & (team <= hi)]
            if not group.size:
                raise ValueError(f"No papers for team size {lo}-{hi} in {start}-{stop - 1}.")
            hits = int((group >= cutoff).sum())
            rows.append(dict(first_year=start, last_year=stop-1, min_team=lo, max_team=hi,
                             papers=int(group.size), at_or_above=hits, cutoff=cutoff,
                             percent=round(100*hits/group.size, 4)))
    return rows


def table_lines(rows):
    lines = ["| Years | Authors | Papers | At or above cutoff | Share |", "|---|---:|---:|---:|---:|"]
    for r in rows:
        authors = str(r["min_team"]) if r["min_team"] == r["max_team"] else f"{r['min_team']}-{r['max_team']}"
        lines.append(f"| {r['first_year']}-{r['last_year']} | {authors} | {r['papers']:,} | {r['at_or_above']:,} | {r['percent']:.2f}% |")
    return lines


def verify(directory, data, answer):
    plan = json.loads((directory/"method.json").read_text())
    rows = calculate(data, **plan)
    with (directory/"cohorts.csv").open(newline="") as stream:
        reported = list(csv.DictReader(stream))
    if reported != [{k: str(v) for k, v in r.items()} for r in rows]:
        raise ValueError("Cohort evidence disagrees with the article records.")
    quoted = [line.strip() for line in answer.splitlines() if line.lstrip().startswith("|")]
    if quoted != table_lines(rows):
        raise ValueError("The final answer must include the verified rows printed by the cohort tool.")
    return f"Verified article counts, tail counts, cutoffs and shares in {len(rows)} cohort rows."


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--breaks", nargs="+", required=True, type=int, help="Half-open year boundaries.")
    p.add_argument("--teams", nargs=4, required=True, type=int, metavar=("LOW1","HIGH1","LOW2","HIGH2"))
    p.add_argument("--percentile", type=float, required=True)
    p.add_argument("--reference", choices=["period","pooled"], required=True)
    a = p.parse_args()
    plan = dict(breaks=a.breaks, teams=[a.teams[:2], a.teams[2:]], percentile=a.percentile, reference=a.reference)
    rows = calculate(a.data, **plan)
    a.out.mkdir(parents=True, exist_ok=True)
    with (a.out/"cohorts.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (a.out/"method.json").write_text(json.dumps(plan, indent=2)+"\n")
    print("\n".join(table_lines(rows)))


if __name__ == "__main__":
    main()
