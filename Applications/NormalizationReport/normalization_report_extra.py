"""Additional v0.3 diagnostics. No dependencies beyond the existing stack."""
import base64
import numpy as np
from scipy.cluster.hierarchy import linkage, dendrogram
from scipy.spatial.distance import squareform
from scipy.ndimage import gaussian_filter1d


def density(a):
    # Histogram approximation to Gaussian KDE; common grid, per-sample Scott bandwidth.
    vals = a[np.isfinite(a)]
    if not vals.size:
        return {'x': [], 'curves': []}
    bandwidths = []
    for col in a.T:
        v = col[np.isfinite(col)]
        sd = np.std(v, ddof=1) if len(v)>1 else 0.
        bandwidths.append(float(sd*len(v)**(-.2)) if sd>0 else None)
    lo, hi = float(vals.min()), float(vals.max())
    pad = 4*max([x for x in bandwidths if x is not None] or [max(abs(lo)*.01,.01)])
    edges=np.linspace(lo-pad, hi+pad, 513)
    x=(edges[:-1]+edges[1:])/2
    step=edges[1]-edges[0]
    curves=[]
    for col,bw in zip(a.T,bandwidths):
        v=col[np.isfinite(col)]
        if bw is None or not len(v):
            curves.append(None); continue
        h=np.histogram(v,bins=edges)[0].astype(float)
        y=gaussian_filter1d(h, max(bw/step, .5), mode='constant')
        y/=y.sum()*step
        curves.append(y.round(8).tolist())
    return dict(x=x.tolist(),curves=curves,bandwidth=bandwidths)


def pca(a, scale=False, top=0):
    # Samples = observations; features = variables. No imputation, feature centering.
    x=a[np.isfinite(a).all(axis=1)].T.copy()
    n_complete=x.shape[1]
    if x.shape[0]<2 or not n_complete:
        return dict(n_complete=n_complete, n_features=0, scores=[], variance=[], reason='Fewer than two samples or no complete features')
    x-=x.mean(axis=0)
    sd=np.sqrt(np.sum(x*x,axis=0)/(x.shape[0]-1))
    keep=sd>0
    x=x[:,keep]
    sd=sd[keep]
    if top and x.shape[1]>top:
        ix=np.argsort(-sd,kind="mergesort")[:top]
        x=x[:,ix];sd=sd[ix]
    if scale: x/=sd
    if not x.shape[1]:
        return dict(n_complete=n_complete,n_features=0,scores=[],variance=[],reason='No variable complete features')
    # Sample-space eigendecomposition; avoid storing feature loadings.
    eig,u=np.linalg.eigh(x@x.T)
    order=np.argsort(eig)[::-1]; eig=np.maximum(eig[order],0);u=u[:,order]
    positive=eig>eig[0]*max(x.shape)*np.finfo(float).eps
    eig=eig[positive];u=u[:,positive]
    # Orient signs deterministically by largest absolute sample score.
    if len(eig):
        signs=np.sign(u[np.argmax(np.abs(u),axis=0),np.arange(len(eig))]); u*=signs
    scores=u*np.sqrt(eig)
    return dict(n_complete=n_complete,n_features=x.shape[1],scores=scores.tolist(),variance=(100*eig/eig.sum()).tolist() if len(eig) else [],reason='')


def clusterings(record):
    out={}
    m=len(record['names'])
    for metric in ('pearson','jaccard','phi'):
        sim=np.array(record[metric],dtype=float)
        # Never invent distances. Greedily exclude most incomplete rows until all distances defined.
        keep=list(np.flatnonzero(np.isfinite(np.diag(sim))))
        while len(keep)>1:
            bad=~np.isfinite(sim[np.ix_(keep,keep)])
            if not bad.any():break
            keep.pop(int(np.argmax(bad.sum(axis=1))))
        excluded=[i for i in range(m) if i not in keep]
        for method in ('average','complete','single'):
            key=metric+'-'+method
            if len(keep)<2:
                out[key]=dict(order=keep+excluded,excluded=excluded,branches=[],leaves=keep);continue
            d=np.clip(1-sim[np.ix_(keep,keep)],0,2 if metric!='jaccard' else 1)
            d=(d+d.T)/2; np.fill_diagonal(d,0)
            z=linkage(squareform(d,checks=False),method=method)
            tree=dendrogram(z,no_plot=True)
            leaves=[keep[i] for i in tree['leaves']]
            out[key]=dict(order=leaves+excluded,excluded=excluded,leaves=leaves,
                          branches=[[[float((v-5)/10) for v in x],list(y)] for x,y in zip(tree['icoord'],tree['dcoord'])])
    return out


def binary_patterns(a):
    b=np.isfinite(a); b=b[b.any(axis=1)]
    width=(a.shape[1]+7)//8
    if not len(b):return dict(width=width,packed='',counts=[])
    patterns,counts=np.unique(np.packbits(b,axis=1),axis=0,return_counts=True)
    return dict(width=width,packed=base64.b64encode(patterns.tobytes()).decode('ascii'),counts=counts.tolist())


def enrich(record, data):
    a=data.to_numpy(dtype=float,copy=True); a[~np.isfinite(a)]=np.nan
    record['density']=density(a)
    record['pca']={'center':pca(a,False),'scale':pca(a,True)}
    # Precompute smaller high-variance feature sets; use all when fewer are available.
    for top in (500,1000,2000,5000):
        if record['pca']['center']['n_features']>top:
            for mode in ('center','scale'):
                record['pca'][mode+'_'+str(top)]=pca(a,mode=='scale',top)
    record['clustering']=clusterings(record)
    record['binary']=binary_patterns(a)
    record['schema_version']=3
    return record


def profile_clusterings(record):
    """Legacy-style Euclidean distance between rows of the displayed matrix.
    Exclude undefined profiles rather than substituting distances; preserve samples
    as unclustered at the end. No need for original intensities.
    """
    out = {}
    for metric in ('pearson', 'jaccard', 'phi', 'shared'):
        sim = np.asarray(record[metric], dtype=float)
        keep = np.flatnonzero(np.isfinite(np.diag(sim))).tolist()
        while len(keep) > 1:
            bad = ~np.isfinite(sim[np.ix_(keep, keep)])
            if not bad.any():
                break
            keep.pop(int(np.argmax(bad.sum(axis=1))))
        excluded = [i for i in range(len(sim)) if i not in keep]
        for method in ('average', 'complete', 'single'):
            key = metric + '-profile-' + method
            if len(keep) < 2:
                out[key] = dict(order=keep+excluded, excluded=excluded, branches=[], leaves=keep)
                continue
            z = linkage(sim[np.ix_(keep, keep)], metric='euclidean', method=method)
            tree = dendrogram(z, no_plot=True)
            leaves = [keep[i] for i in tree['leaves']]
            out[key] = dict(order=leaves+excluded, excluded=excluded, leaves=leaves,
                branches=[[[float((v-5)/10) for v in x], list(y)] for x,y in zip(tree['icoord'],tree['dcoord'])])
    return out
