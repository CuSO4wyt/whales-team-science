# Team size and the character of scientific work

An agent-led reproduction of Wu, Wang and Evans (Nature, 2019), using the authors' publicly released article records. Across 24,173,947 eligible papers, solo work reached the top disruption tail at 1.75 times the population rate, compared with 0.28 times for teams of ten.

[English report (PDF)](outputs/report.pdf) · [Demo video (1 min 42 s)](demo/walkthrough.mp4) · [Study design](design/architecture.pdf) · [Run evidence](research/runs/managed-codex/) · [Independent research-agent check](research/independent-check.md) · [Figures](outputs/figures/) · [Full estimates](data/population-summary.csv)

## Reproduce locally

Python 3.12 and Make are required. From a fresh checkout:

```sh
make setup && make reproduce
```

If your Python 3.12 executable has another name, use `make setup BOOTSTRAP_PYTHON=/path/to/python3.12`. The default command recomputes all sample estimates from 188,732 frozen article rows and rebuilds the five-page report from the fresh sample estimates and checked-in full-data estimates. This path runs offline after installing the pinned dependencies. Use `OUT=another-directory` to publish elsewhere.

```sh
make full          # download the 1.23 GB public archive, verify its MD5, and rebuild everything
make test          # check the estimator, percentile ties, group scope and sample stability
.venv/bin/python scripts/compare.py
```

The full path needs roughly 3 GB of free disk plus working memory. Pass `ZIP=/path/to/archive.zip` to reuse a download. Publication-era citation totals and disruption scores are provided by the authors. The data provide no post-publication impact update.

## Ask the research agent

[The scientific question](research/question.md) asks the agent to choose supported analyses, execute them, inspect their numbers and explain the limits of the evidence. The completed [managed Codex research run](research/runs/managed-codex/) records its actual tool commands, diagnostics and written findings. A second Codex agent independently reran the sample analysis and counted the individual records underlying one point. See its [record and answer](research/independent-check.md).

The optional standalone CLI entry is `make research`. Sign in to Codex CLI and permit use of your chosen model service for the question and project evidence. The runner records command exit codes and the final answer in a timestamped directory. With a separately authorized Claude Code configuration, `WHALES_AGENT=claude make research` uses a bounded loop with four local tools for inspecting the manifest, recomputing, looking up result rows and reading published comparisons. The hosted session performed the submitted study. The two provider CLI entry points have not been validated end to end with a second authenticated account/session here.

## From source data to a conclusion

| Stage | Implementation | Evidence |
| --- | --- | --- |
| Source selection | Inspect the primary paper and the authors' Harvard Dataverse deposit. The full archive has 24,174,022 article rows. | [Source inventory](data/SOURCES.md), [sample flow and archive identity](data/manifest.json) |
| Preparation | Stream selected columns, filter for eligible papers, and retain all team sizes in the percentile reference. Freeze a reproducible record sample across the archive. | [Preparation script](scripts/prepare.py), [sample](data/articles-sample.npz) |
| Estimation | Compute median citations, percentile of group mean D, mean per-paper percentile, and relative ratios above pooled top-5% cutoffs. Fractional weights handle ties. | [Numerical implementation](scripts/analyze.py), [population reference](data/population-reference.json), [fresh sample estimates](outputs/sample-summary.csv) |
| Published evidence | Digitize both centerlines for all six panels of Fig. 2 and the age/popularity curves of Fig. 4a-c. Original software Fig. 4c starts at two contributors. | [Approximate plotted values](data/published-curves.csv), [calibration script](scripts/read_printed_figure.py) |
| Report | Draw vector figures and create an English PDF directly from the CSVs. | [Renderer](scripts/report.py), [standalone figures](outputs/figures/) |

## What reproduced?

- **Article Fig. 2a.** The group mean D moved from the 86.5th to the 36.8th percentile between one and ten authors. Median citations rose from 7 to 12. The published figure shows roughly 22 to 30. In the deposit, those values are much closer to the means. Without the original plotting code, the cause of the discrepancy remains unresolved.
- **Article Fig. 2d.** The calculated endpoint ratios for top disruption were 1.747 and 0.278, close to the paper's stated 1.72 and 0.28. Highly cited work displayed the opposite overall association. These are observational comparisons.
- **Within citation strata.** A three-band sensitivity analysis examined whether the disruption differences persist at different citation levels. The original Fig. 3a uses six bands. Interval estimates here use analytic approximations, with the percentile reference and tail thresholds held fixed.
- **Other domains and mechanisms.** Printed patent and software curves, together with the published reference-age and reference-popularity curves, were recovered from the PDF. Re-estimating those results from raw domain records remains open. Author fixed effects and citation timing require information outside the article release.

## Software and data

NumPy and pandas read and summarize the records. ReportLab draws the figures and PDF, and PDFium renders review images and reads the published chart colors. [Dependencies](requirements.txt) are pinned to the verified Python 3.12 environment. The compact numerical sample is derived from CC0 data. Publication figures are represented by extracted numerical readings. [Source and license details](data/SOURCES.md).
