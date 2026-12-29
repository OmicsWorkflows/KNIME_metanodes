"""Quick reproducible smoke tests, runnable in the KNIME Python environment."""
import base64
import hashlib
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import pandas as pd
from normalization_report_extra import binary_patterns, pca, density
from normalization_report_v2 import capture_dataset, build_comparison_report


def main():
    rng=np.random.RandomState(23)
    a=rng.normal(size=(1000,6))
    a[rng.uniform(size=a.shape)<.2]=np.nan
    a[0,:]=np.nan
    a[1,:]=1.0
    b=np.isfinite(a); b=b[b.any(axis=1)]
    bp=binary_patterns(a)
    bits=np.unpackbits(np.frombuffer(base64.b64decode(bp['packed']),dtype=np.uint8).reshape(-1,bp['width']),axis=1)[:,:6]
    counts=np.array(bp['counts'])
    assert counts.sum()==len(b)
    np.testing.assert_array_equal(counts@bits,b.sum(axis=0))
    np.testing.assert_array_equal((bits.T*counts)@bits,b.astype(int).T@b.astype(int))
    for t in (0,50,70,100):
        c=np.column_stack([b[:,:3].sum(axis=1),b[:,3:].sum(axis=1)])
        p1=Counter(map(tuple,c>0 if t==0 else c*100>=t*3))
        d=np.column_stack([bits[:,:3].sum(axis=1),bits[:,3:].sum(axis=1)])
        p2=Counter()
        for row,n in zip(d>0 if t==0 else d*100>=t*3,counts):p2[tuple(row)]+=n
        assert p1==p2
    for top in (0,25):
        for scale in (False,True):
            x=a[np.isfinite(a).all(axis=1)].T.copy();x-=x.mean(axis=0);sd=x.std(axis=0,ddof=1);x=x[:,sd>0];sd=sd[sd>0]
            if top:
                ix=np.argsort(-sd,kind='mergesort')[:top];x=x[:,ix];sd=sd[ix]
            if scale:x/=sd
            s=np.linalg.svd(x,compute_uv=False);ev=s*s/(s*s).sum()*100
            out=pca(a,scale,top);np.testing.assert_allclose(out['variance'],ev[:len(out['variance'])],atol=1e-8)
    for x in (np.empty((0,2)),np.array([[np.nan,np.nan]]),np.array([[1.],[2.]]),np.array([[1.,1.],[2.,2.]])):
        pca(x);density(x);binary_patterns(x)
    with TemporaryDirectory() as d:
        df=pd.DataFrame(a,columns=['a','b','c','d','e','f']);fv=dict(path=d,sample_list=str(list(df.columns)),design='A,A,A,B,B,B',subset_bool=True,subset_list='A,B,A+B',data_name_file='smoke',current_method=0,graphs='',subset_graphs='')
        assert capture_dataset(df,fv,True)==4
        recs=[json.loads(p.read_text()) for p in (Path(d)/'.report_records').glob('*.json')];r=next(x for x in recs if x['subset']=='all-samples')
        assert r['schema_version']==3
        assert hashlib.sha256((Path(d)/r['matrix']).read_bytes()).hexdigest()==r['matrix_sha256']
        assert build_comparison_report(d).is_file()
        assert not list((Path(d)/'matrices').glob('*.npz.js'))
        assert '"matrix_loader":' not in (Path(d)/'normalization_report.html').read_text()
        import re
        html=(Path(d)/'normalization_report.html').read_text()
        blocks=re.findall(r'<script type="application/octet-stream" id="npz-([^"]+)">([^<]+)</script>',html)
        assert len(blocks)==1
        assert base64.b64decode(blocks[0][1])==(Path(d)/r['matrix']).read_bytes()
        build_comparison_report(d,prepare_browser_matrices=False)
        assert 'id="npz-'+blocks[0][0]+'"' not in (Path(d)/'normalization_report.html').read_text()
    print('All numerical and export smoke tests passed.')

if __name__=='__main__':main()
