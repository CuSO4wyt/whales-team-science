# Disruption within six citation bands

Wu, Wang and Evans group articles by citation percentile, then plot disruption against team size within each band. The source workbook gives one disruption percentile per band and team size. Its sheet `a` labels the six series in columns B–G and gives team size (1–10) in H. It contains 60 estimates and no article identifiers, tie assignments or uncertainty intervals. [Paper and source data for Fig. 3](https://doi.org/10.1038/s41586-019-0941-9)

We used all 24,173,947 eligible article records to define the two reference distributions, including teams larger than ten. The primary reconstruction assigns every article with the same citation count to the same band according to the midpoint of that count's empirical rank interval. An exact boundary midpoint goes into the lower band. The resulting six whole-paper bands contained 1, 2–9, 10–23, 24–52, 53–84 and 85 or more citations. Because citations are discrete, their shares can differ from the nominal percentages.

Within each band and team size we averaged raw disruption (D), then looked up that mean's midpoint percentile among all eligible article D values. In the summary CSVs, `3a` denotes these estimates and `n` counts the articles. Intervals transform the two endpoints of a normal 95% interval for mean D using the same pooled distribution, holding its ranks and band cutoffs fixed.

The `3a-fractional` sensitivity calculation splits a citation tie across adjacent bands in proportion to its overlap with each band's rank interval. Each tied article receives identical fractional weights and the pooled bands have their exact nominal shares. We then rank each cell's weighted mean D. Here `n` counts all articles contributing positive weight to the cell, so summing these counts across bands can count a boundary article twice. Intervals use a fixed-weight standard error for the weighted mean. The source workbook leaves the authors' tie rule and percentile transformation unspecified. [Estimator](../scripts/analyze.py) · [Full-data tie boundaries](../data/population-reference.json)

| Citation band | Reconstructed solo → ten | Published solo → ten | Mean absolute difference, all ten sizes |
| --- | ---: | ---: | ---: |
| 0–10% | 80.29 → 74.48 | 79.07 → 74.25 | 1.07 |
| 10–50% | 83.01 → 56.57 | 82.40 → 56.72 | 0.97 |
| 50–75% | 86.12 → 38.43 | 85.93 → 38.84 | 0.69 |
| 75–90% | 88.84 → 28.29 | 89.03 → 28.96 | 0.51 |
| 90–95% | 91.04 → 22.27 | 91.39 → 22.75 | 0.54 |
| 95–100% | 94.53 → 17.81 | 94.86 → 18.14 | 0.31 |

All differences are in percentile points. For 54 of 60 cells the whole-paper estimate fell within one point of the workbook. The largest gaps were at five authors in the 10–50% band (+6.90) and nine authors in the 0–10% band (+6.82). Switching to fractional ties changed any individual estimate by at most 0.65 points. Mean absolute differences across all 60 points were 0.681 for whole-paper bands and 0.685 with fractional ties. The steeper solo-to-ten decline in more highly cited bands survives both conventions. [All 60 comparisons](../outputs/figure3a-comparison.csv)

Run `python scripts/compare_figure3a.py` from the repository root to rebuild the comparison from the full-data summary and the published table. For the portable sample, pass `--summary outputs/sample-summary.csv --out outputs/sample-figure3a-comparison.csv`. The sample derives its reference distributions from its own records.
