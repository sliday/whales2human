#!/usr/bin/env python3
"""Second test, for callers close to the surface. Their echo comes less than 30 ms after the click, where scan.py does
not look, or scan.py finds a later one that has touched the seabed first.

Takes the calls in bouts that scan.py did not list, fetches the sound around each of them and applies the five checks of
beat.py. Then it looks for a moving echo in the next minute: the level after every loud click in bins of 1 ms from 8 to
200 ms, less all that stands still (echo off the seabed, tail of the click), added up along lines of 0.3 ms/s and more.
Prints counts only, never which way a caller went.

    KEEP=sound python3 surface.py SCAN_DIRECTORY LEFT_OUT_LIST surface.csv
    python3 surface.py planted SCAN_DIRECTORY DIRECTORY_WITH_SAVED_SOUND calls.csv,calls_weak.csv
"""
import collections, csv, glob, json, os, sys
from multiprocessing import Pool
import numpy as np, soundfile as sf
from numba import njit
import beat as b, scan as m, score as count

LOW, HIGH, BINS, CAP = 8, 200, 215, 15.0              # ms, ms, bins of 1 ms, dB
SPEEDS = np.round(np.arange(-2.5, 2.501, .1), 2)      # ms of delay per s
DOWN, UP = SPEEDS >= .3 - 1e-9, SPEEDS <= -.3 + 1e-9
OWN = 2.0                                             # the call's own clicks must show the echo where the line begins
KEEP = os.environ.get("KEEP")                         # directory for the sound of calls that pass the checks, never published
FIELDS = ["recorder", "file", "at_s", "utc", "clicks", "opening_ms", "snr_db", "near", "beat", "clean", "low_db", "mid_db", "high_db", "song", "alone", "next_n", "next_to_s",
          "down_z", "down_v", "down_ms", "up_z", "up_v", "up_ms", "shuffled_down_z", "shuffled_up_z"]


def levels(e, noise, T, S, t, s):
    """dB over the noise by delay after each click T. Bins at another click as loud as this one are left out."""
    n = BINS * 10; P = np.full((len(T), BINS), np.nan)
    for q, u in enumerate(T):
        i = int(round(u * m.FS))
        if i + n >= len(e): continue
        P[q] = np.clip(10 * np.log10(e[i:i + n] / noise[i:i + n] + 1e-3).reshape(BINS, 10).max(1), 0, CAP)
        for a in np.flatnonzero((t > u + .02) & (t < u + BINS / 1e3 + .01) & (s >= S[q] - 1)): k = int((t[a] - u) * 1e3); P[q, max(0, k - 2):k + 15] = np.nan
    return P


@njit
def contrast(P):
    """Three bins less the bins 5 to 13 before and after."""
    n, k = P.shape; R = np.full((n, k), np.nan)
    for q in range(n):
        for j in range(LOW, HIGH):
            c = b = 0.; nc = nb = 0
            for i in range(j - 1, j + 2):
                if P[q, i] == P[q, i]: c += P[q, i]; nc += 1
            for i in range(max(6, j - 13), j - 4):
                if P[q, i] == P[q, i]: b += P[q, i]; nb += 1
            for i in range(j + 5, j + 14):
                if P[q, i] == P[q, i]: b += P[q, i]; nb += 1
            if nc >= 2 and nb >= 6: R[q, j] = c / nc - b / nb
    return R


@njit
def along(R, dt, V):
    """Sum along delay = d + v dt, over the root of the number of clicks and the spread of all values."""
    n, k = R.shape; S = np.full((len(V), k), np.nan); s2 = 0.; c = 0
    for q in range(n):
        for j in range(LOW, HIGH):
            if R[q, j] == R[q, j]: s2 += R[q, j] ** 2; c += 1
    sd = np.sqrt(s2 / max(c, 1))
    for a in range(len(V)):
        for j in range(LOW, HIGH):
            x = 0.; w = 0
            for q in range(n):
                i = j + int(np.floor(V[a] * dt[q] + .5))
                if LOW <= i < HIGH and R[q, i] == R[q, i]: x += R[q, i]; w += 1
            if w >= 5 and w >= .6 * n: S[a, j] = x / np.sqrt(w) / sd
    return S


