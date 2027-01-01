"""Cross-check browser selected QC with Python reference on a deterministic dataset.
Run using the report Python environment and Node.js (>=16).
"""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import numpy as np
import pandas as pd
from normalization_report_v2 import capture_dataset
from normalization_report_extra import profile_clusterings

def main():
    rng=np.random.default_rng(42)
    a=rng.normal(24,2.0,(81,6))
    a[rng.uniform(size=a.shape)<.16]=np.nan
    a[0,:]=np.nan
    a[1,:]=1.0
    names=['A','B','C','D','E','F']
    df=pd.DataFrame(a,columns=names)
    with TemporaryDirectory() as d:
        capture_dataset(df,dict(path=d,design='G,G,G,H,H,H',sample_list=','.join(names),data_name_file='fixture',current_method=0,subset_bool=False),True)
        record=json.loads(next((Path(d)/'.report_records').glob('*.json')).read_text())
        record["clustering"].update(profile_clusterings(record))
        fixture=dict(rows=[[float(x) if np.isfinite(x) else None for x in row] for row in a],record=record)
        f=Path(d)/'fixture.json';f.write_text(json.dumps(fixture,allow_nan=False,default=lambda v:v.item()))
        subprocess.run(['node',str(Path(__file__).with_name('self_test_selected_qc.js')),str(f)],check=True)
if __name__=='__main__':main()
