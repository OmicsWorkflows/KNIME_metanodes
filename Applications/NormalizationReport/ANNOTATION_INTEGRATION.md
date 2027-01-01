> Current viewer: v0.4.3. The KNIME integration instructions below remain valid; the prototype-specific UI limits and feature list are historical. See CHANGELOG_0.4.3.md for current behavior.

# v0.4.0 prototype — KNIME integration
Use a separate branch from the original input table. Select annotation columns with a Column Filter (exclude all quantitative columns); preserve RowIDs. Configure the filter using an optional component column selection. Connect the run-directory flow variable `path` from the existing run initialization, outside loops. Always execute the export, including with zero selected columns (removes stale annotation export). Ensure the final report builder #1755 depends on completion of this branch via a flow-variable connection/merge. Do not change the existing quantitative capture or legacy figure branches.

Modern Python Script with one table input, no table output:

```python
import sys
import knime.scripting.io as knio
sys.path.insert(0, '/home/knimeuser/knime-workspace/gitfolders/KNIME_metanodes/Applications/NormalizationReport/')
from feature_annotations import export_annotations
export_annotations(knio.input_tables[0].to_pandas(), knio.flow_variables['path'])
knio.flow_variables['annotation_export_completed'] = True
```

Keep quantitative matrix export enabled. Existing report builder automatically embeds the gzip file if present. Select comparison panels and subset before plotting; click Plot selected features again after changing them. Annotation search is case-insensitive substring matching, with 50 rows per page and up to 20 selected rows per plot request. Missing observations are excluded from boxes and counted in group coverage. No aggregation of multiple precursor rows. Existing QC statistics are unchanged. This prototype does not yet implement highlighting in existing MA/scatter plots, sample profile lines, shared feature selection persistence or dynamic QC recalculation. Browser and KNIME integration testing remain necessary. The supplied metanode archive is not modified.
