"""Draft reporting helper for KNIME Normalization tests.
Dependencies: numpy, pandas, scipy, plotly; no R dependency.
Use capture() inline on the quantitative table before plotting, and build_report()
after all loops complete. Use a fresh run directory for images and records.
"""
import json
import ast
import re
import hashlib
from pathlib import Path
from html import escape
from collections import Counter
from datetime import datetime
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform

METHODS = {0:'No additional normalization', 1:'Median', 2:'Quantile', 3:'LoessF', 4:'VSN'}
PLOTS = {
    'violin plot (width based on count)':'violins-width-count',
    'violin plot (width same for all)':'violins-width-same',
    'box plot':'box-plot', 'kernel density plot':'kde-plot',
    'correlation clustermap (manual center)':'corr-clustermap-manual',
    'correlation clustermap (automatic center)':'corr-clustermap-auto',
    'hierarchical clustering':'hierarchical-cluster', 'PCA':'pca-plot',
    'UpSet':'upset-plot', 'scatter plot matrix':'scatter-plot',
    'scatter plot matrix (MA plots)':'ma-plot'}
SETTINGS = ['column_selection','sample_list','design','subset_bool','subset_list',
    'data_to_test_lists','methods','methods_current_data','graphs','subset_graphs',
    'current_method','data_name_file','data_name_graphsubtitle','normalization_filename',
    'prefix','suffix','subset_filename','subset_subtitle','design_subset','all_prefix','all_suffix',
    'correlation_method','distance_metric','cluster_method','clustermap_center_value',
    'clustermap_colormap','show_raw_data','annotation_size','figsize','plots_manual_y','plot_manual_switch','plot_size','manual_clustermap_center']

def split(v):
    """Accept CSV strings, sequences and KNIME stringified lists/tuples."""
    if v is None:
        return []
    if isinstance(v, str):
        v = v.strip()
        if not v:
            return []
        if v.startswith(('[', '(')) and v.endswith((']', ')')):
            try:
                parsed = ast.literal_eval(v)
            except (ValueError, SyntaxError) as exc:
                raise ValueError('Invalid serialized list flow variable: ' + v) from exc
            if not isinstance(parsed, (list, tuple)):
                raise ValueError('Expected a list or tuple flow variable: ' + v)
            v = parsed
        else:
            v = v.split(',')
    return [str(s).strip() for s in v if str(s).strip()]

def clean(x):
    if isinstance(x, np.ndarray): return clean(x.tolist())
    if isinstance(x, np.generic): return clean(x.item())
    if isinstance(x, float): return x if np.isfinite(x) else None
    if isinstance(x, dict): return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x, (list, tuple)): return [clean(v) for v in x]
    if x is None or isinstance(x,(str,int,bool)): return x
    return str(x)

