"""Social-coda extension. See SOCIAL_PLAN.md. Run after download19.py."""
from decimal import Decimal
import csv
import json
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat

from compass import checked_csv, angular_gap, scores, tail, TAU
from download19 import verify

RETAG = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
CONTEXT = 'dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda'
BAD = {'sw106b', 'sw114b', 'sw119b', 'sw133b'}
# T-686, experiments/galapagos-ocean/extensions/dominica.py
RELEASE = {'sw061b': 26830, 'sw078a': 35600, 'sw085a': 34260, 'sw090b': 32485,
           'sw106a': 30655, 'sw106b': 32175, 'sw114b': 23390, 'sw119a': 33470,
           'sw119b': 31620}


def pose(data, t, lo, hi):
    fs = float(data['fs'])
    i, j = np.floor([(t + lo)*fs, (t + hi)*fs]).astype(int)
    if i < 0 or j > len(data['head']):
        return np.nan
    h, p, depth = [data[k][i:j] for k in ('head', 'pitch', 'p')]
    if (not np.isfinite([h,p,depth]).all() or np.median(abs(p)) >= np.pi/4
            or np.median(depth) < 1):
        return np.nan
    vec = np.exp(1j*h).mean()
    return float(np.angle(vec)) if abs(vec) >= .8 else np.nan


def at_least_five(d):
    return d[d.groupby('Tag').Tag.transform('size') >= 5].copy()


def audit(folder):
    a = checked_csv(folder / 'retagged.csv', RETAG)
    c = checked_csv(folder / 'retag_context.csv', CONTEXT)
    assert (c.row.to_numpy() == np.arange(len(a))+2).all() and (c.tag == a.Tag).all()
    d = a.join(c)
    info = dict(rows=len(d), focal=int((d.Focal == 1).sum()))
    d = d[(d.Focal == 1) & ~d.Tag.isin(BAD) & (d.nClicks >= 3)
          & (d.motion == 'ok') & (d.view_risk == 0) & (d.dual_credit == 0)].copy()
    mat = d[[f'ICI{k}' for k in range(1,41)]].to_numpy()
    mask = np.arange(1,41)[None,:] < d.nClicks.to_numpy()[:,None]
    assert (d.nClicks <= 41).all()
    ok = np.where(mask, mat > 0, True).all(axis=1)
    ok &= abs(np.where(mask,mat,0).sum(axis=1) - d.Duration.to_numpy()) <= .005
    d['typical'] = np.nanmedian(np.where(mask,mat,np.nan),axis=1)
    d = d[ok].copy()
    d['group'] = d.Tag.str[:-1]
    d['now'] = d['future'] = np.nan
    with Path(__file__).with_name('inputs19.csv').open() as f:
        files = {'sw'+r['filename'][5:9]:r for r in csv.DictReader(f)
                 if r['filename'].endswith('.mat')}
    diffs = []
    for tag, part in d.groupby('Tag'):
        row = files[tag]
        path = folder / row['filename']
        verify(path,row)
        dat = loadmat(path, squeeze_me=True, variable_names=['head','pitch','p','fs'])
        fs = float(dat['fs'])
        assert fs in (10,12.5)
        for i, t in zip(part.index, part.TsTo):
            tick = int(10 * Decimal(str(t)))
            idx = np.floor((tick - np.array([60,10])) * fs/10).astype(int)
            assert idx[0] >= 0
            before, after = dat['head'][idx]
            diffs.append(angular_gap(np.rad2deg(after-before) - d.at[i,'heading_change_deg']))
            d.at[i,'now'] = pose(dat,t,-1,1)
            if t + 25 < RELEASE.get(tag,np.inf):
                d.at[i,'future'] = pose(dat,t,20,25)
    info.update(eligible_before_pose=len(d), max_turn_check_error_deg=max(diffs))
    assert np.isfinite(diffs).all() and max(diffs) < .000006
    d = d[d['now'].notna()].copy()
    info['pose_ok'] = len(d)
    d = at_least_five(d)
    assert d.IDN.notna().all()
    return d, info


def linked_dates(d, labels):
    # Connected components in the bipartite graph of wearers and dates.
    component = np.arange(len(labels))
    for _, part in d.groupby('IDN'):
        ids = np.unique(component[np.isin(labels, part.group)])
        component[np.isin(component, ids)] = min(ids)
    return np.unique(component, return_inverse=True)[1]


def run(d, mode='main'):
    future = mode == 'future'
    labels, g = np.unique(d.group,return_inverse=True)
    tag = d.Tag.to_numpy()
    ids = d.IDN.to_numpy()
    onset = d['now'].to_numpy()
    target = d['future'].to_numpy() if future else onset
    assert np.isfinite(target).all()
    count = np.log(d.nClicks.to_numpy())
    base = np.column_stack([d.depth_m/100,d.vertical_ms,d.pitch_deg,d.roll_abs_deg,count])
    if future:
        base = np.column_stack([base,np.cos(onset),np.sin(onset)])

    def timing(a,b):
        return np.column_stack([a,b,a*a,b*b,a*b])
    rhythm = timing(np.log(d.ICI1),np.log(d.typical))
    full = np.column_stack([base,rhythm])
    assert np.isfinite(full).all()
    zero = np.ones((1,len(labels)),dtype=complex)
    def score(x, rotations=zero):
        return scores(x,target,g,tag,rotations,wearer=ids)
    def compare(r):
        first = score(base,r)
        augmented = score(full,r)
        gain = (first-augmented).mean(axis=1)
        return first[0], augmented[0], gain

    def randrot(n):
        a = np.random.default_rng(191224).uniform(0, TAU, (4999,n))
        return np.exp(1j*np.vstack([np.zeros(n),a]))
    r = randrot(len(labels)) if mode == 'main' else zero
    before, after, gain = compare(r)
    res = dict(dates=labels.tolist(), n=len(d), n_labels=d.IDN.nunique(),
               n_tags=d.Tag.nunique(), n_by_tag=d.Tag.value_counts().to_dict(),
               base_deg=before.mean(), full_deg=after.mean(), gain_deg=gain[0],
               wins=int((after < before).sum()), by_date_base=before.tolist(),
               by_date_full=after.tolist(), by_date_gain=(before-after).tolist())
    if not future:
        res['sound_only_deg'] = score(np.column_stack([count,rhythm])).mean()
    if mode == 'main':
        links = linked_dates(d,labels)
        n_links = int(links.max()+1)
        gain_linked = compare(randrot(n_links)[:,links])[2]
        synth = timing(-1.5 + .25*np.cos(onset), -1.5 + .25*np.sin(onset))
        res.update(rotation=tail(gain), wearer_clusters=n_links, linked=tail(gain_linked),
                   planted_full_deg=score(np.column_stack([base,synth])).mean())
    if future:
        err = angular_gap(np.rad2deg(target-onset))
        persistence = [np.mean([err[tag==t].mean() for t in np.unique(tag[g==k])])
                       for k in range(len(labels))]
        res.update(hold_deg=np.mean(persistence), by_date_hold=persistence)
    return res


if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path('data')
    d, info = audit(folder)
    out = dict(flow=info,onset=run(d),
               sensitivity=run(d[~d.Tag.isin(['sw103a','sw133a'])], 'sensitivity'),
               future=run(at_least_five(d.dropna(subset=['future'])), 'future'))
    print(json.dumps(out, indent=2, allow_nan=False, sort_keys=True))
