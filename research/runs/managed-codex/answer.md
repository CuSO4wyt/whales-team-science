# Research findings

The full-data rerun found that solo articles reached the top 5% of disruption at 1.747 times the baseline rate. Ten-author articles reached it at 0.278 times the baseline. The original Figure 2d caption gives 1.72 and 0.28. For top citations the ratios went in the other direction, from 0.902 to 1.457. All eligible team sizes, including those above ten, enter the pooled reference. [Full estimates, panel 2d, rows for sizes 1 and 10](../../../data/population-summary.csv)

The release contains 3,171,060 solo and 280,999 ten-author papers. The median citation count rises from 7 to 12. The paper calls its Figure 2a citation statistic a median, but the printed curve is much closer to the group means. Across ten team sizes, the mean absolute difference from the plotted line was 14.71 citations for medians and 0.05 for means. The raster reading introduces small errors. These data do not establish the exact code that generated the original curve. [Full Fig. 2a and sensitivity rows](../../../data/population-summary.csv) · [Printed centerline readings](../../../data/published-curves.csv)

Publication year, team size, citations and the deposited D score allow article-level estimates. The patent/software results and reference age/popularity results were read from the published figures. Author-specific effects and citation timing cannot be independently examined with this archive.

## Execution record

This was an actual research pass by the Codex agent inside the authorized task. After reading the question and manifest, I specified a fresh output directory and ran the full analysis from the extracted, checksum-verified article records. I separately rebuilt the sample tables and PDF in that directory. An initial query for full-data rows arrived before the analysis completed. After completion I reran it and compared the produced table with the shipped population cache. The two tables matched exactly. The sample table also matched. The accompanying JSON lines record these tool calls, diagnostics and exit codes. Machine-local paths have been shortened.
