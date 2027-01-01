# Viewer 0.4.1 (development release)
Replace report_template.html only, or install this complete package over v0.4.0. No KNIME node or Python module changes. Rebuild existing reports with rebuild_report.py as before; retain the annotation archive and matrices.

- Separate feature selection and feature profile sections.
- Unlimited selection across table pages; replace/add/deselect passing results, clear, selected-only view.
- Named selections (save/load/delete), stored with the existing report view settings. Save report view to persist across PCs. Selection identity is tied to the embedded annotation archive; re-exporting it may invalidate saved selections.
- Contains, equals, exclusion and pasted-list matching; sortable table, draggable column widths, adjustable row/table height.
- Comparison panels side by side, horizontal scroll linked; configurable 1–50 features per rendered page (default 12), not a selection limit. Click Plot / refresh after changing selection or comparison. Box plots, sample profiles and group completeness. Common intensity range uses existing axis lock setting.
- Detailed MA/scatter hover annotations and selected-point overlay; choose fields in the separate annotation settings and apply. Overlay respects existing point cap.
- Existing legacy plots and precomputed QC unchanged. Selected-feature QC recalculation, multi-condition filters, heatmaps and TSV export remain future work.

Validation: existing Python numerical/export self-test passed; JavaScript syntax checked; Chromium set_content smoke test on synthetic 70-feature report confirmed selection of all 70, named set creation, 24 rendered plots across two panels and captured preferences, no page errors. Direct file navigation was blocked by the test environment; Firefox 99, network-share persistence, scroll synchronization and detailed MA/scatter overlay still need integration testing.
