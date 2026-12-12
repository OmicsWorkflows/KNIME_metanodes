# Paste into Python Script #1753 (1 input and 1 output table).
import knime.scripting.io as knio
import sys
sys.path.insert(0, '/home/knimeuser/knime-workspace/gitfolders/KNIME_metanodes/Applications/NormalizationReport/')
from normalization_report_v2 import capture_dataset

df = knio.input_tables[0].to_pandas()
fv = dict(knio.flow_variables)
n = capture_dataset(df, fv, export_matrix=True)
print('Captured {} scopes: {} / method {}'.format(n, fv['data_name_file'], fv['current_method']))
knio.output_tables[0] = knio.input_tables[0]
