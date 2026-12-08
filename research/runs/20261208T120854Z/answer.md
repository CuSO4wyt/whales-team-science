**Yes—in this dataset, papers by smaller teams were more likely to have high D scores in every publication era.** The difference also widened in later eras.

I chose roughly 20-year periods covering all observed years, and defined smaller teams as **1–3 authors** versus **4 or more** (the observed maximum was 3,220). Three authors is the dataset’s median team size. “Highly disruptive” means **at or above the 90th percentile of D among all papers within the same era**, including ties. This compares papers against their contemporaries rather than imposing one historical cutoff.

The requested tool produced these rows verbatim:

| Years | Authors | Papers | At or above cutoff | Share |
|---|---:|---:|---:|---:|
| 1954-1973 | 1-3 | 1,868,137 | 190,328 | 10.19% |
| 1954-1973 | 4-3220 | 260,988 | 22,585 | 8.65% |
| 1974-1993 | 1-3 | 4,716,735 | 509,236 | 10.80% |
| 1974-1993 | 4-3220 | 2,097,987 | 172,339 | 8.21% |
| 1994-2014 | 1-3 | 6,930,104 | 860,124 | 12.41% |
| 1994-2014 | 4-3220 | 8,299,996 | 663,487 | 7.99% |

The small-team advantage increased from **1.54 to 2.59 to 4.42 percentage points**—approximately **1.18, 1.32, and 1.55 times** the larger-team probability.

These are descriptive associations, not proof that reducing team size causes disruption. Differences in fields, publication years within each era, and citation observation time could contribute. Era-specific thresholds measure relative standing, not changes in absolute disruption. The broad 4+ category also hides differences among larger teams. Finally, D is a measure of disruption, not overall research quality; these results do not establish robustness to other team boundaries or percentiles.

Saved evidence: [cohorts.csv](results/cohorts.csv) and [method.json](results/method.json).
