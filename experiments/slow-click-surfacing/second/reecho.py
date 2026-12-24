"""Independent step 9 (echoes) of plan-v2.md, with its section "Wording added on 23 December 2026".

python3 -I reecho.py TABLES_FOLDER [DATES_FILE|-] [ECHOES.csv] [key=value ...]
Finds the cases with recount.py, reads about 3 minutes of public sound per case and compares echoes.
"""
import sys, os, csv, math, subprocess
from multiprocessing import Pool
from multiprocessing.pool import ThreadPool
import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import median_filter, maximum_filter1d, uniform_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import recount as R

FS, HDR, BPS, STEP = 16000, 332, 48000, 32          # 32 samples = 2 ms
SOS = dict(w=butter(4, (1500, 7800), 'bandpass', fs=FS, output='sos'), l=butter(4, (1200, 3400), 'bandpass', fs=FS, output='sos'))
P = dict(chain='window',   # step 3 run afresh on the pulses from 150 s before to 1 s after the stop | 'any' (also chains that are no hunting train)
         align='sample',   # lined up at the sample of largest energy | 'step' (at the largest 2 ms point)
         midnight=200.0)   # s from the stop to either end of the day

def fetch(date, a, b):
    url = f'https://pacific-sound-16khz.s3.amazonaws.com/{date[:4]}/{date[4:6]}/MARS-{date}T000000Z-16kHz.wav'
    raw = subprocess.run(['curl', '-sf', '--retry', '5', '-r', f'{HDR+int(a)*BPS}-{HDR+int(b)*BPS-1}', url], capture_output=True, check=True).stdout
    if len(raw) != int(b-a)*BPS: raise IOError(f'{date}: {len(raw)} bytes instead of {int(b-a)*BPS}')
    q = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
    x = q[:, 0] | q[:, 1] << 8 | q[:, 2] << 16
    return np.where(x >= 1 << 23, x-(1 << 24), x)/2.0**23

def energy_floor(x, kind):
    """energy (6 ms) and its floor (running median over 5 s of every tenth ms), step 1"""
    y = sosfiltfilt(SOS[kind], x); e = np.maximum(uniform_filter1d(y*y, 96, mode='nearest'), 0); s = e[::160]
    return e, np.interp(np.arange(len(e)), np.arange(len(s))*160, median_filter(s, 501, mode='nearest'))

def curve(e, fl, clicks, align):
    """mean level over the clicks, 2 ms steps from -200 to 800 ms, without its running median over 122 ms"""
    lv = np.clip(10*np.log10(np.maximum(e, 1e-30)/np.maximum(fl, 1e-30)), 0, 25); out = []
    k = np.arange(-100, 401)*STEP
    for t in clicks:
        if align == 'step':
            c = int(round(t*FS/STEP)); c = (c-5+int(np.argmax(e[(c-5)*STEP:(c+6)*STEP:STEP])))*STEP
        else:
            c = int(round(t*FS)); c = c-160+int(np.argmax(e[c-160:c+161]))
        out.append(lv[c+k])
    m = np.mean(out, 0); return m-median_filter(m, 61, mode='nearest')

def echoes(r):
    """(delay ms, height dB), strongest first"""
    d = np.arange(-100, 401)*2; w = (d >= 30) & (d <= 600)
    lim = max(.5, 6*1.4826*np.median(np.abs(r[w]-np.median(r[w]))))
    ok = w & (r == maximum_filter1d(r, 17)) & (r >= lim)
    return sorted(((int(a), float(b)) for a, b in zip(d[ok], r[ok])), key=lambda z: -z[1])

