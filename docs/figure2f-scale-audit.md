# Why the two published versions of Figure 2f use different scales

In the software panel of Wu, Wang and Evans (2019), dividing the workbook’s green disruption series by **14** reproduces the line in print at all ten team sizes. The workbook’s red citation series reproduces the red line directly. At team sizes 1 and 10 the workbook gives green values of 20.0000 and 3.5815. The printed curve gives 1.4286 and 0.2558. [Figure 2 and caption](https://www.nature.com/articles/s41586-019-0941-9/figures/2) · [Nature source workbook](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41586-019-0941-9/MediaObjects/41586_2019_941_MOESM4_ESM.xlsx)

## How to interpret the factor

The authors explain that 69% of software codebases have the maximum disruption score, so their software extreme is **D = 1**. For top-5% outcomes elsewhere in Figure 2, the paper divides each team size’s observed share by 0.05. The caption describes 26,900 GitHub repositories from 2011–2014 and limits the figure to work with one or more citations. It gives the 69% figure to explain the outcome definition. [Figure 2 caption and software methods](https://doi.org/10.1038/s41586-019-0941-9)

The observed factor is exactly the prediction from changing a 5% reference to a 70% reference for the same numerator, because 0.70 / 0.05 = 14. For example, a within-size share of 1 would give 20 on the former scale and 1.42857 on the latter. Using 0.69 literally would give 1.44928, missing the printed point by 0.02068. The two published artifacts establish the scale conversion. The workbook supplies aggregate values without formulas or denominators, leaving the underlying prevalence, rounding choice and plotting-code history unverified. The authors’ public notebook confirms the 5% denominator for articles in Figure 2d. It covers Figures 1b, 2a, 2d, 3a, 4a and 4d. The software plotting code does not appear in that notebook, and we could not retrieve the linked data ZIP to check repository-level counts. [Authors’ code and data page](https://lingfeiwu.github.io/smallTeams/) · [Original notebook rendered by Jupyter](https://nbviewer.org/urls/dl.dropboxusercontent.com/s/2k9sqq9nhnxstjy/SmallTeam_CodeForMainFigures.ipynb)

## Checking the printed values

The audit reads column D for team size, C for disruption and B for citations from sheet `f`, rows 2–11. Separately, it reads the vector drawing on PDF page 3, selects the green and red outlines within the lower-right panel and uses the plot rectangle to calibrate the axes (team sizes 1–10 and relative ratios 0–3). Each colored line is a filled polygon. To recover the center at a tick, the script bisects the two edges one and two PDF points away and extrapolates the straight segment to the tick. It averages the two adjacent segments at an interior tick and uses the inward segment at an endpoint. The PDF extraction takes its coordinates entirely from the artwork. [Print PDF, page 3](https://gwern.net/doc/statistics/bias/2019-wu.pdf#page=3)

Across all ten sizes, the through-origin fit of workbook green values against independent PDF green coordinates gives a divisor of **13.999908**. Fixing it at 14 leaves a maximum difference of **0.000021** ratio units. Applying no conversion to the red series leaves a maximum difference of **0.000043**. These residuals describe agreement between the published artifacts. Sampling uncertainty would require repository-level observations. The CSV retains extra digits to make the comparisons reproducible. [Ten paired values](../data/figure2f-scale-audit.csv)

Download the linked print PDF as `2019-wu.pdf` and use the publisher’s Source Data Fig. 2 workbook. The following command uses Python’s standard library and the `qpdf` executable (verified with qpdf 12.4.2). It writes the paired values to `data/figure2f-scale-audit.csv` and prints all three maximum differences. The optional `--output PATH` argument selects another destination.

```sh
python3 scripts/audit_figure2f_scale.py 2019-wu.pdf data/publisher/figure2.xlsx
```
