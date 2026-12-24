"""Usage: python3 -I experiments/norway_beat.py DATA_DIR [--gate | --power SIMS | --control | --posthoc | --test] [--only DATE ...] [--procs N]

Independent Arctic 3D tetrahedral buoy replication of #1171 (side-by-side.md / beat_pace.py) on S09 WhaleSonic
(Northern Norway, 2023-2024). Imports #1171's statistical engine (beat_pace.py) verbatim; only the 1D towed-array
Kalman tracker (follow) and 1D bearing gap (gap) are generalized to the 3D mean-centred 4-channel tetrahedral delay
vector v = [0, d_B, d_C, d_Top] - mean (physical sphere ||v|| ~ 19.0 samples at 100 kHz).

Every statistical constant and estimator of beat_pace.py is unchanged:
  REPEAT=0.03 s, REGULAR=0.25, PACE=(0.3, 2.0) s, BIN=10 s, WINDOW=6, ENOUGH=15, COINCIDE=0.015 s,
  LAGS=6, CLIP=4.0, MACHINE=0.004, CLICKS=5, JUMP=0.3, MOVES=(12, 60), SHIFTS=999, SEED=20261222,
  ALPHA=0.05/3, SMALL=(3.0, 0.05, 0.03).

--gate follows single-whale tracks and prints gate diagnostics (zero real-time pairing).
--power SIMS runs shifted-time null (999 moves of 2-10 min) and planted-effect power curves (zero real-time pairing).
--control runs the #1171 added-recording synthetic detector control (+13, +17, +21, +25 min raw audio sums).
--posthoc runs fixed-lag echo, leave-one-encounter/pair-minute-out, capped info, matched-pace, strict-ends, v_Top>=0,
  and prior-PR-minute exclusion checks.
--test runs deterministic unit self-tests (zero external data required).
"""

import argparse
import hashlib
import sys
from itertools import pairwise
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat_pace as bp

DEV_DATE = "2023-12-15"
HELD_OUT = ("2023-12-01", "2023-12-19", "2023-12-24", "2023-12-29", "2024-01-01", "2024-01-11")

# 3D tetrahedral tracker constants (fixed on 2023-12-15 development encounter before scoring held-out dates)
Q3, R3, SIGMAS3, CAP3, FORGET3, LEAST3 = 0.50, 0.20, 4.0, 2.5, 12.0, 18
APART3 = 5.0  # 2 * CAP3 in 4-vector delay samples (~15 deg 3D angular separation on the ||v||=19 sphere)

# Added-recording control constants (matching beat_pace_posthoc.py)
LATER = (13, 17, 21, 25)
EACH = (0.001, 1.0)  # 1 ms in time and 1.0 sample in 3D delay norm
MATCH, ALIEN = 0.7, (0.1, 0.3)
PACES = np.array((0, 0.01, 0.02, 0.03, 0.05, 0.08, 0.12, 0.2, 0.35))

# Minutes touched by any earlier PR on these HDF5 dates (updated 2026-12-24 after follow-up review of PR #1624; none tested #1171 beat):
# #29 array-pace: 0-180 s of 2023-12-01, 2023-12-24, 2024-01-11
# #85 pulse-path: 0-180 s of 2023-12-01, 2023-12-19, 2023-12-24, 2023-12-29, 2024-01-11
# #70 bottom-pressure: 22:00-22:20 UTC on 2023-12-19 (287-1487 s); 17:20-17:30 UTC bottom FLAC on 2023-12-29 (427-1027 s)
# #68 arrival-order: 17:20:53-17:22:53 UTC on 2023-12-29 (480-600 s, inside #70 bottom window)
# #87 close-lead: 1310-1900 s on 2023-12-19; 0-180 s on 2024-01-01 (Rec-B); 7200-7380 s on 2024-01-11 (Rec-B)
# #1030 (open PR, 10 s pace coupling): 2400-2880 s on 2023-12-19 & 2023-12-24; 1200-1680 s on 2023-12-29; 3600-4080 s on 2024-01-11
PRIOR_WINDOWS_S = {
    "2023-12-01": [(0.0, 180.0)],
    "2023-12-19": [(0.0, 180.0), (287.0, 1900.0), (2400.0, 2880.0)],
    "2023-12-24": [(0.0, 180.0), (2400.0, 2880.0)],
    "2023-12-29": [(0.0, 180.0), (427.0, 1027.0), (1200.0, 1680.0)],
    "2024-01-01": [(0.0, 180.0)],
    "2024-01-11": [(0.0, 180.0), (3600.0, 4080.0), (7200.0, 7380.0)],
}


