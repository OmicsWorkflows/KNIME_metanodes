# Viewer 0.4.2 — feature explorer and selected-feature diagnostics

## Installation
This is a **viewer-only** update from v0.4.1. Replace the installed
`report_template.html` with the supplied template (rename the standalone
versioned file accordingly), or extract the full package over the existing
NormalizationReport folder. No KNIME component or Python changes are required.
Generate a fresh report or rebuild an existing run with
`python rebuild_report.py /path/to/run_directory`. Keep the annotation export,
matrices, report records and JSON view file. Standalone regeneration restores the
default title unless the custom title is reapplied.

## Changes
- Feature selection, selected-feature profiles and selected-feature QC now
  participate in standard section navigation, single-plot view, comments and
  expand/collapse, immediately before external KNIME figures.
- Whole-table search with Contains, Equals, Matches list and Does not contain;
  each annotation column and RowID has its own independent filter with the same
  operations. Active column filters and global search combine with AND; the
  global search tests any field. Lists accept newlines, tabs, commas and
  semicolons. Semicolon-separated protein IDs can be matched individually.
- Compact aligned controls, sticky table headers/filters, resizable columns,
  adjustable table height, row height and 25/50/100/200 rows per page. Input
  row order is default; column sorting and filter settings are saved.
- Select/add/deselect all passing rows across all pages; named selections remain
  available. Existing v0.4.1 single-column filters migrate automatically.
- Separate TSV exports for selected and passing annotations, plus all selected
  features with the quantitative matrix of a chosen comparison panel. TSV
  fields are quoted when needed; text starting with formula-like characters is
  prefixed with an apostrophe to reduce spreadsheet formula-injection risk.
- Selected-feature profiles retain box plots, sample profiles and group coverage;
  feature heatmaps now support original intensity, within-panel per-feature
  z-scores or binary presence. Shared heatmap colour scale across panels,
  design colour strip, missing-value background and PNG/SVG export.
- Dedicated QC section calculates over the **entire selected feature set**:
  sample completeness, group completeness, per-sample intensity distributions,
  Pearson, Jaccard and shared counts. QC metrics use exact RowID linkage and
  finite values; selected but unmapped RowIDs count as missing. Pearson requires
  at least three paired finite values and nonzero variance. Group coverage is
  the fraction of finite feature × sample cells. Pairwise matrices export to TSV.
- Detailed MA/scatter annotation controls are now within the plot section.
  Selected-feature-only mode recalculates density, Pearson, median difference,
  MAD and binned trend on the selected jointly quantified rows; default stays
  all features with an optional selected-feature highlight. Apply explicitly
  after changing scope/hover annotations or the feature selection.
- Filters, column dimensions, sorting, named selections and plot settings
  persist in the existing report-view JSON. Existing whole-matrix records and
  external figures are unchanged.

## Guardrails / limitations
There is no selection-count limit. Profile/heatmap plots are paged (1–50);
selected-feature QC has an adjustable per-panel computational budget
(default 10 s; matrix loading and Plotly rendering are not part of this budget).
A timed-out calculation is not presented as complete. Exact box distributions
have a memory guard at 15 million feature × sample cells per panel; pairwise QC
uses a guard of 250,000 unique sample pairs including diagonals. The existing
16 MB shared-view JSON size limit and browser-specific storage limits still
apply for very large selections. Selected-feature QC does not yet duplicate
PCA, KDE, UpSet or hierarchical clustering. Selected-feature heatmaps preserve
input order, without clustering; their horizontal scrolling links comparison
panels but their Plotly zoom is independent. Data and annotations remain inert,
not executable. RowID identity across quantitative datasets must be preserved
as in the existing KNIME annotation branch.

## Validation
- JavaScript syntax checked with Node.
- Python numerical and export smoke tests passed.
- New dependency-free Node tests cover combined filters, list matching,
  selection/restoration and v0.4.1 migration, TSV escaping, exact RowID
  mapping (C and Fortran arrays), completeness, pairwise coefficients,
  Tukey median, cancellation and selected-only pair calculation.
- Generated a synthetic 70-feature, six-sample, two-panel report with annotations.
- No live browser test completed in this environment: the installed Chromium
  wrapper lacked its executable and the cloud browser blocked local file URLs.
  Visual layout, actual interactive behavior, Firefox 99, direct file access
  and network-share persistence require user verification.