def best(S, own, way):
    W = np.where((own >= OWN)[None], S[way], np.nan)
    if not np.isfinite(W).any(): return "", "", ""
    i, j = np.unravel_index(np.nanargmax(W), W.shape); return round(float(W[i, j]), 2), float(SPEEDS[way][i]), int(j)


def ears(y):
    """Clicks, their levels, the smoothed energy, the noise under it, and which clicks are the loudest within 30 ms."""
    t, s = m.clicks(y); e = m.smooth_energy(y, 6); hop = 2500; k = m.medians(e, hop, m.FS, 14); noise = np.maximum(np.interp(np.arange(len(e)), np.arange(len(k)) * hop, k), 1e-20)
    near = np.array([s[i] >= m.FOLLOW_DB and s[i] >= s[np.searchsorted(t, t[i] - .03):np.searchsorted(t, t[i] + .03)].max() for i in range(len(t))], bool)
    return t, s, e.astype("f8"), noise, near


def follow(t, s, e, noise, near, T, clock):
    """Best sinking and best rising line in the minute after the call T, and the same with the clicks in shuffled order."""
    uc = float(clock(T.mean())); U = clock(t); k = np.flatnonzero(near & (U - uc >= m.WINDOW[0]) & (U - uc <= m.WINDOW[1])); out = dict(next_n=len(k))
    if len(k) < 20: return out
    out["next_to_s"] = round(float(np.percentile(U[k] - uc, 90)), 1)
    if len(k) > m.MAX_FOLLOW: k = k[np.linspace(0, len(k) - 1, m.MAX_FOLLOW).astype(int)]
    R = contrast(levels(e, noise, t[k], s[k], t, s)); n = np.isfinite(R).sum(0); still = np.maximum(np.nan_to_num(np.nanmedian(np.where(n >= 5, R, 0), 0)), 0); R = R - still
    c = np.array([int(np.argmin(abs(t - u))) for u in T]); O = contrast(levels(e, noise, t[c], s[c], t, s)) - still; n = np.isfinite(O).sum(0)
    z = np.where(n >= 3, np.nansum(O, 0) / np.sqrt(np.maximum(n, 1)) / np.sqrt(np.nanmean(O ** 2)), np.nan); own = np.fmax(z, np.fmax(np.r_[np.nan, z[:-1]], np.r_[z[1:], np.nan]))
    dt = U[k] - uc; S = along(R, dt, SPEEDS); X = along(R[np.random.default_rng(1).permutation(len(R))], dt, SPEEDS)
    for name, way in (("down", DOWN), ("up", UP)):
        out[name + "_z"], out[name + "_v"], out[name + "_ms"] = best(S, own, way); out[f"shuffled_{name}_z"] = best(X, own, way)[0]
    return out


def checks(x, y, t, s, T):
    """The checks of beat.py, the quick ones first. Stops at the first that fails."""
    r = dict(beat=round(b.beat(t[s >= b.LOUD])[0], 3))
    if r["beat"] >= count.BEAT: return "beat", r
    a = max(0, int((T[0] - 3) * m.FS)); e = int((T[-1] + 3) * m.FS); u = T - a / m.FS; r["clean"] = round(b.clean(y[a:e], u), 3)
    if r["clean"] < count.CLEAN: return "clean", r
    r["low_db"] = round(b.low(x[a:e], y[a:e], u), 1)
    if r["low_db"] >= count.KNOCK: return "knock", r
    r["mid_db"], r["high_db"] = round(b.above(x[a:e], u, b.MID), 1), round(b.above(x[a:e], u, b.HIGH), 1)
    if r["high_db"] < count.HIGH or r["mid_db"] - r["high_db"] > count.FALL: return "high", r
    r["song"] = round(b.song(x, T[0]), 2)
    return ("song" if r["song"] >= count.SONG else ""), r


