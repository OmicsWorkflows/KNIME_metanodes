"""KNIME normalization QC export and offline comparison report, v0.3.
Requires numpy, pandas, scipy and plotly (no new R dependencies).
"""
import json
import re
import hashlib
import base64
import warnings
from pathlib import Path
from urllib.parse import quote
import numpy as np
import pandas as pd
from normalization_report_extra import enrich, profile_clusterings
from normalization_report_core import capture, clean, split, METHODS, PLOTS


def write_json(path, obj):
    path = Path(path)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(clean(obj), allow_nan=False, ensure_ascii=False), encoding='utf-8')
    tmp.replace(path)


def capture_dataset(df, flow_variables, export_matrix=True):
    """Call once per dataset/method, BEFORE the all-sample plotting metanode.
    df must contain only quantitative columns; zero is valid on log scale.
    All configured subsets are derived by name, without duplicate matrix files.
    """
    fv = dict(flow_variables)
    root = Path(str(fv['path']))
    records = root / '.report_records'
    records.mkdir(parents=True, exist_ok=True)
    samples = [str(x) for x in df.columns]
    if not samples or len(set(samples)) != len(samples):
        raise ValueError('Empty or duplicate sample columns')
    selected = split(fv.get('sample_list', fv.get('column_selection', '')))
    if len(set(selected)) != len(selected) or set(selected) != set(samples):
        raise ValueError('Selected samples do not match quantitative columns: '+str(sorted(set(selected)^set(samples))))
    design = split(fv.get('design', ''))
    subset_enabled = str(fv.get('subset_bool', False)).lower() in ('true','1')
    warnings = []
    if len(design) != len(selected):
        if subset_enabled:
            raise ValueError('Subset analysis requires one group label per selected sample')
        if design:
            warnings.append('Design length does not match sample selection; group diagnostics omitted.')
        design = []
        fv['design'] = ''
    mapping = dict(zip(selected, design))
    # Standardize the report order; original KNIME output is NOT modified.
    df = df.loc[:, selected].apply(pd.to_numeric, errors='raise')
    fv['sample_list'] = ','.join(selected)
    dataset = str(fv['data_name_file'])
    method = int(fv['current_method'])
    if method not in METHODS:
        raise ValueError('Unsupported normalization method: '+str(method))
    identity = [dataset, str(fv.get('prefix','')), str(fv.get('suffix','')), str(fv.get('data_name_graphsubtitle',''))]
    key = hashlib.sha256(json.dumps([dataset,method]).encode()).hexdigest()[:20]
    marker = records / ('identity_'+key+'.meta')
    if marker.exists() and json.loads(marker.read_text(encoding='utf-8')) != identity:
        raise ValueError('Dataset file names must be unique across input definitions: '+dataset)
    write_json(marker, identity)
    a = df.to_numpy(dtype=np.float64, copy=True)
    a[~np.isfinite(a)] = np.nan
    matrix_rel = None
    matrix_sha256 = None
    if export_matrix:
        folder = root / 'matrices'; folder.mkdir(exist_ok=True)
        matrix = folder / (key+'.npz')
        temp = folder / (key+'.tmp.npz')
        # Unicode arrays, no Python-object pickles. Row keys may be KNIME-generated.
        np.savez_compressed(temp, values=a, samples=np.asarray(selected,dtype=str),
                            row_keys=np.asarray(df.index.astype(str),dtype=str))
        temp.replace(matrix)
        matrix_rel = 'matrices/'+matrix.name
        h = hashlib.sha256()
        with matrix.open('rb') as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b''):
                h.update(block)
        matrix_sha256 = h.hexdigest()
    scopes = [('all-samples', selected, '')]
    if subset_enabled:
        seen = {'all-samples'}
        for spec in split(fv.get('subset_list','')):
            gs = [g.strip() for g in spec.split('+')]
            if not all(gs) or len(set(gs)) != len(gs) or not set(gs).issubset(set(design)):
                raise ValueError('Unknown or repeated group in subset: '+spec)
            scope = spec.replace(' ','').replace('+','-')  # exact #1752 naming
            if scope in seen:
                raise ValueError('Duplicate or colliding subset filename: '+scope)
            seen.add(scope)
            cols = [s for g in gs for s in selected if mapping[s]==g]
            scopes.append((scope, cols, spec))
    for scope, cols, spec in scopes:
        local = dict(fv)
        local['subset_filename'] = scope
        local['subset_subtitle'] = spec
        local['design_subset'] = ','.join(mapping[s] for s in cols) if design else ''
        data = df.loc[:, cols]
        dest = capture(data, local, records, subset=scope, zero_is_missing=False)
        r = json.loads(dest.read_text(encoding='utf-8'))
        r['schema_version'] = 2
        r['matrix'] = matrix_rel
        r['matrix_sha256'] = matrix_sha256
        r['warnings'] = warnings
        r['settings']['report_matrix_export'] = export_matrix
        r['settings']['report_scale'] = 'log-scale assumed; method-specific units may differ'
        r['settings']['report_row_keys'] = 'KNIME row keys; feature identity not guaranteed across matrices'
        # Precompute standard Tukey box statistics; no individual values in HTML.
        boxes=[]
        for s in cols:
            v = data[s].to_numpy(dtype=float); v=v[np.isfinite(v)]
            if not len(v): continue
            q1,med,q3=np.percentile(v,[25,50,75]); iqr=q3-q1
            boxes.append(dict(sample=s, q1=q1, median=med, q3=q3,
                              lower=v[v>=q1-1.5*iqr].min(),upper=v[v<=q3+1.5*iqr].max(),n=len(v)))
        r['boxes']=boxes
        # All effective flow variables, limited to non-sensitive reporting settings.
        # Existing core captures the known plotting settings; supplement known variables.
        for k in ('graph_subtitle','graph_subtitle_subset','current_data_selection','methods_no','counting_loop'):
            if k in local:r['settings'][k]=clean(local[k])
        enrich(r, data)
        write_json(dest,r)
    return len(scopes)


