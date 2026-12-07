# Scientific inputs

| Input | Record grain and scope | Use |
| --- | --- | --- |
| [Wu, Wang & Evans, Harvard Dataverse v4.0](https://doi.org/10.7910/DVN/JPWNNK), file 10296408 | One released article row with year, identifier, team size, citations, disruption and title. CC0 1.0. | Full article recomputation and frozen 1-in-128 sample. |
| [Nature article and Methods](https://doi.org/10.1038/s41586-019-0941-9) | Published figures and definitions. [Print PDF used for digitization](https://gwern.net/doc/statistics/bias/2019-wu.pdf), SHA-256 8476df250699d11a961c4fe3ea8e876fed48e175f470d567e8403d573da0a89e. | Figure 2a-f, Figure 4a-c plotted centerlines, caption comparisons and interpretation. The copyrighted PDF is not redistributed. |
| [Authors’ main-figure notebook](https://nbviewer.org/urls/dl.dropboxusercontent.com/s/2k9sqq9nhnxstjy/SmallTeam_CodeForMainFigures.ipynb) | Jupyter renders the original notebook linked from the authors’ project page. It covers article panels 1b, 2a, 2d, 3a, 4a and 4d. | Confirms the plotted citation mean, inclusive 95th-percentile cutoffs and fixed citation bands for articles. [Methods and comparison](../docs/author-article-methods.md) |
| [Authors’ project page and companion data ZIP](https://lingfeiwu.github.io/smallTeams/) | The direct ZIP download timed out during this investigation. | The software and patent panel calculations are documented here using the journal workbooks, paper and printed figures. The underlying patent and software records could not be inspected. |

The publisher supplied a separate source workbook for each figure. The unmodified files used here are in `data/publisher/`. [Fig. 2 XLSX](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41586-019-0941-9/MediaObjects/41586_2019_941_MOESM4_ESM.xlsx) · [Fig. 3 XLSX](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41586-019-0941-9/MediaObjects/41586_2019_941_MOESM5_ESM.xlsx) · [Fig. 4 XLSX](https://media.springernature.com/full/springer-static/esm/art%3A10.1038%2Fs41586-019-0941-9/MediaObjects/41586_2019_941_MOESM6_ESM.xlsx)

Run `python scripts/source_tables.py` to regenerate `publisher-values.csv` and `published-figure3a.csv` from those spreadsheets. Values retain their original scale. Figure 4c's workbook includes software teams of 2 through 11; the report compares 2 and 10 to match the other endpoints. The separate [Figure 2f audit](../docs/figure2f-scale-audit.md) compares the workbook with the printed vector drawing.

## Which numerical files are inputs?

- **articles-sample.npz** contains only four numeric columns copied from eligible article rows. Rows are selected across the entire original archive using a fixed transformation of the input row number. Large teams take part in the reference population.
- **notebook-comparison.csv** contains 240 article estimates from the full released records. It implements the authors’ article estimators for Figures 2a, 2d and 3a, including a full disruption reference and one reproducible 10,000-score sample. Its fields distinguish seed-specific ranks, population ranks, arithmetic means and inclusive ratios. [Recomputation and assumptions](../docs/author-article-methods.md)
- **population-summary.csv** and **population-reference.json** contain the full-data sensitivity estimates and reference cutoffs, including medians, fractional top-tail membership and alternative ways of handling citation ties. The offline path consumes these cached estimates and recomputes the independent portable sample. Run the full path to regenerate the cache from article records.
- **published-curves.csv** contains approximate centerline readings from the published PDF. Subpixel coordinates, line width, antialiasing, small axis-label offsets and areas where lines meet introduce digitization error. Two decimals identify the extraction numerically. They are not the original authors' precision. The current report uses the publisher's worksheets for numerical benchmarks and the printed vector path for the Figure 2f software comparison.
- In Figure 2 columns labeled disruption and impact refer to percentiles and citations (panels a-c), or extreme-group relative ratios (panels d-f). Figure 2f defines extreme software disruption as D = 1. Figure 4a-c use mean reference age in years and median reference popularity. In Figure 4c the printed software curves begin at a two-person team.

To reproduce the printed-curve extraction, download the above print PDF, verify its checksum, then run:

```sh
.venv/bin/python scripts/read_printed_figure.py path/to/2019-wu.pdf
```

The original article-level ZIP uses MD5 1bbd7dbe12487d0fa40901e1b0ad51e0 as recorded by Harvard Dataverse. Preparation checks the checksum before opening it. The newer work-level article file supersedes the need to approximate an article-level effect from an unrelated network. The separate MAG file in the same archive was not used.
