# Disruption within six citation groups

Wu, Wang and Evans plot the percentile of mean article disruption for team sizes 1–10 in six citation groups. The authors’ notebook supplies the group boundaries and rank procedure. The publisher’s Figure 3 workbook gives all sixty comparison points on sheet `a`, with group ranks in columns B–G and team size in H. [Original notebook, Figure 3a](https://nbviewer.org/urls/dl.dropboxusercontent.com/s/2k9sqq9nhnxstjy/SmallTeam_CodeForMainFigures.ipynb#Figure-3a) · [Official data](../data/published-figure3a.csv) · [Article methods](../docs/author-article-methods.md)

## Original citation groups

The notebook uses the positive citation counts shown below. Within each citation group and team size, it takes the arithmetic mean of raw disruption, then ranks that mean against the same 10,000 article disruption scores used for Figure 2a. The reference is sampled without replacement across all team sizes. The notebook supplies no seed. Our primary comparison uses its citation groups and ranks the group means against all 24,173,947 eligible released articles. A second calculation uses one reproducible 10,000-score reference drawn with seed 2019. The full reference makes the comparison independent of random sampling. [Estimator](../scripts/notebook_comparison.py) · [Group counts, means and both ranks](../data/notebook-comparison.csv)

| Citation group | Citations | Recomputed solo → ten, full reference | Workbook solo → ten | Mean absolute difference across ten sizes |
| --- | --- | ---: | ---: | ---: |
| 0–10% | 1 | 80.29 → 74.48 | 79.07 → 74.25 | 1.07 |
| 10–50% | 2–9 | 83.01 → 56.57 | 82.40 → 56.72 | 0.97 |
| 50–75% | 10–23 | 86.12 → 38.43 | 85.93 → 38.84 | 0.69 |
| 75–90% | 24–52 | 88.84 → 28.29 | 89.03 → 28.96 | 0.51 |
| 90–95% | 53–83 | 91.01 → 22.42 | 91.39 → 22.75 | 0.36 |
| 95–100% | 84 and above | 94.51 → 17.80 | 94.86 → 18.14 | 0.29 |

Across all sixty comparisons, the mean absolute difference was 0.648 percentile points with the full reference and 0.768 with the seeded reference. With the full reference, 54 points fell within one percentile point of the workbook. The two largest differences were at five authors and 2–9 citations (+6.90 points), and nine authors and one citation (+6.82 points). Their released group means are +0.0000552 and +0.0000141. Since 6.24% of released disruptions equal zero, a small change in a group mean across zero can shift its rank by more than six points. The workbook gives the original ranks only, so the cause of those two discrepancies remains open. [Estimates](../data/notebook-comparison.csv) · [Published values](../data/published-figure3a.csv)

## Sensitivity to citation ties

The separate `3a` series in `data/population-summary.csv` assigns an entire citation tie using its midpoint rank. This moves articles with 84 citations into the 90–95% band and starts the highest band at 85. The `3a-fractional` series distributes boundary ties proportionally so each pooled band has its nominal size. Across sixty cells, the mean absolute difference from the workbook is 0.681 percentile points for whole ties and 0.685 for fractional ties. Either alternative preserves the steep solo-to-ten decline in the most highly cited group. Intervals in those tables describe uncertainty in the cell means conditional on the chosen cutoffs and reference. The original Figure 3a notebook plots point estimates. [Sensitivity estimates](../data/population-summary.csv) · [Paired sensitivity comparisons](../outputs/figure3a-comparison.csv)

To regenerate the notebook-defined estimates after preparing the full article arrays, run `python scripts/notebook_comparison.py data/raw/full.npz`. The output includes full-reference and seed-specific estimates for all six groups. For the sensitivity analyses, `python scripts/compare_figure3a.py` pairs the full-data summary estimates with the publisher’s points. The optional sample uses `--summary outputs/sample-summary.csv --out outputs/sample-figure3a-comparison.csv` and defines its reference distributions from its own rows.