def hunting_clicks(folder, date, sod, any_chain):
    """last 60 s of the hunting chain with the latest end, seconds of the day"""
    W = [R.read(folder, f'{date}_{h:02d}', 'w') for h in range(int((sod-150)//3600), int((sod+1)//3600)+1)]
    W = np.concatenate([w for w in W if w is not None]); W = W[(W[:, 0] >= sod-150) & (W[:, 0] <= sod+1)]
    T, L, S = (W[:, c].tolist() for c in (0, 1, 3)); C = [i for i in R.chains(T, L, S) if any_chain or R.train_level(T, L, i) is not None]
    if not C: return []
    best = max(C, key=lambda i: T[i[-1]]); return [T[q] for q in best if T[q] >= T[best[-1]]-60]

def one(a):
    folder, c = a; day = c['stop']//86400*86400; sod = c['stop']-day; r = dict(date=c['date'], stop=R.utc(c['stop']), n=0, h=[], s=[])
    if sod < P['midnight'] or sod > 86400-P['midnight']: return None
    hc = hunting_clicks(folder, c['date'], sod, P['chain'] == 'any'); sc = [t-day for t in c['run']]
    if not hc: return r
    t0, t1 = max(0, math.floor(min(hc+sc)-5)), min(86400, math.ceil(max(sc)+5)); x = fetch(c['date'], t0, t1)
    r.update(n=len(hc), h=echoes(curve(*energy_floor(x, 'w'), [t-t0 for t in hc], P['align'])),
             s=echoes(curve(*energy_floor(x, 'l'), [t-t0 for t in sc], P['align'])))
    return r

def hit(s, h): return any(abs(s[0][0]-x[0]) <= 20 for x in h[:3])

def score(rows, n=20000, seed=1):
    ok = [r for r in rows if r['h'] and r['s']]
    if not ok: return 'no case with echoes in both'
    days = sorted({r['date'] for r in ok}); D = len(days); by = [[i for i, r in enumerate(ok) if r['date'] == d] for d in days]
    M = np.array([[hit(a['s'], b['h']) for b in ok] for a in ok], float)
    obs = float(np.mean([np.mean([M[i, i] for i in b]) for b in by])); out = f'echoes in both {len(ok)} on {D} dates, matches {int(np.trace(M))}, mean of dates {obs:.4f}'
    if D < 2: return out
    rng = np.random.default_rng(seed); tot = np.zeros(n)
    for k in range(D):
        other = rng.integers(0, D-1, n); other += other >= k; u = rng.random(n)      # one other date, then one case of it
        pick = np.array([by[o][int(v*len(by[o]))] for o, v in zip(other, u)]); tot += M[by[k]].mean(0)[pick]/D
    return out+f', other dates {tot.mean():.4f}, p {(int((tot >= obs-1e-12).sum())+1)/(n+1):.5f}'

def main():
    pos = [a for a in sys.argv[1:] if '=' not in a]+[None, None]
    for a in sys.argv[1:]:
        if '=' in a: k, v = a.split('='); P[k] = type(P[k])(v)
    with Pool(max(1, min(8, (os.cpu_count() or 4)-2))) as pool: cases = R.run(pos[0], pos[1], pool)[3]
    near = [c for c in cases if c['run'][0]-c['stop'] <= 90]
    with ThreadPool(4) as tp: rows = [r for r in tp.map(one, [(pos[0], c) for c in near]) if r]
    print(f"{len(cases)} cases, first slow click within 90 s {len(near)}, away from midnight {len(rows)} on {len({r['date'] for r in rows})} dates")
    print(score(rows)); f = lambda q, k: ' '.join(f'{a}ms/{b:.1f}dB' for a, b in q[:k]) or 'none'; out = []
    for r in rows: out.append([r['stop'], r['n'], f(r['h'], 3), f(r['s'], 1), '' if not (r['h'] and r['s']) else int(hit(r['s'], r['h']))])
    for o in out: print(' | '.join(str(x) if x != '' else 'left out' for x in o))
    if pos[2]:
        with open(pos[2], 'w', newline='') as g: csv.writer(g).writerows([['stop_utc', 'hunt_clicks', 'hunting_echoes', 'slow_echo', 'match']]+out)

if __name__ == '__main__': main()