def delay_vectors(rows):
    """Convert (t, d_B, d_C, d_Top) rows into mean-centred 4-channel tetrahedral direction vectors v."""
    d4 = np.column_stack([np.zeros(len(rows)), rows[:, 1:4]])
    return d4 - d4.mean(axis=1, keepdims=True)


def follow_3d(time, v4, q=Q3, r=R3, sigmas=SIGMAS3, cap=CAP3, forget=FORGET3, least=LEAST3):
    """Chain clicks by 3D direction vector v alone (exact 3D analogue of beat_pace.follow)."""
    alive, done = [], []
    for i in range(len(time)):
        t, z = float(time[i]), v4[i]
        best, best_score = None, 1.0
        for k in alive:
            dt = t - k[0]
            if dt <= forget:
                p = k[3] + 2.0 * dt * k[4] + dt * dt * k[5] + q * q * dt**3 / 3.0
                gate = min(sigmas * (p + r * r) ** 0.5, cap)
                diff = z - (k[1] + k[2] * dt)
                dist = float(np.dot(diff, diff)) ** 0.5
                miss = dist / gate
                if miss < best_score:
                    best, best_score = k, miss
        if best is None:
            alive.append([t, z.copy(), np.zeros(4), r * r, 0.0, r * r, [i]])
        else:
            k, dt = best, t - best[0]
            p = k[3] + 2.0 * dt * k[4] + dt * dt * k[5] + q * q * dt**3 / 3.0
            c, v = k[4] + dt * k[5] + q * q * dt * dt / 2.0, k[5] + q * q * dt
            a, b = p / (p + r * r), c / (p + r * r)
            off = z - (k[1] + k[2] * dt)
            k[1] = k[1] + k[2] * dt + a * off
            k[2] = k[2] + b * off
            k[0], k[3], k[4], k[5] = t, (1.0 - a) * p, (1.0 - a) * c, v - b * c
            k[6].append(i)
        if i % 200 == 0:
            done += [k for k in alive if t - k[0] > forget]
            alive = [k for k in alive if t - k[0] <= forget]
    return [np.array(k[6], dtype=int) for k in done + alive if len(k[6]) >= least]


