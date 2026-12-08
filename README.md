# Team size and the character of scientific work

An agent-led reproduction of Wu, Wang and Evans (Nature, 2019), using the authors' publicly released article records. Across 24,173,947 eligible papers, 8.74% of solo papers and 1.39% of ten-author papers reached the pooled 95th-percentile disruption cutoff. Relative to the authors’ 5% baseline, those shares are 1.75 and 0.28.

[English report (PDF)](outputs/report.pdf) · [Narrated walkthrough · 3 min 09 s](demo/walkthrough.mp4) · [Study design](design/architecture.pdf) · [Run evidence](research/runs/managed-codex/) · [Independent research-agent check](research/independent-check.md) · [Figures](outputs/figures/) · [Notebook-defined article estimates](data/notebook-comparison.csv) · [Original article methods](docs/author-article-methods.md)

## Reproduce locally

Python 3.12 and Make are required. From a fresh checkout:

```sh
make setup && make reproduce
```

If your Python 3.12 executable has another name, use `make setup BOOTSTRAP_PYTHON=/path/to/python3.12`. The default command analyzes 188,732 frozen article rows, bootstraps the sample tail ratios and compares 60 full-data estimates with the journal’s Figure 3a worksheet. It rebuilds the report using these results and the archived population estimates computed with the authors’ notebook methods. This path runs offline after installing the pinned dependencies. Use `OUT=another-directory` to publish elsewhere.

```sh
make full          # download the 1.23 GB public archive, verify its MD5, and rebuild everything
make test          # check the estimator, percentile ties, group scope and sample stability
.venv/bin/python scripts/compare.py
```

The full path needs roughly 3 GB of free disk plus working memory. Pass `ZIP=/path/to/archive.zip` to reuse a download. Publication-era citation totals and disruption scores are provided by the authors. The data provide no post-publication impact update.

## Ask the research agent

[The scientific question](research/question.md) asks the agent to choose supported analyses, execute them, inspect their numbers and explain the limits of the evidence. The completed [managed Codex research run](research/runs/managed-codex/) records its actual tool commands, diagnostics and written findings. A second Codex agent independently reran the sample analysis and counted the individual records underlying one point. See its [record and answer](research/independent-check.md).

The optional standalone CLI entry is `make research`. Sign in to Codex CLI and permit use of your chosen model service for the question and project evidence. The runner records command exit codes and the final answer in a timestamped directory. With a separately authorized Claude Code configuration, `WHALES_AGENT=claude make research` uses a bounded loop with four local tools for inspecting the manifest, recomputing, looking up result rows and reading published comparisons. In a [standalone Codex run](research/runs/standalone-notebook-check/), the agent rebuilt the report, recalculated the 240 article estimates and independently measured the printed software curve. Both result files matched their repository copies byte for byte. The Claude adapter’s data lookups were tested locally. An end-to-end Claude run remains unverified.

### Does the result hold across publication eras?

We gave Codex [one follow-up question](research/cohort-question.md) and let it choose the years, team sizes and disruption threshold. It compared teams of 1–3 authors with teams of 4 or more, using each era’s 90th percentile as the cutoff. Smaller teams reached the cutoff more often in all three eras. In 1954–1973 the shares were 10.19% and 8.65%. In 1994–2014 they were 12.41% and 7.99%. These are descriptive comparisons of the released article records. [Agent’s answer](research/runs/20261208T120854Z/answer.md) · [Counts and cutoffs](research/runs/20261208T120854Z/results/cohorts.csv) · [Commands and verification](research/runs/20261208T120854Z/actions.json)

Run `make research-cohorts` for a fresh agent analysis. It uses the bundled sample by default and the population arrays when available after `make full`. The host recomputes the agent’s selected comparison from the input and checks each row quoted in its answer. To verify the published follow-up without a model call, run `.venv/bin/python scripts/verify_research.py research/runs/20261208T120854Z --cohort-data data/raw/full.npz` after full data preparation. For the original research question, the runner rebuilds the report in the new run directory and checks the sample result and Figure 3a reference values before accepting the answer.

