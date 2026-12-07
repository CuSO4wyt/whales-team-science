Larger article teams generally drew more citations, while smaller teams produced more disruptive work. The shift toward developmental work with team size was strongest among highly cited articles. `make reproduce` succeeded with the requested interpreter. The run used the 188,732-record sample and supplied full-population tables. A separate rerun on the local full article arrays matched `data/notebook-comparison.csv` exactly. `data/manifest.json` records 24,173,947 eligible articles.

**Figure 2a.** From one to ten authors, recomputed mean citations rose from **22.03 to 30.23**, close to the workbook’s **22.08 to 30.29**. The caption describes medians, which were **7 and 12**. The workbook therefore agrees with the notebook’s arithmetic mean. Over the same endpoints, the full-reference percentile of mean disruption fell from **86.54 to 36.84**. The notebook’s original random reference and bootstrap draws are unspecified. (`docs/author-article-methods.md`; `data/notebook-comparison.csv`, `2a/all/{1,10}`; `data/population-summary.csv`, `2a/all/{1,10}/median_citations`; `data/publisher-values.csv`, `2a/articles/{1,10}`.)

**Figure 2d.** For solo articles, **277,132 of 3,171,060** met the inclusive cutoff **D ≥ 0.027027027027**. The observed share, **8.739%**, divided by the nominal **5%** gives **1.748**, versus **1.720** in the workbook. At ten authors the disruption ratio was **0.278**, versus **0.276** in the workbook. The citation ratio rose from **0.911 to 1.473**. Page 2 of `outputs/report.pdf` calls the baseline the population rate. The calculation uses 5% exactly, and including cutoff ties can push the observed pooled share above 5%. Fractional cutoff weights change both tail estimates, especially the citation ratio. (`data/notebook-comparison.csv`, `2d/all/{1,10}`; `data/publisher-values.csv`, `2d/articles/{1,10}`; `data/population-summary.csv`, `2d/all/{1,10}/top_*_ratio`.)

**Figure 3a.** The table shows mean absolute differences from the journal workbook across team sizes 1–10, in percentile points. Both calculations rank the mean raw disruption within each original citation group. The seeded reference draws 10,000 scores without replacement using seed 2019.

| Original citation group | Full reference | Seeded reference |
|---|---:|---:|
| 0–10%, 1 citation | 1.065 | 1.046 |
| 10–50%, 2–9 | 0.968 | 1.299 |
| 50–75%, 10–23 | 0.686 | 0.985 |
| 75–90%, 24–52 | 0.512 | 0.628 |
| 90–95%, 53–83 | 0.361 | 0.295 |
| 95–100%, 84+ | 0.294 | 0.352 |
| All 60 points | 0.648 | 0.768 |

The highest citation group fell from **94.51 to 17.80** on the full reference and **94.49 to 18.15** on the seeded reference, versus **94.86 to 18.14** in the workbook. The largest full-reference gaps were near zero mean disruption, at `10-50/5` and `0-10/9`. The workbook gives ranks alone, so the cause of those gaps remains unresolved. The midrank and fractional columns in `outputs/figure3a-comparison.csv` are alternative citation-tie estimates. Midrank puts 84 citations in the 90–95% group, and fractional allocation splits boundary ties. The original groups use fixed integer ranges. (`data/notebook-comparison.csv`, `3a/<group>/<team_size>/D_percentile_{full,seeded}`; `data/published-figure3a.csv`, matching groups and sizes.)

**Software Figure 2f.** Independent measurements of the printed coordinates match the workbook’s disruption series divided by **14** across all ten sizes, within **0.000021** ratio units. Citations match directly within **0.000043**. The factor is consistent with a change from a 5% to a 70% reference for the same numerator. Using the caption’s 69% literally misses the solo point by about **0.021**. The comparison establishes the scale conversion. The actual denominator, its rounding, and the underlying repository counts remain unknown from these aggregates. (`data/figure2f-scale-audit.csv`, `team_size=1–10`; `data/publisher/figure2.xlsx`, sheet `f`, rows 2–11; `docs/figure2f-scale-audit.md`.)
