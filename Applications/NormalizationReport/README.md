# KNIME Normalization Report v0.3.0

This update is a drop-in replacement for the external v0.2.x reporting modules/template. Existing capture/assembly function names are deliberately retained. The original KNIME normalization calculations are not changed.

## Install

Copy these four files together into:

```
/home/knimeuser/knime-workspace/gitfolders/KNIME_metanodes/Applications/NormalizationReport/
```

- `normalization_report_core.py` (includes v0.2.1 flow-variable parsing fix)
- `normalization_report_v2.py` (v0.3 exporter and report assembly; old module name retained)
- `normalization_report_extra.py` (new diagnostic calculations)
- `report_template.html` (v0.3 viewer)

`numpy`, `pandas`, `scipy`, `plotly` are the only non-standard Python dependencies. No extra R packages. Use the same Python environment as the modern KNIME Python Script nodes. Restart KNIME's Python process if stale modules are cached. Run a fresh normalization session to generate schema-3 JSON records; changing only the template cannot generate new numerical results. Older records can still be displayed by the original sections, but are missing the new diagnostics.

## Integration

No new KNIME nodes are required. The capture node #1753 remains after normalization, before the legacy plotting nodes. The assembly node remains after the outer cleanup loop and reads `Output_directory` from the completion table. Existing code snippets are provided in `knime_capture_qc.py` and `knime_build_report.py`.

`export_matrix=True` writes optional compressed NPZ matrices and their SHA-256 digest. The new interactive MA/scatter section needs these files; all other visualizations use compact summaries and binary patterns and work with `export_matrix=False`. The actual quantitative table is passed through unchanged. Output files remain in the run directory independently of KNIME execution state.

For an existing run, a standalone regeneration is possible (provided the appropriate records exist):

```
python rebuild_report.py /path/to/run_folder
```

This does not reset or execute other KNIME nodes.

## Viewer additions

- KDE: approximate Gaussian kernel density estimates evaluated on a common 512-bin grid per scope; per-sample Scott bandwidth. Constant or empty samples are omitted. Individual sample curves or equal-weight mean sample densities per experimental group. Shared axes across panels are optional.
- PCA: complete-case features only, constant features removed, samples are observations. Center-only or center + unit variance; all variable complete features or top 500/1000/2000/5000 by decreasing sample SD before scaling. PC selection, scree plot, optional labels and 95% normal-reference data ellipses (not confidence intervals for the means). PCA is fitted separately per panel; common feature universes and joint PCA are not implemented. The legacy R script ranks by ascending CV when limiting features, despite its plot text referring to high standard deviation; this implementation intentionally uses decreasing SD.
- Clustering: direct 1−Pearson/Jaccard/Phi dissimilarities; average, complete or single linkage; input/group order also available. Samples with undefined distances are greedily excluded from the tree and appended to heatmap order. Dendrograms shown separately or above heatmaps if the tree's order aligns. In common order mode, the inline tree is explicitly the first panel's tree, not the target panel's independently fitted tree. Disable common order for each panel's own tree. No Ward linkage on these dissimilarities.
- Difference heatmap: selected similarity or shared-count matrix minus panel 1, aligned by sample names, symmetric shared colour range, optional manual limit. Differences do not imply improvement; different feature universes can contribute.
- Sample UpSet: exact mutually exclusive intersections of finite-value patterns, top 30 by default (1–100 selectable), sort by count/degree/one absent, filter for exactly one absent or present/exclude all-present. Row labels include set sizes and group colour strips. Click bars or dots to inspect members. All-zero patterns within the scope are excluded by construction. The number of features in omitted intersections is reported.
- Group UpSet: adjustable minimum within-group percent (0 = at least one valid observation; default 50%) or absolute number of samples. Group membership is a coverage threshold, not necessarily complete absence in groups that fail. Displayed intersections can be synchronized across panels when the set names are identical; ranking then uses the maximum count in any panel, not pooled feature identities. No arbitrary new subsets yet.
- Unexpected missingness: for each sample, count features meeting a completeness criterion among other samples in the same group or subset and missing in the evaluated sample. Default 80% among other samples in the same group; count or fraction of eligible reference features. Not a statistical outlier test. Samples with no peers are undefined.
- Optional sample-pair MA/scatter: choose the same pair across comparison panels. Load the relevant `matrices/*.npz` explicitly with the local file picker (multiple files can be selected). No uploads, server, or matrix embedding. Browser validates archive name, dimensions, sample order and jointly quantified count; SHA-256 is additionally verified when Web Crypto is available. The file names are shown for missing matrices. The NPZ parser supports the generated float64 C- or Fortran-order arrays, Unicode sample names, stored or deflate compression, and ordinary ZIP central directories (not >4 GB ZIP64 archives). Modern Chromium/Firefox with `DecompressionStream('deflate-raw')` needed. For MA, X=(A+B)/2, Y=B−A in the current intensity units, optionally a binned median trend (not LOESS). All observed pairs contribute to stats; points may be evenly thinned by matrix row order for rendering. SVG fallback caps display at 20,000 when WebGL is unavailable. Row numbers are matrix row indices, not stable precursor IDs. Shared axes are available. Files are held in browser memory only for the session and can be unloaded.
- All previous interactive diagnostics, side navigation, collapsible sections, group colours, shared comparison controls, heatmap ranges, help texts, and exact legacy PNG filename discovery remain.

## Suggested legacy selection

Start by retaining the original scatter and MA plot matrices only for selected subsets, and turn off violin/box/KDE/correlation clustermaps/hierarchical clustering/PCA/UpSet. After validating the optional matrix viewer, you can also turn off scatter and MA matrices if selected-pair inspection is sufficient. Keep legacy graphs as needed for exact legacy plotting settings, all-pairs overview, or threshold-based UpSet (the new one uses finite-value presence, not the legacy binary threshold). If the existing plotting metanode cannot accept an empty graph selection, keep one legacy graph until the branch is updated. This package does not change any KNIME workflow wiring.

## Validation and limitations

Numerical checks used the earlier 19,820 × 78 DIA-NN log2 precursor matrix, 3 dataset/method combinations (original supplied data, Python median-normalized example, and a >=50% completeness-filtered example), and all/C/PD/C+PD scopes. The demo alternatives are not outputs from the user's R normalization nodes. Binary patterns and group intersection counts were checked independently; PCA variance was compared with SVD; MA/scatter coordinates checked against NumPy. Browser tests were run using embedded HTML in Chromium because direct file navigation was restricted by the test environment. They covered all plots, local NPZ file picker, dendrograms, comparison controls and navigation. Actual local-file URL behaviour and execution within KNIME Docker 4.7.7a / 5.11.0 have not been verified. Python package versions in the containers remain unknown. No inference of statistical significance or automatic normalization selection is made. For very large reports, reduce number of subsets and/or panels; summary records themselves can grow substantially.
