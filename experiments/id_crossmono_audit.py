"""Diagnostic direction checks. No change to the original error labels."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_crossmono as raw
import id_crossmono_repeat as repeat

FS = 16000


def direction(times, band, env):
    times = np.unique(times)
    locations = np.rint(times*FS).astype(int)[:, None]+np.arange(-64, 64)
    assert locations.min() >= 0 and locations.max() < len(band)
    result = al.compute_tdoa_batch(band[locations], env[locations], fs=FS)
    tau = result['tau_phat']
    ok = [result['env_r'].min(1) >= .70, result['wav_r'].min(1) >= .45,
          abs(tau).max(1) <= .55, abs(tau-result['tau_wav']).max(1) <= .080,
          result['clos_phat'] <= .030]
    good = np.logical_and.reduce(ok)
    valid = [dict(t_s=t, min_snr_db=None, tau_phat=d) for t,d in zip(times[good], tau[good])]
    vectors = {r['t_s']:r['u'] for r in al.invert_3d_phys_clicks(valid, 1494.2, .4931)}
    counts = np.cumprod(np.stack(ok), axis=0).sum(axis=0)
    return vectors, dict(zip(times, counts))


def audit(src, study, tracks, folder, audio):
    with (study/'id-relink.csv').open() as f:
        selected = [r for r in csv.DictReader(f) if r['state']=='intact' and r['sample']=='transfer']
    stats = defaultdict(Counter)
    with (src/'id-twoarrays.csv').open() as f:
        for record in csv.DictReader(f):
            stamp = record['first'].split('.')[1]
            rows = [r for r in selected if r['file']==stamp]
            if not rows:
                continue
            with np.load(tracks/(Path(record['first']).stem+'.npz')) as file:
                x, a = file['times'], file['labels']
            offset = int(record['offset'])-51
            with np.load(folder/(stamp+'.npz')) as file:
                stream = file['ch2']-offset
            with np.load(tracks/(Path(record['second']).stem+'.npz')) as file:
                z, b = file['times'], file['labels']
            check, times = [], []
            for r in rows:
                j, ka, kb = [int(r[k]) for k in ('window', 'a', 'b')]
                q = [raw.cut(x[a==ka], j, lo, hi) for lo, hi in [(2,7),(11.02,16)]]
                pools = [raw.cut(stream, j, lo, hi) for lo, hi in [(0,10),(9.01,19)]]
                picks = repeat.search(q, pools, 'median')
                if not len(picks):
                    continue
                start = offset+20*j
                mask = (z >= start) & (z < start+10)
                early = {k:z[mask & (b==k)] for k in np.unique(b[mask])}
                times.extend(z[mask])
                target = raw.cut(z[b==kb]-offset, j, 9.01, 19)
                for t in picks:
                    d = abs(target-t).min()
                    tag = 'hit' if d <= .001+raw.EPS else 'miss'
                    stats[tag]['near5'] += int(d <= .005+raw.EPS)
                    for suffix, shift in [('',0), ('-delayed',.05)]:
                        mark = t+start+shift
                        check.append((mark, tag+suffix, early, kb))
                        times.append(mark)
            if not check:
                continue
            sound = al.load_flac_4ch(audio/record['second'], record['second_sha256'])
            band, env = al.preprocess_bandpass_env(sound)
            vectors, stage = direction(times, band, env)
            del sound, band, env
            for mark, tag, early, kb in check:
                c = stats[tag]
                c['n'] += 1
                for i, key in enumerate(('env','wave','lag','consistent','closure'), 1):
                    c[key] += int(stage[mark] >= i)
                if mark not in vectors:
                    continue
                c['direction'] += 1
                refs = {}
                for k, members in early.items():
                    vs = [vectors[t] for t in members if t in vectors]
                    if len(vs) >= 3:
                        mean = np.mean(vs, axis=0)
                        norm = np.linalg.norm(mean)
                        if norm >= .95:
                            refs[k] = mean/norm
                c['has_reference'] += int(kb in refs)
                same = {k for k,v in refs.items() if al.ang_dist_deg(v, vectors[mark]) <= 6.5}
                c['compatible'] += int(kb in same)
                c['other'] += int(bool(same-{kb}))
                c['both'] += int(kb in same and len(same)>1)
    for tag in sorted(stats):
        print(tag, dict(stats[tag]))
    assert (stats['hit']['n'], stats['miss']['n']) == (277,40)


if __name__ == '__main__':
    sys.path.insert(1, str(Path(sys.argv[1]).resolve()))
    import adeon_listener as al
    audit(*map(Path,sys.argv[1:]))
