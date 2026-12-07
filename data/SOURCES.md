# Scientific inputs

| Input | Record grain and scope | Use |
| --- | --- | --- |
| [Wu, Wang & Evans, Harvard Dataverse v4.0](https://doi.org/10.7910/DVN/JPWNNK), file 10296408 | One released article row with year, identifier, team size, citations, disruption and title. CC0 1.0. | Full article recomputation and frozen 1-in-128 sample. |
| [Nature article and Methods](https://doi.org/10.1038/s41586-019-0941-9) | Published figures and definitions. [Print PDF used for digitization](https://gwern.net/doc/statistics/bias/2019-wu.pdf), SHA-256 8476df250699d11a961c4fe3ea8e876fed48e175f470d567e8403d573da0a89e. | Figure 2a-f, Figure 4a-c plotted centerlines, caption comparisons and interpretation. The copyrighted PDF is not redistributed. |
| [Authors' main-figure notebook and ZIP](https://lingfeiwu.github.io/smallTeams/) | Two Dropbox links on the authors' project page. | Both hosts timed out. The exact plotting code, unpublished arrangements, and underlying patent/software records were unavailable in this run. |

## Which numerical files are inputs?

- **articles-sample.npz** contains only four numeric columns copied from eligible article rows. Rows are selected across the entire original archive using a fixed transformation of the input row number. Large teams take part in the reference population.
- **population-summary.csv** and **population-reference.json** contain exact output of the full article computation. The offline path consumes these cached estimates and recomputes the independent portable sample. Run the full path to regenerate the cache from article records.
- **published-curves.csv** contains approximate centerline readings from the published PDF. Subpixel coordinates, line width, antialiasing, small axis-label offsets and areas where lines meet introduce digitization error. Two decimals identify the extraction numerically. They are not the original authors' precision. Figure 2d's caption values (1.72 and 0.28) are preferable to digitized approximations for comparing the stated endpoint ratios.
- In Figure 2 columns labeled disruption and impact refer to percentiles and citations (panels a-c), or extreme-group relative ratios (panels d-f). Figure 2f defines extreme software disruption as D = 1. Figure 4a-c use mean reference age in years and median reference popularity. The printed software curves begin at a two-person team.

To reproduce the printed-curve extraction, download the above print PDF, verify its checksum, then run:

```sh
.venv/bin/python scripts/read_printed_figure.py path/to/2019-wu.pdf
```

The original article-level ZIP uses MD5 1bbd7dbe12487d0fa40901e1b0ad51e0 as recorded by Harvard Dataverse. Preparation checks the checksum before opening it. The newer work-level article file supersedes the need to approximate an article-level effect from an unrelated network. The separate MAG file in the same archive was not used.
