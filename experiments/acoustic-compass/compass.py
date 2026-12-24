"""Whales2Human #19. See PLAN.md. No raw tracks or call data in the output."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
from pygeomag import GeoMag

TAG_HASH = '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d'
AP_HASH = 'b4a7cafca01441e3fb6c84789d5505830d75c392d73042140aba12d213a7765f'
TAU = np.pi * 2


def checked_csv(path, expected):
    data = Path(path).read_bytes()
    if data[:2] == b'\x1f\x8b':
        data = gzip.decompress(data)
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'Unexpected file digest for {path}')
    return pd.read_csv(io.BytesIO(data))


def angular_gap(degrees):
    return abs((degrees + 180) % 360 - 180)


def field_model():
    model = GeoMag(coefficients_file='wmm/WMM_2015v2.COF')
    # WMM2015v2 test values from NOAA, D at sea level, 2017.5
    for lat, lon, expected in ((80, 0, -2.59), (0, 120, .37), (-80, 240, 69.59)):
        d = model.calculate(glat=lat, glon=lon, alt=0, time=2017.5).d
        assert abs(d - expected) < .0051
    return model


def sample(path):
    frame = checked_csv(path, TAG_HASH).sort_values(['ind', 'sfromtot'], kind='stable')
    frame['ts'] = pd.to_datetime(frame.GMTtime)
    flat = {}
    for tag, a in frame.groupby('ind'):
        delta = angular_gap(np.diff(a.heading_whale.dropna().to_numpy()))
        flat[tag] = float((delta < .01).mean())

    fields = ['Lat_whale', 'Lon_whale', 'heading_whale', 'depth_first',
              'pitch_first', 'vspeed_mean', 'ICI_first', 'ICI_med', 'duration']
    d = frame[(frame.ts.dt.year == 2017) & (frame.ind.map(flat) <= .5)
              & (frame.ExposureType == 'BP') & (frame.label == 'RC')
              & frame.state.isin([2, 3, 4]) & (frame.duration > 0)
              & (frame.ClickN > 5) & (frame.ClickN / frame.duration <= 5)
              & (frame.ICI_med > 0) & (frame.ICI_first > 0)
              & (abs(frame.pitch_first) < np.pi / 4)
              & np.isfinite(frame[fields]).all(axis=1)].copy().reset_index(drop=True)
    d['group'] = d.ind.str[:-1]
    d['slot'] = d.ts.dt.floor('3h')
    assert (len(d), d.ind.nunique(), d.group.nunique()) == (2186, 7, 5)
    assert d.groupby('slot').group.nunique().max() == 1
    model = field_model()
    yr = 2017 + (d.ts - pd.Timestamp('2017-01-01')) / pd.Timedelta(days=365)
    d['dec'] = [model.calculate(glat=lat, glon=lon, alt=0, time=y).d
                for lat, lon, y in zip(d.Lat_whale, d.Lon_whale, yr)]
    info = dict(rows=len(frame), qualifying=len(d), n_focal=int(d.Focal.sum()),
                UTC_dates=int(d.ts.dt.date.nunique()), tag_n=d.ind.value_counts().to_dict(),
                fraction_changes_under_0_01deg=flat, group_n=d.group.value_counts().to_dict(),
                declination_deg=[d.dec.min(), d.dec.mean(), d.dec.max()],
                max_within_tag_range_deg=d.groupby('ind').dec.agg(np.ptp).max())
    return d, info


def scores(x, theta, group, tags, rotations, wearer=None):
    """Fold-specific MAEs. A linear fit to unit vectors is linear in each
    group's complex rotation, so compute the contributions only once.
    Row zero is always the observed orientation. One column per held-out group.
    """
    g = rotations.shape[1]
    unit = np.exp(1j * theta)
    contributions = unit[:, None] * np.eye(g)[group]
    out = np.empty((len(rotations), g))
    for k in range(g):
        tr, te = group != k, group == k
        if wearer is not None:
            tr &= ~np.isin(wearer, np.unique(wearer[te]))
            assert not set(wearer[tr]) & set(wearer[te])
        mean, sd = x[tr].mean(axis=0), x[tr].std(axis=0)
        z = (x - mean) / np.where(sd > 1e-12, sd, 1)
        w = np.linalg.solve(z[tr].T @ z[tr] + 10 * np.eye(x.shape[1]),
                            z[tr].T @ contributions[tr])
        pred = z[te] @ w + contributions[tr].mean(axis=0)
        assert np.all(pred[:, k] == 0)
        # Compare rotated fitted vectors to the held-out rotated targets.
        rel = pred * unit[te].conj()[:, None]
        wt = np.zeros(te.sum())
        for tag in np.unique(tags[te]):
            mask = tags[te] == tag
            wt[mask] = 1 / mask.sum()
        wt /= wt.sum()
        for start in range(0, len(rotations), 256):
            cur = slice(start, start + 256)
            r = rotations[cur]
            angles = np.angle((r * r[:, [k]].conj()) @ rel.T, deg=True)
            out[cur, k] = abs(angles) @ wt
    return out


def axial(theta, group, tags, shift):
    """Distance to the nearer end of a proposed travel axis."""
    cols = []
    for k in range(shift.shape[1]):
        means = []
        for tag in np.unique(tags[group == k]):
            a = theta[tags == tag][None, :] + shift[:, [k]]
            means.append(np.degrees(abs((a + np.pi/2) % np.pi - np.pi/2)).mean(axis=1))
        cols.append(np.mean(means, axis=0))
    return np.stack(cols, axis=1)


def tail(values, sign=1):
    count = int((sign * values[1:] >= sign * values[0]).sum())
    return dict(extreme=count, references=len(values)-1, p=(1+count)/len(values),
                reference_025_50_975=np.quantile(values[1:], [.025,.5,.975]).tolist())


def evaluate(d):
    labels, group = np.unique(d.group, return_inverse=True)
    tags = d.ind.to_numpy()
    geo = np.deg2rad(d.heading_whale.to_numpy())
    mag = geo - np.deg2rad(d.dec.to_numpy())
    depth = d.depth_first / 1000
    base = np.column_stack([depth, depth**2, d.pitch_first, d.vspeed_mean,
                            d.state == 2, d.state == 4, np.log(d.duration)])
    a, b = np.log(d.ICI_first), np.log(d.ICI_med)
    rhythm = np.column_stack([a, b, a*a, b*b, a*b])
    shift = np.vstack([np.zeros(len(labels)),
                       np.random.default_rng(191223).uniform(0, TAU, (4999, len(labels)))])
    rot = np.exp(1j * shift)

    def test(target, xbase, timing, n=1):
        def score(features):
            return scores(features, target, group, tags, rot[:n])
        first = score(xbase)
        both = score(np.column_stack([xbase, timing]))
        gain = (first - both).mean(axis=1)
        result = dict(base_deg=first[0].mean(), full_deg=both[0].mean(),
                      gain_deg=gain[0], wins=int((first[0] > both[0]).sum()),
                      by_group_base=first[0].tolist(), by_group_full=both[0].tolist(),
                      by_group_gain=(first[0]-both[0]).tolist())
        if n > 1:
            result['rotation'] = tail(gain)
        return result

    # End-to-end positive control: artificial inter-click intervals are
    # exp(-0.7 + 0.25 cos theta) and exp(-0.7 + 0.25 sin theta).
    u, v = -.7 + .25*np.cos(mag), -.7 + .25*np.sin(mag)
    artificial = test(mag, base, np.column_stack([u, v, u*u, v*v, u*v]))
    assert artificial['full_deg'] < 10
    primary = test(mag, base, rhythm, len(rot))
    geographic = test(geo, base, rhythm)
    only = scores(rhythm, mag, group, tags, rot[:1])[0]
    first = test(mag, base[:, [0,1,2,4,5]], rhythm[:, [0,2]])
    ax = axial(mag, group, tags, shift)
    axgeo = axial(geo, group, tags, shift[:1])
    return dict(group_order=labels.tolist(), planted=artificial, magnetic=primary,
                geographic=geographic, rhythm_only_deg=only.mean(),
                rhythm_only_by_group=only.tolist(), first_only=first,
                geographic_minus_magnetic_full_deg=geographic['full_deg']-primary['full_deg'],
                axis=dict(magnetic=ax[0].mean(), geographic=axgeo[0].mean(),
                          by_group=ax[0].tolist(), rotation=tail(ax.mean(axis=1), -1)))


def turn_pairs(d):
    # sfromtot is tag time in seconds. Restrict candidate pairs to one UTC slot.
    rows = []
    for _, part in d.groupby(['ind', 'slot']):
        t = part.sfromtot.to_numpy()
        assert np.all(np.diff(t) >= 0)
        for i, t0 in enumerate(t):
            delta = t - t0
            ok = np.flatnonzero((delta >= 120) & (delta <= 360))
            if len(ok):
                j = ok[np.argmin(abs(delta[ok]-240))]
                rows.append((part.index[i], part.index[j], delta[j]))
    lead, follow, seconds = zip(*rows)
    a = d.loc[list(lead)].copy()
    a['elapsed'] = seconds
    a['turn'] = angular_gap(d.loc[list(follow)].heading_whale.to_numpy()
                            - a.heading_whale.to_numpy())
    return a


def disturbance(d, path):
    ap = checked_csv(path, AP_HASH)
    idx = pd.DatetimeIndex(pd.to_datetime(ap.date))
    assert np.all(np.diff(idx) == pd.Timedelta(days=1))
    vals = ap[[f'ap{i}' for i in range(1,9)]].to_numpy().ravel()
    series = pd.Series(vals, index=pd.date_range(idx[0], periods=len(vals), freq='3h'))
    a = turn_pairs(d)
    x = np.column_stack([pd.get_dummies(a.ind, dtype=float), a.elapsed,
                         a.depth_first, a.pitch_first, a.vspeed_mean,
                         a.state == 2, a.state == 4])
    a['resid'] = a.turn - x @ np.linalg.lstsq(x, a.turn, rcond=None)[0]
    b = a.groupby(['group','slot']).agg(n=('turn','size'), angle=('turn','mean'),
                                        resid=('resid','mean')).reset_index()
    b = b[b.n >= 5].copy()
    offsets = np.r_[0, np.arange(-90,0), np.arange(1,91)]
    matrix = np.column_stack([series.loc[b.slot + pd.Timedelta(days=int(x))].to_numpy()
                              for x in offsets])
    assert np.all(matrix >= 0)
    b['ap'] = matrix[:,0]
    g = b.group.to_numpy()
    def corr(y, keep):
        z = np.column_stack([y, np.log1p(matrix)])[keep]
        for group in np.unique(g[keep]):
            sel = g[keep] == group
            z[sel] -= z[sel].mean(axis=0)
        z /= np.linalg.norm(z, axis=0)
        return z[:,0] @ z[:,1:]
    all_rows = np.ones(len(g), dtype=bool)
    coef = corr(b.resid, all_rows)
    unadj = corr(b.angle, all_rows)
    loo = {k: corr(b.resid, g != k)[0] for k in sorted(set(g))}
    return dict(pairs_initial=len(a), pairs_included=int(b.n.sum()), slots=len(b),
                slots_by_group=b.group.value_counts().to_dict(),
                ap_min_max=[int(b.ap.min()), int(b.ap.max())],
                n_ap_ge30=int((b.ap >= 30).sum()), r=coef[0], shifted=tail(coef),
                raw_r=unadj[0], raw_shifted=tail(unadj), leave_group_out_r=loo)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trains')
    parser.add_argument('ap')
    args = parser.parse_args()
    d, info = sample(args.trains)
    result = dict(sample=info, course=evaluate(d), disturbance=disturbance(d, args.ap))
    print(json.dumps(result, indent=2, allow_nan=False, sort_keys=True))


if __name__ == '__main__':
    main()