## From source data to a conclusion

![Article-level estimates and comparison of the published software disruption curve with its source workbook](design/architecture.png)

*Figure 1. Team Science reproduces findings from Wu, Wang and Evans (Nature, 2019). Panel A shows how citation and disruption rates vary with team size in the released article records. Panel B compares the published software disruption curve with its source workbook. Panel C follows an open question from the agent’s choice of eras and team sizes to the counts and shares verified against article records.*

| Stage | Implementation | Evidence |
| --- | --- | --- |
| Source selection | Inspect the primary paper and the authors' Harvard Dataverse deposit. The full archive has 24,174,022 article rows. | [Source inventory](data/SOURCES.md), [sample flow and archive identity](data/manifest.json) |
| Preparation | Stream selected columns, filter for eligible papers, and retain all team sizes in the percentile reference. Freeze a reproducible record sample across the archive. | [Preparation script](scripts/prepare.py), [sample](data/articles-sample.npz) |
| Estimation | Follow the authors’ article notebook for mean citations, percentile of group mean disruption, inclusive top-5% ratios and six fixed citation groups. Compare full and seeded reference ranks, with separate median and tie-allocation sensitivities. | [Notebook methods](docs/author-article-methods.md), [recomputation](scripts/notebook_comparison.py), [sensitivity estimates](data/population-summary.csv) |
| Published evidence | Read the official figure workbooks and independently recover both printed vector curves for software Fig. 2f. | [Official tables](data/publisher/), [figure 2f scale check](docs/figure2f-scale-audit.md) |
| Report | Draw vector figures and create an English PDF directly from the CSVs. | [Renderer](scripts/report.py), [standalone figures](outputs/figures/) |

## What reproduced?

- **Article Fig. 2a.** Disruption fell from percentile 86.54 to 36.84 between one and ten authors using the full reference. The authors’ notebook plots mean citations, while the caption describes medians. Recomputed means rose from 22.03 to 30.23, close to the workbook’s 22.08 and 30.29. The medians were 7 and 12. [Notebook methods](docs/author-article-methods.md)
- **Article Fig. 2d.** Including all articles at or above the pooled disruption cutoff gives ratios of 1.748 for solo papers and 0.278 for ten-author papers, against 1.720 and 0.276 in the workbook. Citation ratios rose from 0.911 to 1.473. The portable sample also supplies [1,000 conditional bootstrap replicates per team size for the fractional-tie sensitivity](outputs/sample-tail-bootstrap.csv).
- **Article Fig. 3a.** Using the authors’ six fixed citation groups and all eligible disruption scores as a rank reference, the mean absolute difference across 60 workbook points was 0.648 percentile points. In the highest citation group the solo-to-ten decline was 94.51 to 17.80, compared with the workbook’s 94.86 to 18.14. A seeded 10,000-score draw follows the notebook’s sampling procedure and gives a mean absolute difference of 0.768. [Methods and largest differences](research/figure3a-method.md) · [Estimates](data/notebook-comparison.csv)
- **Software Fig. 2f.** The printed disruption curve equals the source worksheet divided by 14 at every team size to the precision of the PDF. The citation curve agrees directly. The workbook gives no denominator formula. [Ten-point scale audit](docs/figure2f-scale-audit.md)
- **Scope.** Patent and software estimates and reference ages come from published aggregates. Independent work-level re-estimation in those domains, author fixed effects and citation timing remain open.

## Software and data

NumPy and pandas read and summarize the records. ReportLab draws the figures and PDF, and PDFium renders review images and reads the published chart colors. The optional Figure 2f vector audit uses qpdf. [Dependencies](requirements.txt) are pinned to the verified Python 3.12 environment. The compact numerical sample is derived from CC0 data. Publication comparisons use the journal’s spreadsheets and independently extracted vector coordinates. [Source and license details](data/SOURCES.md).