# Exact naming convention in KNIME Python Edit Variable #1719.
NORMALIZATION_SUFFIXES = {0: '', 1: ' + median-norm', 2: ' + quantile-norm',
                          3: ' + loessf-norm', 4: ' + vsn-norm'}


def resolve_figures(root, record):
    """Resolve existing PNGs at assembly time, including old capture records.
    Prefer exact KNIME names; never fuzzy-match a different method or subset.
    Look in the current run directory, so moving a run folder is supported.
    """
    settings = record.get('settings', {})
    dataset = str(record['dataset'])
    method = int(record['method'])
    scope = record['subset']
    prefix = str(settings.get('all_prefix', ''))
    suffix = str(settings.get('all_suffix', ''))
    registered = {f['label']: f for f in record.get('figures', [])}
    selection = split(settings.get('graphs' if scope == 'all-samples' else 'subset_graphs', ''))
    def filename(plot, method_id):
        return prefix + scope + '_' + plot + '_' + dataset + NORMALIZATION_SUFFIXES[method_id] + suffix + '.png'
    results = []
    for label, plot in PLOTS.items():
        expected = filename(plot, method)
        canonical = root / expected
        f = registered.get(label, {})
        recorded = Path(f['path']).name if f.get('path') else None
        # A stale flow variable can refer to an explicitly different method.
        wrong_method = {filename(plot, j) for j in NORMALIZATION_SUFFIXES if j != method}
        candidates = [canonical]
        if recorded and recorded != expected and recorded not in wrong_method:
            candidates.append(root / recorded)
        # Include exact existing figures even when the selection was not serialized.
        found = next((p for p in candidates if p.is_file()), None)
        if found is None and label not in registered and label not in selection:
            continue
        p = found if found is not None else canonical
        results.append(dict(label=label, exists=found is not None,
                            url=quote(p.relative_to(root).as_posix(), safe='/'),
                            filename=p.name, expected=expected,
                            checked=[x.name for x in candidates],
                            recorded=recorded,
                            resolution=('exact' if p == canonical else 'recorded') if found is not None else 'missing'))
    return results


