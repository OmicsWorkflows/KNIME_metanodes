# Viewer 0.4.3 — unified whole-dataset and selected-feature plots

## Installation
This is a viewer-only upgrade from 0.4.2. Replace the installed
`report_template.html` (rename the versioned standalone template), or unpack
the package over the NormalizationReport folder. No production Python script,
KNIME component, data schema or flow variable has changed. Generate a new
report, or rebuild an existing run with
`python rebuild_report.py /path/to/run_directory` (reapply the custom title
if necessary). Retain report records, matrices, annotations and saved view JSON.

## Selected-feature QC
- Uses the standard report plotting functions and plot settings for 19 selected
  diagnostics. This avoids separate implementations of the heatmap, density,
  PCA, UpSet and other visualizations.
- The default **Inherit whole-dataset settings** follows the standard plot
  options, including palette, scale, clustering basis, dendrograms, group
  strips, diagonal labels, cell labels, zoom/pan, PCA and UpSet controls.
  Choose **Independent settings** to adjust the same controls without affecting
  the whole-dataset figures. Independent settings are stored in the view JSON.
- Sample order and dendrogram may use the whole-data clustering, or be
  recalculated from selected features; the standalone dendrogram always
  recalculates its tree. Heatmap colour limits can use whole or selected
  statistics; inherited manual/full ranges are respected. Whole-data colour
  limits can clip the displayed colour, not the numerical values. Quantitative
  axes are selected-feature ranges by default, with an optional whole-data
  range when report-wide common axis scaling is enabled.
- New selected diagnostics: Phi, difference heatmap, KDE, PCA/scree,
  hierarchical clustering, sample/group UpSet, unexpected missingness,
  frequency, filtering decision curves, abundance deciles and group/contrast
  coverage. Existing sample/group completeness, box plots, Pearson, Jaccard
  and shared counts remain available. Exports use the existing PNG/SVG
  functions; pairwise matrices retain TSV export.
- All selected RowIDs, rather than only the current feature-table page, are
  analysed. The default counts entirely absent / unmapped selected features in
  the universe. Choose **Present at least once** to match the existing whole
  dataset's denominator. Abundance deciles always require observed values.
  PCA uses complete variable features; no imputation.
- Fitted trees are computed with the same distance families and linkage
  definitions as Python. Equivalent leaf ordering may differ; equal-distance
  linkage ties can be resolved differently. PCA signs or rotations within
  degenerate eigenspaces are not substantive differences.
- Results are cached for appearance-only changes. Errors and computational
  guard failures are shown in red; partial statistics are not presented as
  completed results.

## Feature profiles
The rectangular feature-by-sample heatmap retains its dedicated renderer,
with the shared palette list, colour reversal, optional manual limits, and
input/group/whole-Pearson sample order. Presence has a fixed binary colour
scheme. The existing profile paging and synchronized horizontal scrolling
are preserved. The detailed MA/scatter continues to support selected-only
data and annotation highlights. The full pairwise MA/scatter matrix still
uses whole-dataset data; selected-feature matrix mode is not included here.

## Limits
The 10-second default per-panel computational budget is adjustable to
1–120 s (matrix loading and rendering are separate). There is no selection
count cap; memory and computational guardrails remain: 15 million cells for
exact distributions or PCA, 250,000 sample pairs, 180 samples for recalculated
PCA and 300 for recalculated clustering. Very large binary pattern sets and
abundance-decile calculations have separate memory guards. View file size /
browser storage limits remain as before.

## Validation
- JavaScript syntax and existing Python smoke tests.
- Node feature tests: filtering, saved sets, migration, exact RowID linkage,
  TSV escaping, coverage, selected pair diagnostics and cancellation.
- Python/Node numerical cross-check of selected diagnostics on synthetic data
  with missing values, 21 clustering combinations, and centered/scaled PCA.
- Shared renderer entry points exercised using a lightweight DOM/plot stub;
  inherited colour limits and sample order match the whole-dataset renderer,
  and independent controls do not change global settings.
- A self-contained synthetic demo report is supplied separately. No live
  browser visual/interaction test was possible in the execution environment.
  Test actual layout, Firefox 99, zoom gestures and network-share persistence
  on the target systems.