def capture(df, fv, record_dir, subset=None, zero_is_missing=False):
    """df: quantitative columns ONLY, names already stripped by #1742.
    subset: explicitly 'all-samples' on #1749 branch; fv['subset_filename'] on #1750.
    record_dir: unique directory shared by all iterations of this report run.
    Returns the JSON path; caller passes original table through unchanged.
    """
    names = [str(c) for c in df.columns]
    if not names or len(set(names)) != len(names): raise ValueError('Missing or duplicate sample names')
    df = df.apply(pd.to_numeric, errors='raise')
    sample_list = split(fv.get('sample_list',fv.get('column_selection','')))
    design = split(fv.get('design',''))
    if design and (len(sample_list)!=len(design) or len(set(sample_list))!=len(sample_list)):
        raise ValueError('Experimental design does not map uniquely to sample_list')
    mapping = dict(zip(sample_list,design))
    if design and any(n not in mapping for n in names):
        raise ValueError('Quantitative columns do not match sample_list: '+str([n for n in names if n not in mapping]))
    groups = [mapping.get(n,'Unassigned') for n in names]
    subset = str(subset if subset is not None else fv.get('subset_filename','all-samples'))
    # KNIME #1752 currently selects columns by positional design indices. Check the result.
    if subset != 'all-samples' and fv.get('design_subset'):
        if groups != split(fv['design_subset']): raise ValueError('Subset design and actual sample names disagree')
    a = df.to_numpy(dtype=float,copy=True)
    a[~np.isfinite(a)] = np.nan
    if zero_is_missing: a[a==0] = np.nan
    n_input = len(a)
    a = a[np.isfinite(a).any(axis=1)]
    n = len(a); m = len(names)
    B = np.isfinite(a); b = B.astype(np.float64)
    counts = B.sum(axis=0); shared = (b.T @ b).astype(np.int64)
    union = counts[:,None]+counts[None,:]-shared
    with np.errstate(divide='ignore',invalid='ignore'):
        J = shared/union
        denom = np.sqrt((counts*(n-counts)).astype(float)[:,None]*(counts*(n-counts)).astype(float)[None,:])
        phi = (n*shared.astype(float)-counts[:,None].astype(float)*counts[None,:])/denom
    pearson = pd.DataFrame(a).corr(min_periods=3).to_numpy()
    valid = np.flatnonzero(counts>0); empty = np.flatnonzero(counts==0)
    order = valid
    if len(valid)>1:
        dist = 1-J[np.ix_(valid,valid)]; dist = np.clip((dist+dist.T)/2,0,1); np.fill_diagonal(dist,0)
        order = valid[leaves_list(linkage(squareform(dist),method='average'))]
    order = np.concatenate([order,empty]).astype(int)
    gc = {g:np.flatnonzero(np.asarray(groups)==g) for g in dict.fromkeys(groups)}
    freq = B.sum(axis=1)
    completeness = freq/m
    group_comp = {g:B[:,idx].mean(axis=1) for g,idx in gc.items()}
    # One common abundance reference and bin assignment within each scope, not group-specific bins.
    deciles=[]
    if n:
        med = np.nanmedian(a,axis=1)
        sorted_idx=np.argsort(med,kind='mergesort')
        for k,idx in enumerate(np.array_split(sorted_idx,min(10,n)),1):
            deciles.append(dict(bin=k,n=len(idx),median=float(np.median(med[idx])),
                low=float(med[idx].min()),high=float(med[idx].max()),
                overall=float(completeness[idx].mean()),groups={g:float(v[idx].mean()) for g,v in group_comp.items()}))
    thresholds=[]
    for t in range(0,101,5):
        if not n: break
        gpass=np.column_stack([v>=t/100 for v in group_comp.values()])
        thresholds.append(dict(threshold=t,overall=int((completeness>=t/100).sum()),
            any_group=int(gpass.any(axis=1).sum()),every_group=int(gpass.all(axis=1).sum())))
    group_summary=[]
    for g, v in group_comp.items():
        group_summary.append(dict(group=g,samples=len(gc[g]),mean=float(v.mean()) if n else None,
            any=int((v>0).sum()), half=int((v>=.5).sum()), all=int((v==1).sum())))
    group_patterns=[]
    if design and n:
        for i,g in enumerate(gc):
            for h in list(gc)[i+1:]:
                x,y=group_comp[g],group_comp[h]
                for t in [.5,.7,1.]:
                    group_patterns.append(dict(a=g,b=h,threshold=t,
                        both=int(((x>=t)&(y>=t)).sum()),
                        a_only=int(((x>=t)&(y<t)).sum()),b_only=int(((y>=t)&(x<t)).sum()),
                        neither=int(((x<t)&(y<t)).sum()),
                        a_absent_b=int(((x>=t)&(y==0)).sum()),b_absent_a=int(((y>=t)&(x==0)).sum())))
    pair_summary=[]
    if design:
        for i,g in enumerate(gc):
            for h in list(gc)[i:]:
                ix=[(x,y) for x in gc[g] for y in gc[h] if g!=h or x<y]
                if not ix: continue
                jj=np.array([J[x,y] for x,y in ix]); pp=np.array([pearson[x,y] for x,y in ix]); ss=np.array([shared[x,y] for x,y in ix])
                def median(v): return float(np.median(v[np.isfinite(v)])) if np.isfinite(v).any() else None
                pair_summary.append(dict(group1=g,group2=h,pairs=len(ix),jaccard=median(jj),pearson=median(pp),shared=median(ss)))
    settings={k:fv[k] for k in SETTINGS if k in fv}
    settings.update({k:fv[k] for k in fv if k.startswith(('pca_','upset_','violin_','boxplot_','kde_','scatter_','ma_','hierarch'))})
    dataset=str(fv.get('data_name_file','dataset')); method=int(fv.get('current_method',0))
    norm_name=str(fv.get('normalization_filename',dataset)); prefix=str(fv.get('all_prefix','')); suffix=str(fv.get('all_suffix',''))
    figure_dir=Path(str(fv['path'])); chosen=split(fv.get('graphs' if subset=='all-samples' else 'subset_graphs',''))
    figures=[dict(label=k,path=str(figure_dir/(prefix+subset+'_'+PLOTS[k]+'_'+norm_name+suffix+'.png'))) for k in chosen if k in PLOTS]
    record=dict(dataset=dataset,dataset_label=str(fv.get('data_name_graphsubtitle',dataset)),method=method,method_label=METHODS.get(method,str(method)),subset=subset,
        n_input=n_input,n=n,n_samples=m,n_complete=int((freq==m).sum()),n_valid=int(counts.sum()),completeness=float(counts.sum()/(n*m)) if n else None,
        names=names,groups=groups,counts=counts,order=order,jaccard=J,phi=phi,pearson=pearson,shared=shared,
        frequency=np.bincount(freq,minlength=m+1),deciles=deciles,thresholds=thresholds,pairs=pair_summary,group_summary=group_summary,group_patterns=group_patterns,settings=settings,figures=figures,
        zero_is_missing=zero_is_missing)
    record_dir=Path(record_dir); record_dir.mkdir(parents=True,exist_ok=True)
    key=hashlib.sha256(json.dumps([dataset,method,subset]).encode()).hexdigest()[:20]
    target=record_dir/(key+'.json'); tmp=target.with_suffix('.tmp')
    tmp.write_text(json.dumps(clean(record),allow_nan=False),encoding='utf-8'); tmp.replace(target)
    return target