def prepare_matrix_loaders(root, records, enabled=True):
    """Create lazy, offline-compatible classic JS wrappers of existing NPZs.
    These contain compressed bytes only; they are not embedded in the HTML.
    One wrapper per matrix/checksum, reused across subsets and report rebuilds.
    """
    seen = {}
    for r in records:
        r.pop('matrix_loader', None)
        rel = r.get('matrix')
        digest = r.get('matrix_sha256')
        if not enabled or not rel or not digest:
            continue
        key = (rel, digest)
        if key not in seen:
            seen[key] = None
            src = root / rel
            if not src.is_file():
                continue
            if src.resolve().parent != (root / 'matrices').resolve():
                raise ValueError('Unexpected matrix path: ' + str(rel))
            if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
                raise ValueError('Invalid matrix checksum')
            dest = src.with_name(src.stem + '.' + digest + '.npz.js')
            if not dest.is_file():
                tmp = dest.with_suffix('.tmp')
                h = hashlib.sha256()
                try:
                    with src.open('rb') as f, tmp.open('w', encoding='ascii') as out:
                        out.write('window.__normalizationMatrixRegister(' + json.dumps(digest) + ',[\n')
                        first = True
                        for block in iter(lambda: f.read(3 * 256 * 1024), b''):
                            h.update(block)
                            if not first:
                                out.write(',\n')
                            first = False
                            out.write('"' + base64.b64encode(block).decode('ascii') + '"')
                        out.write('\n]);\n')
                    if h.hexdigest() != digest:
                        warnings.warn('Matrix differs from captured checksum: ' + str(src))
                        continue
                    tmp.replace(dest)
                finally:
                    if tmp.exists():
                        tmp.unlink()
            seen[key] = quote(dest.relative_to(root).as_posix(), safe='/')
        if seen[key]:
            r['matrix_loader'] = seen[key]


def order_report_records(records):
    """Use the original #1738 dataset definition and #1719 method order.

    Old/incomplete records fall back deterministically to dataset name and
    numeric method order. Keep all-samples first, then configured subsets.
    """
    dataset_rank, scope_rank, method_rank = {}, {'all-samples': 0}, {}
    for r in records:
        settings = r.get('settings', {})
        # Match the original KNIME #1738 parser: 4 or 5 quoted fields per line.
        for line in str(settings.get('data_to_test_lists', '')).splitlines():
            fields = re.findall(r'"([^"]*)"', line)
            if len(fields) not in (4, 5):
                continue
            name = fields[3]
            dataset_rank.setdefault(name, len(dataset_rank))
            if len(fields) == 5:
                for i, method in enumerate(split(fields[4])):
                    if method.isdigit():
                        method_rank.setdefault((name, int(method)), i)
        for i, method in enumerate(split(settings.get('methods_current_data', ''))):
            if method.isdigit():
                method_rank.setdefault((r['dataset'], int(method)), i)
        for spec in split(settings.get('subset_list', '')):
            scope = spec.replace(' ', '').replace('+', '-')
            scope_rank.setdefault(scope, len(scope_rank))
    records.sort(key=lambda r: (
        scope_rank.get(r['subset'], len(scope_rank)), r['subset'],
        dataset_rank.get(r['dataset'], len(dataset_rank)), r['dataset'],
        method_rank.get((r['dataset'], int(r['method'])), len(METHODS)),
        int(r['method'])))
    return records


def build_comparison_report(output_dir, prepare_browser_matrices=True):
    """Run after ALL existing loop ends. No network or browser server required."""
    from plotly.offline import get_plotlyjs
    root=Path(output_dir)
    records=[json.loads(p.read_text(encoding='utf-8')) for p in (root/'.report_records').glob('*.json')]
    if not records: raise ValueError('No report records found in '+str(root))
    order_report_records(records)
    for r in records:
        r['figures'] = resolve_figures(root, r)
        r.setdefault('clustering', {}).update(profile_clusterings(r))
        r['completeness_input']=r['n_valid']/(r['n_input']*r['n_samples']) if r['n_input'] and r['n_samples'] else None
    prepare_matrix_loaders(root, records, enabled=prepare_browser_matrices)
    # Escape script delimiters even if user-defined names contain HTML.
    payload=json.dumps(records,ensure_ascii=True,allow_nan=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    template=Path(__file__).with_name('report_template.html').read_text(encoding='utf-8')
    html=template.replace('/*__PLOTLY__*/',get_plotlyjs(),1).replace('__REPORT_DATA__',payload,1)
    out=root/'normalization_report.html'; temp=root/'normalization_report.tmp'
    temp.write_text(html,encoding='utf-8'); temp.replace(out)
    return out
