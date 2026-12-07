# What the authors’ notebook computes for articles

The notebook linked from the authors’ project page opens in Jupyter’s public viewer. It loads 24,174,022 article records into five columns: team size, citations (“impact”), disruption, reference age and reference popularity. Displayed groups use team sizes 1–10. The initial reference arrays retain all team sizes in those records. The sections are Figures 1b, 2a, 2d, 3a, 4a and 4d. The notebook gives articles direct methods evidence. Software Figure 2f requires the separate comparison of published artifacts. [Authors’ project page](https://lingfeiwu.github.io/smallTeams/) · [Notebook](https://nbviewer.org/urls/dl.dropboxusercontent.com/s/2k9sqq9nhnxstjy/SmallTeam_CodeForMainFigures.ipynb) · [Software scale audit](figure2f-scale-audit.md)

## Figure 2a — means, ranking and uncertainty

- **Red citations.** The article code takes the arithmetic mean of citations within each team size and plots it. The paper’s Figure 2 caption calls the red statistic the median. An analysis can compare the median against the caption and the mean against the notebook and workbook, labeling both estimators explicitly. [Figure 2a code](https://nbviewer.org/urls/dl.dropboxusercontent.com/s/2k9sqq9nhnxstjy/SmallTeam_CodeForMainFigures.ipynb#Figure-2a) · [Published caption](https://www.nature.com/articles/s41586-019-0941-9/figures/2)
- **Green disruption.** The code first averages the raw disruption scores within each team size. It ranks each mean against a single random sample of 10,000 scores drawn without replacement from the full article disruption column, using the default rank convention of SciPy’s `percentileofscore`. Averaging the individual percentile ranks would calculate a different quantity. The notebook shows no random seed. Its output of 69.995 is the sample percentile rank of a zero **article** disruption score. [Figure 2a code](https://nbviewer.org/urls/dl.dropboxusercontent.com/s/2k9sqq9nhnxstjy/SmallTeam_CodeForMainFigures.ipynb#Figure-2a)
- **Bands.** For each team size and each of the two metrics independently, the notebook draws 50 bootstrap samples with replacement, using one tenth of the group’s row count rounded down per sample. It averages each resample, then takes the 2.5th and 97.5th percentiles of the 50 means. For disruption it converts both endpoints to percentile ranks using the same 10,000-score reference. A deterministic full-population rank removes variation from the choice of reference sample. A seeded bootstrap can reproduce the procedure while the original draws remain unknown. Analytic intervals or full-size bootstrap samples target a different procedure. [Bootstrap code and calls](https://nbviewer.org/urls/dl.dropboxusercontent.com/s/2k9sqq9nhnxstjy/SmallTeam_CodeForMainFigures.ipynb#Figure-2a)

## Figure 2d — inclusive thresholds and nominal denominator

The notebook takes the 95th percentile separately for citations and disruption across all input records. Within each displayed team size, it counts articles at or above the relevant cutoff, divides by that size group’s count, then divides the fraction by 0.05. Ties at the cutoff are included, so the observed population fraction can exceed 5%. The plot contains two lines and a horizontal reference at one. This section computes no bootstrap bands. [Figure 2d code](https://nbviewer.org/urls/dl.dropboxusercontent.com/s/2k9sqq9nhnxstjy/SmallTeam_CodeForMainFigures.ipynb#Figure-2d)

## Figure 3a — six citation groups

The notebook evaluates the 10th, 50th, 75th, 90th and 95th percentiles of citations across all input records and displays cut points of 1, 10, 24, 53 and 84. The following cell explicitly assigns positive integer citation counts in the six ranges below. Within each citation group and team size 1–10, it averages raw disruption and ranks that mean against the same 10,000-score reference it used for Figure 2a. The figure code plots six series and computes no bands. A full-population percentile rank or an independent sample can differ even when these group bounds and estimator are identical. [Figure 3a code](https://nbviewer.org/urls/dl.dropboxusercontent.com/s/2k9sqq9nhnxstjy/SmallTeam_CodeForMainFigures.ipynb#Figure-3a)

| Figure legend, percentile range | Citation count in the authors’ code |
| --- | --- |
| 0–10 | 1 |
| 10–50 | 2–9 |
| 50–75 | 10–23 |
| 75–90 | 24–52 |
| 90–95 | 53–83 |
| 95–100 | 84 and above |

## Repeating the point estimates on the released article records

The released file yields 24,173,947 eligible articles under the repository’s stated filters. The notebook reports 24,174,022 input articles. The new calculation uses the released records and the notebook’s estimators; the 10,000-score comparison uses Python’s `random.Random(2019)` to draw row positions without replacement, in original input order. An additional calculation uses every eligible score for the rank. Both implement SciPy’s default rank treatment of ties. Descriptive counts, raw group means and both rank estimates are available for each group. [Dataverse release](https://doi.org/10.7910/DVN/JPWNNK) · [Calculation](../scripts/notebook_comparison.py) · [All 240 estimates](../data/notebook-comparison.csv)

| Article series | Released records at sizes 1 → 10 | Workbook at sizes 1 → 10 | Mean absolute difference across the full series |
| --- | --- | --- | ---: |
| 2a mean citations | 22.03 → 30.23 | 22.08 → 30.29 | 0.038 citations |
| 2a full-reference percentile of mean disruption | 86.54 → 36.84 | 86.25 → 36.82 | 0.333 percentile points |
| 2a seeded-reference percentile of mean disruption | 86.25 → 36.17 | 86.25 → 36.82 | 0.524 percentile points |
| 2d inclusive disruption ratio | 1.748 → 0.278 | 1.720 → 0.276 | 0.0084 ratio units |
| 2d inclusive citation ratio | 0.911 → 1.473 | 0.930 → 1.502 | 0.0229 ratio units |

The inclusive thresholds on the released records are D ≥ 0.027027027027 and citations ≥ 84. The Figure 2 table compares ten team sizes for each row. Figure 3a contains sixty estimates across the six citation groups. Their mean absolute difference from the workbook is 0.648 percentile points using the full reference and 0.768 using the seeded reference. The highest citation group declines from 94.51 to 17.80 on the full reference, compared with 94.86 to 18.14 in the workbook. [Figure 2 workbook](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41586-019-0941-9/MediaObjects/41586_2019_941_MOESM4_ESM.xlsx) · [Figure 3 workbook](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41586-019-0941-9/MediaObjects/41586_2019_941_MOESM5_ESM.xlsx)

The largest Figure 3a differences occur near zero disruption. Five-person teams with 2–9 citations have a released mean of +0.0000552 and rank at 74.09, compared with 67.19 in the workbook. Nine-person teams with one citation have a released mean of +0.0000141 and rank at 73.72, compared with 66.90. Exactly zero accounts for 6.24% of released scores, so a mean crossing zero can move more than six percentile points. The workbook supplies ranks only; the original group means and the cause of these particular differences remain unknown. [Figure 3 workbook](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41586-019-0941-9/MediaObjects/41586_2019_941_MOESM5_ESM.xlsx)

From the repository root, run the following after the full data preparation step. The default output is `data/notebook-comparison.csv`. Supply `--seed` and `--output` to explore a different reference draw. Its `n` column counts articles in each group; `estimate` contains point estimates. The authors’ bootstrap procedure is described above.

```sh
python scripts/notebook_comparison.py data/raw/full.npz
```