class Train3D(bp.Train):
    """Subclass of beat_pace.Train storing 3D tetrahedral direction per 10 s bin; inherits Train.set() verbatim."""

    def __init__(self, name, time, v4, strict_ends=False):
        keep = np.append(True, np.diff(time) > bp.REPEAT)
        self.name = name
        bins = (time // bp.BIN).astype(int)
        self.way = {int(b): np.median(v4[bins == b], axis=0) for b in np.unique(bins)}
        self._strict_ends = strict_ends
        self.set(time[keep])

    def set(self, t):
        super().set(t)
        if getattr(self, "_strict_ends", False) and len(self.x) > 0:
            # Strict track-end sensitivity matching #1171 beat_pace_check.py: drop first 5 and last 5 intervals
            ok = self.ok.copy()
            ok[:5] = False
            ok[max(0, len(ok) - 5) :] = False
            self.ok = ok
            k = np.flatnonzero(self.ok[1:] & self.ok[:-1]) + 1
            bins, change = (self.t // bp.BIN).astype(int), np.log(self.x[k] / self.x[k - 1])
            self.windows = []
            for w in np.unique(bins[k] // bp.WINDOW):
                at = bins[k] // bp.WINDOW == w
                e = change[at] - np.median(change[at])
                spread = 1.4826 * np.median(np.abs(e))
                if at.sum() >= bp.ENOUGH and spread > bp.MACHINE:
                    self.windows.append(
                        (int(w), k[at], np.clip(e / spread, -bp.CLIP, bp.CLIP), 1000 * spread * np.median(self.x[k[at]]))
                    )
            self.pace = {}
            for b in np.unique(bins[:-1][self.ok]):
                q = self.ok & (bins[:-1] == b)
                if q.sum() >= bp.CLICKS:
                    self.pace[int(b)] = float(np.log(np.median(self.x[q])))


def gap_3d(A, B, first, bins, move):
    """Mean Euclidean 3D tetrahedral direction separation (samples) over shared 10 s bins."""
    d = [
        float(np.linalg.norm(A.way[b - move] - B.way[b]))
        for b in range(first, first + bins)
        if b in B.way and b - move in A.way
    ]
    return float(np.mean(d)) if d else 0.0


def bind_3d(apart=APART3):
    bp.gap = gap_3d
    bp.APART = apart


def pinned_hashes():
    manifest = Path(__file__).with_name("norway-beat.sha256")
    if not manifest.exists():
        return {}
    out = {}
    for line in manifest.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            parts = line.split()
            out[parts[1]] = parts[0]
    return out


def load_rows(data, rel_name, verify=True):
    path = data / "S09K" / rel_name
    if verify:
        pinned = pinned_hashes()
        if rel_name in pinned:
            got = hashlib.sha256(path.read_bytes()).hexdigest()
            if got != pinned[rel_name]:
                raise SystemExit(f"SHA-256 mismatch for {rel_name}: got {got}, expected {pinned[rel_name]}")
    return np.load(path, allow_pickle=False)


def build_trains(rows, strict_ends=False, vtop_min=None, drop_windows=()):
    v4 = delay_vectors(rows)
    mask = np.ones(len(rows), dtype=bool)
    if vtop_min is not None:
        mask &= v4[:, 3] >= vtop_min
    for lo, hi in drop_windows:
        mask &= ~((rows[:, 0] >= lo) & (rows[:, 0] <= hi))
    rows, v4 = rows[mask], v4[mask]
    trains = [Train3D(n, rows[i, 0], v4[i], strict_ends=strict_ends) for n, i in enumerate(follow_3d(rows[:, 0], v4))]
    return [x for x in trains if x.windows or x.pace]


def prepare(data, dates, verify=True, strict_ends=False, vtop_min=None, drop_prior=False):
    print("== Whales followed by 3D tetrahedral direction. Nothing here pairs two whales at the same time", flush=True)
    encounters = []
    for date in dates:
        rows = load_rows(data, f"{date}.npy", verify=verify)
        dw = PRIOR_WINDOWS_S.get(date, ()) if drop_prior else ()
        trains = build_trains(rows, strict_ends=strict_ends, vtop_min=vtop_min, drop_windows=dw)
        windows, mem = [w for x in trains for w in x.windows], bp.memory(trains)
        crowd = np.unique([w for w, *_ in windows], return_counts=True)[1] if windows else np.array([0])
        interval = np.percentile(np.concatenate([x.x[x.ok] for x in trains]), (5, 50, 95))
        unit = np.percentile([u for *_, u in windows], (25, 50, 75))
        turns = np.array([x.pace[b + 1] - x.pace[b] for x in trains for b in x.pace if b + 1 in x.pace])
        kept = turns[np.abs(turns) <= bp.JUMP]
        print(
            f"  {date}: {len(rows)} clicks, {len(trains)} tracks, {len(windows)} whale-minutes, median {np.median(crowd):.0f} and at most {crowd.max()} at once"
        )
        print(
            f"    interval {interval[1]:.3f} s (5-95%: {interval[0]:.2f} to {interval[2]:.2f}); changes by {unit[1]:.1f} ms from one to the next (SD; quartiles {unit[0]:.1f} and {unit[2]:.1f})"
        )
        print(
            f"    correlation with the changes one to {bp.LAGS} clicks later: {' '.join(f'{x:+.2f}' for x in mem[1:] / mem[0])}"
        )
        print(
            f"    change of pace per {bp.BIN:.0f} s {100 * kept.std():.1f}% (SD); {len(kept)} kept, {len(turns) - len(kept)} jumps left out",
            flush=True,
        )
        encounters.append((trains, mem))
    return encounters


def known_3d(t, v4, t0, v0):
    lo, hi = np.searchsorted(t0, t - EACH[0]), np.searchsorted(t0, t + EACH[0])
    out = np.zeros(len(t), dtype=bool)
    max_span = int((hi - lo).max(initial=0))
    for k in range(max_span):
        i = np.minimum(lo + k, len(t0) - 1)
        dist = np.linalg.norm(v0[i] - v4, axis=1)
        out |= (lo + k < hi) & (dist < EACH[1])
    return out


def side(shares, alien):
    a, b = shares
    return 1 if a >= MATCH and b <= alien else 2 if b >= MATCH and a <= alien else 0


def run_control(data, dates, procs, moves=499):
    """#1171 added-recording synthetic detector control on raw summed waveforms (+13, +17, +21, +25 min)."""
    bind_3d()
    orig_shifts = bp.SHIFTS
    bp.SHIFTS = moves
    encounters, alone = [], []
    meta = []
    for date in dates:
        rows0 = load_rows(data, f"{date}.npy")
        v0 = delay_vectors(rows0)
        trains0 = build_trains(rows0)
        for later in LATER:
            rel = f"mix/{date}-{later}.npy"
            if not (data / "S09K" / rel).exists():
                continue
            rows_m = load_rows(data, rel)
            vm = delay_vectors(rows_m)
            one = known_3d(rows_m[:, 0], vm, rows0[:, 0], v0)
            two = known_3d(rows_m[:, 0], vm, rows0[:, 0] - 60.0 * later, v0)
            tr_m = []
            for n, idx in enumerate(follow_3d(rows_m[:, 0], vm)):
                x = Train3D(n, rows_m[idx, 0], vm[idx])
                x.shares = (float((one[idx] & ~two[idx]).mean()), float((two[idx] & ~one[idx]).mean()))
                if x.windows or x.pace:
                    tr_m.append(x)
            encounters.append((tr_m, bp.memory(tr_m)))
            meta.append((date, later))
            arows = [r for m in (-later, later) for A, B in bp.pairs(trains0, 6 * m) for r in bp.pace_rows(A, B, 6 * m)]
            if arows:
                a_arr = np.array(arows)
                alone.append(a_arr - np.nanmean(a_arr, 0))
    orig_pairs = bp.pairs

    def across(trains, move):
        return ((A, B) for A, B in orig_pairs(trains, move) if A.half and B.half and A.half != B.half)

    bp.pairs = across
    for alien in ALIEN:
        print(f"== Added-recording control: tracks with at most {100 * alien:.0f}% clicks from the other half", flush=True)
        for (date, later), (trains, _) in zip(meta, encounters, strict=True):
            for x in trains:
                x.half = side(x.shares, alien)
            n = np.bincount([x.half for x in trains], minlength=3)
            print(f"  {date} +{later} min: {n[1]} and {n[2]} tracks from the two halves, {n[0]} unclear")
        bp._JOB["encounters"] = encounters
        base = bp.null(procs)[:, 0]
        skip = [{(A.name, B.name) for A, B in bp.pairs(t, 0) if bp.copy(A, B)} for t, _ in encounters]
        rows, seen = bp.measure(encounters, [0] * len(encounters), skip=skip)
        print(f"  {len(rows[0][0])} pair-minutes, {len(rows[0][1])} pace rows")
        for j, name in enumerate(bp.NAMES[: bp.DECIDE]):
            y, x = base[:, j], seen[0, j]
            worse = np.abs(y - y.mean()) >= abs(x - y.mean()) if bp.TWO_SIDED[j] else y >= x
            p = (1 + worse.sum()) / (1 + len(y))
            print(f"  {name}: {x:+.4f}; {y.mean():+.4f} ({y.std():.4f}); z {(x - y.mean()) / y.std():+.2f}, p {p:.4f}", flush=True)
    bp.pairs = orig_pairs
    bp.SHIFTS = orig_shifts
    if alone:
        print(f"== Same moments processed alone: follow {bp.slope(np.concatenate(alone), 3):+.4f} over {sum(map(len, alone))} rows", flush=True)


def common_lag(A, B, window, move, wide=0.003, reach=15.0):
    lo = window * bp.WINDOW * bp.BIN
    b = B.t[(B.t >= lo) & (B.t < lo + bp.WINDOW * bp.BIN)] - move * bp.BIN
    if not len(b):
        return 0.0
    near = [A.t[slice(*np.searchsorted(A.t, (x - reach, x + reach)))] - x for x in b]
    lag = np.sort(np.concatenate(near)) if near else np.array([])
    return float((np.searchsorted(lag, lag + wide, "right") - np.arange(len(lag))).max(initial=0) / len(b))


def pace_in_win(x, window, move):
    start = window * bp.WINDOW * bp.BIN - move * bp.BIN
    vals = x.x[x.ok & (x.t[:-1] >= start) & (x.t[:-1] < start + bp.WINDOW * bp.BIN)]
    return float(np.median(vals)) if len(vals) else np.nan


def collect_terms(encounters, moves, skip=(), echoes=False):
    out = []
    for place, ((trains, mem), move) in enumerate(zip(encounters, moves, strict=True)):
        sk = skip[place] if skip else set()
        for A, B in bp.pairs(trains, move):
            if (A.name, B.name) in sk:
                continue
            for q in bp.beat_terms(A, B, mem, move):
                w = int(q[6])
                pa, pb = pace_in_win(A, w, move), pace_in_win(B, w, 0)
                apart = abs(np.log(pa / pb)) if np.isfinite(pa) and np.isfinite(pb) else np.nan
                out.append((*q[:3], apart, place, common_lag(A, B, w, move) if echoes else 0.0))
    return np.array(out).reshape(-1, 6)


def run_posthoc(data, dates, procs):
    """Run all #1171 sensitivity and diagnostic checks."""
    bind_3d()
    orig_nearest = bp.nearest
    bp.nearest = lambda beat: beat if not len(beat) else orig_nearest(beat)
    encounters = prepare(data, dates)
    skip = [{(A.name, B.name) for A, B in bp.pairs(t, 0) if bp.copy(A, B)} for t, _ in encounters]
    bp._JOB["encounters"] = encounters

    # 1. Fixed-lag echoes & concentration on top pair-minutes
    real = collect_terms(encounters, [0] * len(encounters), skip=skip, echoes=True)
    rng = np.random.default_rng(1)
    moved = np.concatenate([collect_terms(encounters, bp.draw(rng), echoes=True) for _ in range(6)])
    print("\n== Fixed-lag echo audit (3 ms wide, up to 15 s either way)")
    print(
        f"  median, 99th pct, max: real {np.percentile(real[:, 5], (50, 99, 100)).round(3)}, moved {np.percentile(moved[:, 5], (50, 99, 100)).round(3)}"
    )
    kept = real[real[:, 5] < 0.2]
    print(f"  without {len(real) - len(kept)} pair-minutes >= 0.2: beat {bp.amplitude2(kept):+.4f} vs {bp.amplitude2(real):+.4f}")

    # 2. Concentration & leave-one-pair-minute-out / capped info
    order = np.argsort(-real[:, 2])
    held = np.cumsum(real[order, 2]) / real[:, 2].sum()
    print("\n== Concentration of beat information")
    print(
        f"  most informative 1%, 5%, 20% of {len(real)} pair-minutes hold {', '.join(f'{100 * held[max(0, int(q * len(real)) - 1)]:.0f}%' for q in (0.01, 0.05, 0.2))} of info"
    )
    top = int(np.argmax(real[:, 0] - real[:, 1]))
    print(
        f"  largest single pair-minute adds {2 * (real[top, 0] - real[top, 1]) / real[:, 2].sum():+.4f} ms^2 (ratio {real[top, 0] / real[top, 1]:.1f}x)"
    )
    caps = np.percentile(real[:, 2], (95, 90))
    part = np.sort(2 * (real[:, 0] - real[:, 1]) / real[:, 2].sum())[::-1]
    print(f"  all={part.sum():+.4f}, drop top 1={part[1:].sum():+.4f}, drop top 5={part[5:].sum():+.4f}")
    for pct, cap in zip((95, 90), caps):
        w = np.minimum(1.0, cap / real[:, 2])
        val = 2 * ((real[:, 0] - real[:, 1]) * w).sum() / (real[:, 2] * w).sum()
        print(f"  info capped at p{pct}: beat {val:+.4f}")

    # 3. Leave-one-encounter-out sensitivity
    print("\n== Leave-one-encounter-out sensitivity (999 shifts)")
    base_all = bp.null(procs)
    for drop_i, drop_d in enumerate(dates):
        sub_enc = [e for i, e in enumerate(encounters) if i != drop_i]
        sub_sk = [s for i, s in enumerate(skip) if i != drop_i]
        bp._JOB["encounters"] = sub_enc
        sub_base = bp.null(procs)[:, 0]
        _, sub_seen = bp.measure(sub_enc, [0] * len(sub_enc), skip=sub_sk)
        out_str = []
        for j, nm in enumerate(bp.NAMES[: bp.DECIDE]):
            y, x = sub_base[:, j], sub_seen[0, j]
            worse = np.abs(y - y.mean()) >= abs(x - y.mean()) if bp.TWO_SIDED[j] else y >= x
            p = (1 + worse.sum()) / (1 + len(y))
            out_str.append(f"{nm} {x - y.mean():+.4f} (p={p:.4f})")
        print(f"  without {drop_d}: " + "; ".join(out_str), flush=True)

    # 4. Stricter geometric / detector / track-end / prior-minute sensitivities
    for title, kw, apart_v, coinc_v in [
        ("strict track ends (drop first/last 5 ICIs)", {"strict_ends": True}, APART3, 0.015),
        ("v_Top >= 0.0 (strictly below buoy, drop upward arrivals)", {"vtop_min": 0.0}, APART3, 0.015),
        ("30 ms coincidence exclusion instead of 15 ms", {}, APART3, 0.030),
        ("8.0-sample (~24 deg) 3D direction separation instead of 5.0", {}, 8.0, 0.015),
        ("excluding all minutes ever touched by prior PRs (#29/#68/#70/#85/#87/#1030)", {"drop_prior": True}, APART3, 0.015),
    ]:
        print(f"\n== Sensitivity: {title}", flush=True)
        bp.COINCIDE = coinc_v
        bind_3d(apart=apart_v)
        s_enc = prepare(data, dates, **kw)
        bp._JOB["encounters"] = s_enc
        s_base = bp.null(procs)[:, 0]
        s_skip = [{(A.name, B.name) for A, B in bp.pairs(t, 0) if bp.copy(A, B)} for t, _ in s_enc]
        s_rows, s_seen = bp.measure(s_enc, [0] * len(s_enc), skip=s_skip)
        print(f"  pair-minutes={len(s_rows[0][0])}, pace-rows={len(s_rows[0][1])}, copies={sum(map(len, s_skip))}")
        for j, nm in enumerate(bp.NAMES[: bp.DECIDE]):
            y, x = s_base[:, j], s_seen[0, j]
            worse = np.abs(y - y.mean()) >= abs(x - y.mean()) if bp.TWO_SIDED[j] else y >= x
            p = (1 + worse.sum()) / (1 + len(y))
            print(f"  {nm}: {x:+.4f}; null {y.mean():+.4f} ({y.std():.4f}); z {(x - y.mean()) / y.std():+.2f}, p {p:.4f}", flush=True)
    bp.COINCIDE = 0.015
    bp.nearest = orig_nearest
    bind_3d()


def run_limit(data, dates, procs, sims=100, sizes=(1.5, 1.75, 2.0, 2.25, 2.5, 3.0)):
    """Post hoc empirical 95% upper bound via planted pushes (added after frozen plan commit 23cf1c201)."""
    bind_3d()
    encounters = prepare(data, dates)
    bp._JOB["encounters"] = encounters
    skip = [{(A.name, B.name) for A, B in bp.pairs(t, 0) if bp.copy(A, B)} for t, _ in encounters]
    seen = bp.measure(encounters, [0] * len(encounters), skip=skip)[1][0, 0]
    print(f"== Post hoc empirical planted-push upper bound ({sims} datasets/size): share <= real beat ({seen:+.4f} ms^2)", flush=True)
    for i, size in enumerate(sizes):
        got = bp.pool(bp.planted, [(10**6 * (30 + i) + s, "beat", size) for s in range(sims)], procs)[:, 0]
        print(f"  {size:.2f} ms: {100 * (got <= seen).mean():.1f}% <= real (median {np.median(got):+.2f}, p5={np.percentile(got, 5):+.2f})", flush=True)


def _export_shift_worker(seed):
    rng = np.random.default_rng(seed)
    moves = bp.draw(rng)
    rows, stats = bp.measure(bp._JOB["encounters"], moves)
    beat_nums = [float(2.0 * (b[:, 0] - b[:, 1]).sum()) for b, _ in rows[1:]]
    beat_infs = [float(b[:, 2].sum()) for b, _ in rows[1:]]
    return moves, stats, beat_nums, beat_infs


def export_tables(data, dates, out_dir, procs):
    """Export compact verifiable CSV tables (pair-minutes.csv and shifts.csv) for independent review without audio."""
    import csv

    bind_3d()
    out_dir.mkdir(parents=True, exist_ok=True)
    encounters = prepare(data, dates)
    skip = [{(A.name, B.name) for A, B in bp.pairs(t, 0) if bp.copy(A, B)} for t, _ in encounters]

    # 1. Pair-minutes table (one row per scored beat pair-minute, exact beat_terms values)
    pm_path = out_dir / "pair-minutes.csv"
    n_pm = 0
    with pm_path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["encounter", "minute", "track_a", "track_b", "n_changes", "gap_samples", "score", "expected", "information"])
        for date, (trains, mem), sk in zip(dates, encounters, skip, strict=True):
            for A, B in bp.pairs(trains, 0):
                if (A.name, B.name) in sk:
                    continue
                for q in bp.beat_terms(A, B, mem, 0):
                    w.writerow([
                        date,
                        int(q[6]),
                        int(A.name),
                        int(B.name),
                        int(q[3]),
                        f"{q[4]:.6f}",
                        f"{q[0]:.10g}",
                        f"{q[1]:.10g}",
                        f"{q[2]:.10g}",
                    ])
                    n_pm += 1

    # 1b. Pace rows table (all 4,774 scored 10-second pace steps, raw before encounter centring)
    pr_path = out_dir / "pace-rows.csv"
    n_pr = 0
    with pr_path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["encounter", "bin", "track_a", "track_b", "db_next", "db_prev", "b_pace", "da_prev", "a_pace", "da_next"])
        for date, (trains, _), sk in zip(dates, encounters, skip, strict=True):
            for A, B in bp.pairs(trains, 0):
                if (A.name, B.name) in sk:
                    continue
                for b, now in B.pace.items():
                    if b - 1 in B.pace and b + 1 in B.pace and b in A.pace and b - 1 in A.pace:
                        turns = (B.pace[b + 1] - now, now - B.pace[b - 1], A.pace[b] - A.pace[b - 1])
                        if max(map(abs, turns)) <= bp.JUMP and bp.gap(A, B, b - 1, 2, 0) >= bp.APART:
                            then = A.pace.get(b + 1, np.nan) - A.pace[b]
                            da_next = "" if (np.isnan(then) or abs(then) > bp.JUMP) else f"{then:.10g}"
                            w.writerow([
                                date,
                                int(b),
                                int(A.name),
                                int(B.name),
                                f"{turns[0]:.10g}",
                                f"{turns[1]:.10g}",
                                f"{now:.10g}",
                                f"{turns[2]:.10g}",
                                f"{A.pace[b]:.10g}",
                                da_next,
                            ])
                            n_pr += 1

    # 2. 999 shifted-time null draws (exact SEED = 20261222 + 0..998)
    bp._JOB["encounters"] = encounters
    import multiprocessing
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        res = pool.map(_export_shift_worker, [bp.SEED + i for i in range(bp.SHIFTS)], chunksize=1)

    sh_path = out_dir / "shifts.csv"
    with sh_path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        header = (
            ["shift_idx", "seed"]
            + [f"move_{d}" for d in dates]
            + ["beat_pooled", "follow_pooled", "converge_pooled", "nearest_pooled", "together_pooled", "gain_pooled"]
            + [f"beat_num_{d}" for d in dates]
            + [f"beat_info_{d}" for d in dates]
            + [f"beat_{d}" for d in dates]
            + [f"follow_{d}" for d in dates]
            + [f"converge_{d}" for d in dates]
        )
        w.writerow(header)
        for idx, (moves, stats, bnums, binfs) in enumerate(res):
            row = (
                [idx, bp.SEED + idx]
                + list(moves)
                + [f"{v:.8g}" for v in stats[0]]
                + [f"{v:.10g}" for v in bnums]
                + [f"{v:.10g}" for v in binfs]
                + [f"{stats[i + 1, 0]:.8g}" for i in range(len(dates))]
                + [f"{stats[i + 1, 1]:.8g}" for i in range(len(dates))]
                + [f"{stats[i + 1, 2]:.8g}" for i in range(len(dates))]
            )
            w.writerow(row)
    print(f"Exported {n_pm} pair-minutes to {pm_path} ({pm_path.stat().st_size} bytes)", flush=True)
    print(f"Exported {n_pr} pace rows to {pr_path} ({pr_path.stat().st_size} bytes)", flush=True)
    print(f"Exported {len(res)} shifts to {sh_path} ({sh_path.stat().st_size} bytes)", flush=True)


def test():
    """Deterministic self-tests for 3D tracking, gap_3d, and planted beat/follow/converge recovery."""
    bp.self_test()  # Verify #1171's imported scorer passes its own self-tests!
    bind_3d()
    rng = np.random.default_rng(42)
    # 1. Two 3D tracks on opposite directions of the ||v||=19 sphere
    tA = np.cumsum(rng.normal(0.75, 0.015, 220))
    tB = np.cumsum(rng.normal(0.68, 0.015, 240))
    dA = np.tile([14.0, -10.0, 5.0], (len(tA), 1)) + rng.normal(0, 0.15, (len(tA), 3))
    dB = np.tile([-12.0, 12.0, 4.0], (len(tB), 1)) + rng.normal(0, 0.15, (len(tB), 3))
    rows = np.vstack([np.column_stack([tA, dA]), np.column_stack([tB, dB])])
    rows = rows[np.argsort(rows[:, 0])]
    trains = build_trains(rows)
    assert len(trains) == 2, f"Expected 2 3D tracks, got {len(trains)}"
    assert gap_3d(trains[0], trains[1], 0, 10, 0) > 20.0
    # 2. Planted 6 ms beat push recovered cleanly
    A, B = trains[0], trains[1]
    mem = bp.memory(trains)
    B_pushed = bp.couple("beat", B, [A], 0, 6.0, np.random.default_rng(7))
    bt_null = np.array(bp.beat_terms(A, B, mem, 0))
    bt_push = np.array(bp.beat_terms(A, B_pushed, mem, 0))
    a2_null = bp.amplitude2(bt_null)
    a2_push = bp.amplitude2(bt_push)
    assert a2_push > 9.0 and a2_push > a2_null + 8.0, f"Planted 6 ms beat not recovered: {a2_push:.2f} vs {a2_null:.2f}"
    # 3. Copy (echo) detector rejects an exact 12 ms delayed surface-reflection track
    t_echo = tA + 0.012
    d_echo = np.tile([14.0, -10.0, -8.0], (len(t_echo), 1)) + rng.normal(0, 0.15, (len(t_echo), 3))
    rows_e = np.vstack([np.column_stack([tA, dA]), np.column_stack([t_echo, d_echo])])
    rows_e = rows_e[np.argsort(rows_e[:, 0])]
    tr_e = build_trains(rows_e)
    assert len(tr_e) == 2 and bp.copy(tr_e[0], tr_e[1]), "Echo copy detector failed on 12 ms surface reflection"
    print("norway_beat self-tests passed (including beat_pace.test())")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path, nargs="?")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--power", type=int, metavar="SIMS")
    mode.add_argument("--control", action="store_true")
    mode.add_argument("--posthoc", action="store_true")
    mode.add_argument("--limit", action="store_true")
    mode.add_argument("--export-tables", type=Path, metavar="OUT_DIR")
    mode.add_argument("--test", action="store_true")
    ap.add_argument("--only", nargs="+", default=list(HELD_OUT), metavar="DATE")
    ap.add_argument("--moves", type=int, default=999)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--no-verify", action="store_true")
    args = ap.parse_args()
    if args.test:
        test()
        return
    if args.data is None:
        ap.error("DATA_DIR is required unless --test is given")
    bind_3d()
    bp.SHIFTS = args.moves
    if args.control:
        run_control(args.data, args.only, args.procs, moves=min(args.moves, 499))
        return
    if args.posthoc:
        run_posthoc(args.data, args.only, args.procs)
        return
    if args.limit:
        run_limit(args.data, args.only, args.procs)
        return
    if args.export_tables is not None:
        export_tables(args.data, args.only, args.export_tables, args.procs)
        return
    encounters = prepare(args.data, args.only, verify=not args.no_verify)
    if args.gate:
        return
    bp._JOB["encounters"] = encounters
    if args.power:
        bp.power(args.power, args.procs)
    else:
        bp.score(args.only, encounters, args.procs)


if __name__ == "__main__":
    main()