def piece(job):
    """One stretch of a recording that is fetched at once, and the calls in it."""
    dep, name, a, e, C = job; N = collections.Counter(); out = []; f = os.path.basename(name).split(".")[0]
    try:
        rec = m.Recording(name); x = rec.sound(a, e); y = m.sosfilt(m.BAND, x).astype("f4"); at0 = a / m.FS; tab = rec.table
        def clock(u):
            v = np.asarray(u) + at0
            if tab is None: return v
            k = np.clip(np.searchsorted(tab[:, 0], v, side="right") - 1, 0, len(tab) - 1); return tab[k, 1] + v - tab[k, 0]
        for c, near in C:
            i, j = int(max(0, c["at"] - at0 - m.REACH) * m.FS), int((c["at"] - at0 + sum(c["gaps"]) / 1e3 + m.REACH) * m.FS); X, Y = x[i:j], y[i:j]; t, s, *rest = ears(Y); c0 = c["at"] - at0 - i / m.FS
            T = c0 + np.r_[0, np.cumsum(c["gaps"])] / 1e3; T += t[np.argmin(abs(t - c0))] - c0; why, r = checks(X, Y, t, s, T); N[why or "passed"] += 1
            if why: continue
            out.append(dict(recorder=dep, file=f, at_s=c["at"], utc=c["utc"], clicks=len(c["gaps"]) + 1, opening_ms=round(sum(c["gaps"][:4]), 1), snr_db=c["snr"], near=near, **r, alone=others(t, s, rest[-1], T), **follow(t, s, *rest, T, lambda u: clock(np.asarray(u) + i / m.FS))))
            if KEEP: sf.write(os.path.join(KEEP, f"{f}_{c['at']:.2f}.flac"), X, m.FS, subtype="PCM_16")
    except Exception as error: N[f"unread: {error!r}"[:60]] += len(C)
    return N, out


def others(t, s, near, T):
    """Loud clicks at most 6 dB weaker than the call's own, in the 1.5 s before and after it. Two or fewer: it stands alone."""
    lev = np.median(s[[int(np.argmin(abs(t - u))) for u in T]]); k = near & (s >= lev - 6); return int((k & (t > T[0] - 1.5) & (t < T[0] - .03)).sum() + (k & (t < T[-1] + 1.5) & (t > T[-1] + .03)).sum())


