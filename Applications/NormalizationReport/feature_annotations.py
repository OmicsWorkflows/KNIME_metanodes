"""One annotation export per report run; no quantitative columns required."""
import gzip
import json
from pathlib import Path
import pandas as pd

def export_annotations(df, output_dir):
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    keys = df.index.astype(str).tolist()
    columns = df.columns.astype(str).tolist()
    if len(set(keys)) != len(keys) or len(set(columns)) != len(columns):
        raise ValueError('Duplicate annotation RowIDs or column names')
    path = root / 'feature_annotations.json.gz'
    if not columns:
        path.unlink(missing_ok=True)
        return None
    tmp = root / 'feature_annotations.tmp'
    with gzip.open(tmp, 'wt', encoding='utf-8') as f:
        json.dump({'version': 1, 'columns': columns, 'keys': keys,
                   'rows': [[None if pd.isna(v) else str(v) for v in row]
                            for row in df.itertuples(index=False, name=None)]}, f, ensure_ascii=False)
    tmp.replace(path)
    return path
