# Independent research-agent check

**Question.** How does team size relate to citation impact and to disruptive versus developmental work?

**Answer.** In the released article data, smaller teams were more likely to produce papers near the top of the disruption distribution. Larger teams were more likely to produce highly cited papers. From one to ten authors, median citations rose from 7 to 12 in both the portable sample and the full summary. The sample's relative rate of top-5% disruption fell from 1.74 to 0.29, while its relative rate of top-5% citations rose from 0.91 to 1.49. The corresponding full-data disruption ratios were 1.75 and 0.28. Team size is associated with these outcomes. This analysis does not measure what changing the team size of the same research project would do. [Sample rows 6–8, 96–98](../outputs/sample-summary.csv) · [Full rows 6–8, 96–98](../data/population-summary.csv)

**Reading one point.** Of the 24,858 single-author articles in the sample, 2,157 had a disruption score above the sample-wide 95th-percentile boundary of 0.0267681. No single-author article tied at that boundary. Across all team sizes boundary ties receive a weight of 0.6, giving the tail exactly 5% of the total sample weight. The single-author share was 8.68%, or 1.735 times the 5% baseline. I obtained the numerator directly from the shipped article scores and reproduced the estimate in the output table. [Sample row 7](../outputs/sample-summary.csv) · [Rank definition](../scripts/analyze.py) · [Sample boundary](../outputs/sample-reference.json)

**Agreement with the printed figure.** The one- and ten-author mean disruption scores ranked at the 86.35th and 40.17th percentiles in the sample, compared with 86.54 and 36.84 in the full summary. Approximate readings from the printed figure were 86.11 and 37.33. Its corresponding citation curve reads approximately 22.19 and 30.21, substantially above the computed medians. The full means of 22.03 and 30.23 track that curve more closely. The agreement suggests a different citation summary may underlie the printed curve. Identifying the authors’ exact plotting transformation would require their plotting inputs or code. [Sample rows 3 and 93](../outputs/sample-summary.csv) · [Full rows 3, 5, 93 and 95](../data/population-summary.csv) · [Digitized rows 2–3 and 20–21](../data/published-curves.csv)

## Observed execution

| Action | Input | Result |
| --- | --- | --- |
| Read input provenance and inspect array dimensions and ranges | `data/manifest.json`, `data/SOURCES.md`, `data/articles-sample.npz` | Four numeric arrays, each containing 188,732 observations spanning 1954–2014. Manifest identifies the sample as drawn from 24,173,947 eligible released article rows. |
| Run the offline reproduction in a fresh output directory | `make reproduce PYTHON=<runtime-python> OUT=/private/tmp/whales-reviewer-research` | Exit 0. Rebuilt the sample estimates, four figure pairs and a five-page PDF. |
| Check the published artifacts and inspect the printed comparison | Fresh `sample-summary.csv`, `outputs/sample-summary.csv`, `data/population-summary.csv`, `data/published-curves.csv` | Fresh sample CSV matched the shipped sample CSV byte for byte. Reviewed article panels 2a and 2d, including endpoint disagreement for citations. |
| Recompute the single-author tail point directly with NumPy, without importing the analysis functions | `team` and `D` arrays in `data/articles-sample.npz` | Exit 0. Recovered the count and ratio reported above. Opened the rebuilt PDF and confirmed five pages. |

The sampled articles are a subset of the full release, so the two estimates share observations. In this check I recomputed the portable sample, read the cached full-release estimates and compared them with digitized published values. Patent and software results and the reference-age/popularity panels rely on the published curves. The supplied inputs do not support a separate record-level replication of those panels.