def pool(scan, left_out):
    """Calls in bouts that scan.py did not list and that have 20 loud clicks in the next minute, in stretches of sound."""
    left = {q.split()[0] for q in open(left_out) if q.strip() and q[0] != "#"}; J = []; n = 0
    for dep in sorted(os.listdir(scan)):
        A = sorted(((c["utc"], j["file"], c) for f in glob.glob(os.path.join(scan, dep, "*.json")) for j in [json.load(open(f))] if os.path.basename(j["file"]).split(".")[0] not in left and dep not in left for c in j["calls"]), key=lambda q: q[:2])
        T = np.array([q[0] for q in A]); P = collections.defaultdict(list)
        for i, (u, name, c) in enumerate(A):
            near = int(np.searchsorted(T, u + 120, side="right") - np.searchsorted(T, u - 120)) - 1
            if near and max(c["echo"].get(w, {}).get("z", 0) for w in ("after", "before")) < 5 and c["echo"].get("after", {}).get("n", 0) >= 20: P[name, int(c["at"] // (m.BLOCK / m.FS))].append((c, near)); n += 1
        for (name, k), C in P.items():
            C.sort(key=lambda q: q[0]["at"]); lo, hi = k * m.BLOCK, (k + 1) * m.BLOCK; S = []
            for c, near in C:
                a, e = max(lo, int((c["at"] - m.REACH) * m.FS)), min(hi, int((c["at"] + sum(c["gaps"]) / 1e3 + m.REACH + 1) * m.FS))
                if S and a <= S[-1][1]: S[-1][1] = max(S[-1][1], e); S[-1][2].append((c, near))
                else: S.append([a, e, [(c, near)]])
            J += [(dep, name, a, e, c) for a, e, c in S]
    return J, n


def main(scan, left_out, table):
    J, n = pool(scan, left_out); print(n, "calls to look at in", len(J), "stretches of sound", flush=True); N = collections.Counter(); R = []
    with Pool(int(os.environ.get("PROCESSES", 4))) as p:
        for i, (a, r) in enumerate(p.imap_unordered(piece, J, chunksize=4)):
            N += a; R += r
            if i % 500 == 499: print(i + 1, dict(N), flush=True)
    with open(table, "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, restval="", lineterminator="\n"); w.writeheader(); w.writerows(sorted(R, key=lambda r: (r["recorder"], r["utc"])))
    print("all", dict(N))


# ---------------------------------------------------------------- how many made-up dives it finds
def planted(job):
    """The sound of a real call with one more echo: each click's own first 8.5 ms, turned over and fainter, on a made-up line."""
    path, c0, gaps, seed = job; x = sf.read(path, dtype="float32")[0]; g = np.random.default_rng(seed); t, s, *_, near = ears(m.sosfilt(m.BAND, x).astype("f4"))
    T = c0 + np.r_[0, np.cumsum(gaps)] / 1e3; T += t[np.argmin(abs(t - c0))] - c0; tc = T.mean(); d, v, db, way = g.uniform(10, 60), g.uniform(.35, 1.35), int(g.choice([-6, -10, -14, -18, -22])), int(g.choice([1, -1]))
    if way < 0: d, v = d + 57 * v + 8, -v
    X = x.copy()
    for i in np.unique(np.r_[[int(np.argmin(abs(t - u))) for u in T], np.flatnonzero(near & (t - tc >= -1) & (t - tc <= 62))]):
        a = int(round((t[i] - .0025) * m.FS)); w = x[a:a + 85]; k = a + int(round((d + v * max(t[i] - tc, 0)) * m.FS / 1e3))
        if len(w) == 85 and k + 85 < len(X): X[k:k + 85] -= (10 ** (db / 20) * (w - w.mean()) * np.hanning(85) ** .3).astype("f4")
    r = follow(*ears(m.sosfilt(m.BAND, X).astype("f4")), T, lambda u: np.asarray(u)); q = {k: count.num(str(r.get(k, ""))) for k in ("down_z", "up_z")}
    return db, way, sum(gaps[:4]) < 500, r["next_n"] >= 20 and r["next_to_s"] >= 20, (q["down_z"] >= 5.5 and q["down_z"] >= q["up_z"]) - (q["up_z"] >= 5.5 and q["up_z"] > q["down_z"])


def plant(scan, sound, tables):
    C = [r for f in tables.split(",") for r in csv.DictReader(open(f)) if r["beat"] and count.whale(r) and int(r["near"]) >= 1]; J = {}; W = []
    for r in C:
        if r["file"] not in J: J[r["file"]] = json.load(open(glob.glob(os.path.join(scan, "*", r["file"] + ".json"))[0]))["calls"]
        at = float(r["at_s"]); g = min(J[r["file"]], key=lambda c: abs(c["at"] - at))["gaps"]; W += [(os.path.join(sound, f"{r['file']}_{at:.2f}.flac"), min(m.REACH, at % (m.BLOCK / m.FS)), g, len(W) + k) for k in range(12)]
    with Pool(int(os.environ.get("PROCESSES", 4))) as p: R = [r for r in p.map(planted, W, chunksize=8) if r[3]]
    print(len(R), "calls with a made-up echo in the sound of", len(C), "real ones\necho against click   made to sink: read as sinking, rising      made to rise: read as sinking, rising")
    for fast in (True, False):
        for db in (-6, -10, -14, -18, -22):
            q = [[r[4] for r in R if r[0] == db and r[1] == way and r[2] == fast] for way in (1, -1)]; print(f"{'fast  ' if fast else 'slower'} {db:4d} dB" + "".join(f"      n {len(k):3d}   {sum(z > 0 for z in k) / len(k):4.0%} {sum(z < 0 for z in k) / len(k):4.0%}" for k in q))


if __name__ == "__main__":
    import warnings; warnings.simplefilter("ignore"); m.warm()
    plant(*sys.argv[2:5]) if sys.argv[1] == "planted" else main(*sys.argv[1:4])
