# Paste into the final Python Script AFTER the outer cleanup loop.
import knime.scripting.io as knio
import pandas as pd
import sys
from pathlib import Path
sys.path.insert(0, '/home/knimeuser/knime-workspace/gitfolders/KNIME_metanodes/Applications/NormalizationReport/')
from normalization_report_v2 import build_comparison_report

df = knio.input_tables[0].to_pandas()
completed = df.loc[df['Status'] == 'Completed']
if len(completed) != 1:
    raise RuntimeError('QC calculations were not completed correctly.')
output_dir = Path(completed['Output_directory'].iloc[0])
if not output_dir.is_dir():
    raise RuntimeError('Output directory not found: ' + str(output_dir))
report = build_comparison_report(output_dir)
if not report.is_file():
    raise RuntimeError('HTML report generation failed.')
knio.flow_variables['path'] = str(output_dir) + '/'
knio.flow_variables['normalization_report_path'] = str(report)
knio.flow_variables['normalization_report_completed'] = True
knio.output_tables[0] = knio.Table.from_pandas(pd.DataFrame({'Status': ['Completed'], 'Output_directory': [str(output_dir)], 'Report': [str(report)]}))
print('Normalization QC report generated: ' + str(report))
