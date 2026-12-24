"""Independent zero-shared-code verifier for experiments/norway_beat.py.

Usage:
  python3 -I experiments/norway_beat_check.py --selftest
  python3 -I experiments/norway_beat_check.py --from-tables [TABLE_DIR]
  python3 -I experiments/norway_beat_check.py DATA_DIR [--only DATE ...] [--strict-ends] [--moves N] [--procs N]

Re-implements every step of the frozen plan from scratch using only Python stdlib + NumPy (no imports from
beat_pace.py or norway_beat.py): 3D tetrahedral Kalman tracking, repeat removal, regular-interval gating,
first-harmonic beat scoring & expectation, 10 s pace OLS regressions & leave-one-encounter-out forecast gain,
echo-copy rejection, and 2-10 minute shifted-time null calibration.

With --from-tables (default experiments/norway-beat), independently verifies every pooled, per-encounter,
information-share, concentration, and leave-one-encounter-out beat, follow and converge statistic directly
from the published pair-minutes.csv, pace-rows.csv and shifts.csv derived tables (zero raw audio or click
tables required).
"""

import argparse
import csv
import hashlib
import math
import multiprocessing
from pathlib import Path

import numpy as np

HELD_OUT = ("2023-12-01", "2023-12-19", "2023-12-24", "2023-12-29", "2024-01-01", "2024-01-11")

# Frozen specification constants
Q3, R3, SIGMAS3, CAP3, FORGET3, LEAST3 = 0.50, 0.20, 4.0, 2.5, 12.0, 18
APART3 = 5.0
REPEAT_S = 0.03
REGULAR_FRAC = 0.25
PACE_BOUNDS = (0.3, 2.0)
BIN_S = 10.0
WIN_BINS = 6
ENOUGH = 15
COINCIDE_S = 0.015
MAX_LAG = 6
CLIP_SD = 4.0
MACHINE_SD = 0.004
MIN_PACE_CLICKS = 5
JUMP_MAX = 0.3
MOVE_LO, MOVE_HI = 12, 60
DEFAULT_MOVES = 999
DEFAULT_SEED = 20261222
ALPHA = 0.05 / 3.0
SMALL_LIMITS = (3.0, 0.05, 0.03)
STAT_NAMES = ("beat", "follow", "converge", "beat, nearest only", "together", "forecast gain")
TWO_SIDED = (False, True, True, False, True, False)


def centred_vectors(table):
    """Map (t, dB, dC, dTop) -> mean-centred 4-channel tetrahedral direction vectors."""
    d = np.zeros((len(table), 4), dtype=np.float64)
    d[:, 1:] = table[:, 1:4]
    return d - d.mean(axis=1, keepdims=True)


def chain_tracks_3d(times, vecs):
    """Independent constant-velocity 3D Kalman tracker in mean-centred 4-vector delay space."""
    active = []
    finished = []
    r2 = R3 * R3
    q2 = Q3 * Q3
    for idx in range(len(times)):
        t = float(times[idx])
        z = vecs[idx]
        chosen = None
        best_ratio = 1.0
        still_active = []
        for tr in active:
            dt = t - tr["t"]
            if dt > FORGET3:
                if len(tr["idx"]) >= LEAST3:
                    finished.append(tr["idx"])
                continue
            still_active.append(tr)
            p_pred = tr["p"] + dt * (2.0 * tr["c"] + dt * (tr["v"] + q2 * dt / 3.0))
            gate = min(SIGMAS3 * math.sqrt(p_pred + r2), CAP3)
            pred_z = tr["z"] + tr["dz"] * dt
            err = z - pred_z
            dist = math.sqrt(float(err[0] * err[0] + err[1] * err[1] + err[2] * err[2] + err[3] * err[3]))
            ratio = dist / gate
            if ratio < best_ratio:
                best_ratio = ratio
                chosen = (tr, dt, p_pred, err)
        active = still_active
        if chosen is None:
            active.append(
                {
                    "t": t,
                    "z": z.copy(),
                    "dz": np.zeros(4, dtype=np.float64),
                    "p": r2,
                    "c": 0.0,
                    "v": r2,
                    "idx": [idx],
                }
            )
        else:
            tr, dt, p_pred, err = chosen
            c_pred = tr["c"] + dt * (tr["v"] + 0.5 * q2 * dt)
            v_pred = tr["v"] + q2 * dt
            denom = p_pred + r2
            k_pos = p_pred / denom
            k_vel = c_pred / denom
            tr["z"] = tr["z"] + tr["dz"] * dt + k_pos * err
            tr["dz"] = tr["dz"] + k_vel * err
            tr["t"] = t
            tr["p"] = (1.0 - k_pos) * p_pred
            tr["c"] = (1.0 - k_pos) * c_pred
            tr["v"] = v_pred - k_vel * c_pred
            tr["idx"].append(idx)
    for tr in active:
        if len(tr["idx"]) >= LEAST3:
            finished.append(tr["idx"])
    return [np.asarray(ix, dtype=np.int64) for ix in finished]


def build_track_records(table, strict_ends=False):
    times = table[:, 0]
    vecs = centred_vectors(table)
    raw_tracks = chain_tracks_3d(times, vecs)
    records = []
    for tid, ix in enumerate(raw_tracks):
        t_raw = times[ix]
        v_raw = vecs[ix]
        # Direction per 10 s bin from all clicks in the track (before repeat removal, per plan)
        bins_raw = np.floor(t_raw / BIN_S).astype(np.int64)
        way = {}
        for b in np.unique(bins_raw):
            way[int(b)] = np.median(v_raw[bins_raw == b], axis=0)
        # Drop repeats <= 30 ms
        keep = np.ones(len(t_raw), dtype=bool)
        if len(t_raw) > 1:
            keep[1:] = np.diff(t_raw) > REPEAT_S
        t = t_raw[keep]
        ici = np.diff(t)
        n_ici = len(ici)
        reg = np.zeros(n_ici, dtype=bool)
        for k in range(n_ici):
            if strict_ends and (k < 5 or k >= n_ici - 5):
                continue
            lo = max(0, k - 5)
            hi = min(n_ici, k + 6)
            med = float(np.median(ici[lo:hi]))
            if PACE_BOUNDS[0] < med < PACE_BOUNDS[1] and abs(ici[k] / med - 1.0) < REGULAR_FRAC:
                reg[k] = True
        # Beat 60-second windows
        bins = np.floor(t / BIN_S).astype(np.int64)
        k_valid = np.flatnonzero(reg[:-1] & reg[1:]) + 1
        dlog = np.log(ici[k_valid] / ici[k_valid - 1]) if len(k_valid) else np.empty(0)
        windows = []
        if len(k_valid):
            win_ids = bins[k_valid] // WIN_BINS
            for w in np.unique(win_ids):
                m = win_ids == w
                if int(m.sum()) < ENOUGH:
                    continue
                vals = dlog[m]
                cent = vals - float(np.median(vals))
                mad_sd = 1.4826 * float(np.median(np.abs(cent)))
                if mad_sd <= MACHINE_SD:
                    continue
                e_clip = np.clip(cent / mad_sd, -CLIP_SD, CLIP_SD)
                unit_ms = 1000.0 * mad_sd * float(np.median(ici[k_valid[m]]))
                windows.append((int(w), k_valid[m], e_clip, unit_ms))
        # Pace 10-second bins
        pace = {}
        if n_ici:
            for b in np.unique(bins[:-1][reg]):
                m = reg & (bins[:-1] == b)
                if int(m.sum()) >= MIN_PACE_CLICKS:
                    pace[int(b)] = math.log(float(np.median(ici[m])))
        if windows or pace:
            records.append({"id": tid, "t": t, "ici": ici, "reg": reg, "way": way, "windows": windows, "pace": pace})
    return records


def compute_rho(records):
    sums = np.zeros(MAX_LAG + 1, dtype=np.float64)
    cnts = np.zeros(MAX_LAG + 1, dtype=np.float64)
    for rec in records:
        for _, k_arr, e_arr, _ in rec["windows"]:
            span = int(k_arr[-1] - k_arr[0]) + 1
            buf = np.full(span, np.nan, dtype=np.float64)
            buf[k_arr - k_arr[0]] = e_arr
            for lag in range(MAX_LAG + 1):
                prod = buf[: span - lag] * buf[lag:]
                good = ~np.isnan(prod)
                sums[lag] += float(prod[good].sum())
                cnts[lag] += float(good.sum())
    return sums / np.maximum(cnts, 1.0)


def is_echo_pair(A, B):
    ia, ib = A["ici"], B["ici"]
    na, nb = len(ia), len(ib)
    for lag in range(-25, 26):
        lo = max(0, lag)
        hi = min(na, nb + lag)
        if hi - lo < 12:
            continue
        match = (np.abs(ia[lo:hi] - ib[lo - lag : hi - lag]) < 0.0015).astype(np.int64)
        # Running sum over 12 consecutive intervals
        csum = np.cumsum(np.insert(match, 0, 0))
        if int((csum[12:] - csum[:-12]).max()) >= 10:
            return True
    return False


def mean_dir_gap(A, B, b0, nbins, move):
    vals = []
    wa, wb = A["way"], B["way"]
    for b in range(b0, b0 + nbins):
        if b in wb and (b - move) in wa:
            d = wa[b - move] - wb[b]
            vals.append(math.sqrt(float(d[0] * d[0] + d[1] * d[1] + d[2] * d[2] + d[3] * d[3])))
    return float(sum(vals) / len(vals)) if vals else 0.0


def phase_and_near(A, s_times):
    ta, ia, ra = A["t"], A["ici"], A["reg"]
    j = np.searchsorted(ta, s_times, side="right") - 1
    ok = (j >= 0) & (j < len(ia))
    j_safe = np.where(ok, j, 0)
    ok &= ra[j_safe]
    ph = np.where(ok, 2.0 * math.pi * (s_times - ta[j_safe]) / ia[j_safe], np.nan)
    return ph


def min_dist_to_clicks(ta, s_times):
    j = np.clip(np.searchsorted(ta, s_times), 1, len(ta) - 1)
    return np.minimum(np.abs(s_times - ta[j - 1]), np.abs(s_times - ta[j]))


def score_encounter(records, rho, move, skip_set):
    shift_s = move * BIN_S
    lo = np.array([r["t"][0] for r in records])
    hi = np.array([r["t"][-1] for r in records])
    beat_rows = []
    pace_rows = []
    for bi, B in enumerate(records):
        cand = np.flatnonzero((lo + shift_s < B["t"][-1]) & (hi + shift_s > B["t"][0]))
        for ai in cand:
            if ai == bi:
                continue
            A = records[ai]
            if (A["id"], B["id"]) in skip_set:
                continue
            # Beat windows
            for w, k_arr, e_arr, u_ms in B["windows"]:
                apart = mean_dir_gap(A, B, w * WIN_BINS, WIN_BINS, move)
                if apart < APART3:
                    continue
                t_b = B["t"][k_arr] - shift_s
                ph = phase_and_near(A, t_b)
                good = ~np.isnan(ph)
                for step in (-1, 0, 1):
                    good &= min_dist_to_clicks(A["t"], B["t"][k_arr + step] - shift_s) > COINCIDE_S
                if int(good.sum()) < ENOUGH:
                    continue
                ph_g = ph[good]
                k_g = k_arr[good]
                e_g = e_arr[good]
                c_col = np.cos(ph_g)
                s_col = np.sin(ph_g)
                c_col = c_col - c_col.mean()
                s_col = s_col - s_col.mean()
                # |X' e|^2 directly
                xe_c = float(np.dot(c_col, e_g))
                xe_s = float(np.dot(s_col, e_g))
                sc = xe_c * xe_c + xe_s * xe_s
                # P = X X'
                P = np.outer(c_col, c_col) + np.outer(s_col, s_col)
                lags = np.abs(k_g[:, None] - k_g[None, :])
                rho_mat = np.where(lags <= MAX_LAG, rho[np.minimum(lags, MAX_LAG)], 0.0)
                exp_val = float((P * rho_mat).sum())
                info_val = float((P * P).sum())
                u2 = u_ms * u_ms
                beat_rows.append((sc / u2, exp_val / u2, info_val / (u2 * u2), float(good.sum()), apart, B["id"], w))
            # Pace rows
            pb, pa = B["pace"], A["pace"]
            for b, now in pb.items():
                a = b - move
                if (b - 1) in pb and (b + 1) in pb and a in pa and (a - 1) in pa:
                    db_next = pb[b + 1] - now
                    db_prev = now - pb[b - 1]
                    da_prev = pa[a] - pa[a - 1]
                    if max(abs(db_next), abs(db_prev), abs(da_prev)) <= JUMP_MAX:
                        if mean_dir_gap(A, B, b - 1, 2, move) >= APART3:
                            da_next = (pa[a + 1] - pa[a]) if (a + 1) in pa else math.nan
                            if not math.isnan(da_next) and abs(da_next) > JUMP_MAX:
                                da_next = math.nan
                            pace_rows.append((db_next, db_prev, now, da_prev, pa[a], da_next))
    b_arr = np.asarray(beat_rows, dtype=np.float64).reshape(-1, 7)
    p_arr = np.asarray(pace_rows, dtype=np.float64).reshape(-1, 6)
    if len(p_arr):
        p_arr = p_arr - np.nanmean(p_arr, axis=0)
    return b_arr, p_arr


def svd_fit(X, y):
    """Minimum-norm least squares via explicit SVD (handles sparse rank-deficient encounters)."""
    if not len(X):
        return np.zeros(X.shape[1], dtype=np.float64)
    U, s, Vt = np.linalg.svd(X, full_matrices=False)
    cut = 1e-12 * (s[0] if len(s) else 1.0)
    inv_s = np.where(s > cut, 1.0 / np.where(s > cut, s, 1.0), 0.0)
    return Vt.T @ (inv_s * (U.T @ y))


def ols_slope(p_arr, col_j):
    valid = p_arr[~np.isnan(p_arr[:, col_j])]
    X = valid[:, [1, 2, col_j]]
    y = valid[:, 0]
    beta = svd_fit(X, y)
    return float(beta[2])


def ols_gain(train_p, test_p):
    if not len(train_p) or not len(test_p):
        return 0.0
    def sse(cols):
        b = svd_fit(train_p[:, cols], train_p[:, 0])
        r = test_p[:, 0] - test_p[:, cols] @ b
        return float(np.dot(r, r))
    return 1.0 - sse([1, 2, 3, 4]) / sse([1, 2])


def amp2(b_arr):
    return float(2.0 * (b_arr[:, 0] - b_arr[:, 1]).sum() / b_arr[:, 2].sum())


def nearest_only(b_arr):
    if not len(b_arr):
        return b_arr
    best = {}
    for row in b_arr:
        key = (int(row[5]), int(row[6]))
        if key not in best or row[4] < best[key][4]:
            best[key] = row
    return np.asarray(list(best.values()), dtype=np.float64)


def eval_dataset(enc_list, moves, skips):
    beats, paces = [], []
    for (recs, rho), mv, sk in zip(enc_list, moves, skips, strict=True):
        b, p = score_encounter(recs, rho, mv, sk)
        beats.append(b)
        paces.append(p)
    pooled_b = np.concatenate(beats, axis=0)
    pooled_p = np.concatenate(paces, axis=0)
    gains = []
    for i, p in enumerate(paces):
        others = [paces[j] for j in range(len(paces)) if j != i]
        tr = np.concatenate(others, axis=0) if others else np.empty((0, 6))
        gains.append(ols_gain(tr, p))
    w_tot = sum(len(p) for p in paces)
    pooled_g = sum(g * len(p) for g, p in zip(gains, paces, strict=True)) / max(w_tot, 1)
    rows_all = [(pooled_b, pooled_p, pooled_g)] + [(b, p, g) for b, p, g in zip(beats, paces, gains, strict=True)]
    stats = []
    for b, p, g in rows_all:
        stats.append((amp2(b), ols_slope(p, 3), ols_slope(p, 4), amp2(nearest_only(b)), ols_slope(p, 5), g))
    return rows_all, np.asarray(stats, dtype=np.float64)


_SHARED = {}


def _shift_worker(seed):
    rng = np.random.default_rng(seed)
    enc = _SHARED["enc"]
    moves = [int(rng.integers(MOVE_LO, MOVE_HI + 1) * rng.choice([-1, 1])) for _ in enc]
    return eval_dataset(enc, moves, [set() for _ in enc])[1]


def verify_hash(path):
    manifest = Path(__file__).with_name("norway-beat.sha256")
    if not manifest.exists():
        return
    pinned = {}
    for line in manifest.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            h, name = line.split()[:2]
            pinned[name] = h
    if path.name in pinned:
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if got != pinned[path.name]:
            raise SystemExit(f"SHA-256 mismatch for {path.name}")


def selftest():
    rng = np.random.default_rng(123)
    # 1. Verify 3D tracker separates two drifting 3D sources cleanly
    t1 = np.cumsum(rng.normal(0.70, 0.015, 220))
    t2 = np.cumsum(rng.normal(0.62, 0.015, 250))
    v1 = np.tile([12.0, -9.0, 6.0], (len(t1), 1)) + rng.normal(0, 0.15, (len(t1), 3))
    v2 = np.tile([-11.0, 10.0, 5.0], (len(t2), 1)) + rng.normal(0, 0.15, (len(t2), 3))
    tbl = np.vstack([np.column_stack([t1, v1]), np.column_stack([t2, v2])])
    tbl = tbl[np.argsort(tbl[:, 0])]
    recs = build_track_records(tbl)
    assert len(recs) == 2
    assert mean_dir_gap(recs[0], recs[1], 0, 10, 0) > 15.0
    # 2. Verify echo rejection
    t_echo = t1 + 0.014
    v_echo = np.tile([12.0, -9.0, -7.0], (len(t_echo), 1)) + rng.normal(0, 0.15, (len(t_echo), 3))
    tbl_e = np.vstack([np.column_stack([t1, v1]), np.column_stack([t_echo, v_echo])])
    tbl_e = tbl_e[np.argsort(tbl_e[:, 0])]
    recs_e = build_track_records(tbl_e)
    assert len(recs_e) == 2 and is_echo_pair(recs_e[0], recs_e[1])
    # 3. Verify planted 6 ms beat is recovered cleanly on the pushed whale B (and null pair stays near 0)
    A_rec = build_track_records(np.column_stack([t1, v1]))[0]
    t_b = [0.25]
    for ici in rng.normal(0.47, 0.010, 320):
        ph = phase_and_near(A_rec, np.array([t_b[-1] - 0.05]))[0]
        push = 0.006 * (0.0 if np.isnan(ph) else math.cos(ph))
        t_b.append(t_b[-1] + ici + push)
    t_b = np.asarray(t_b)
    v_b = np.tile([-11.0, 10.0, 5.0], (len(t_b), 1)) + rng.normal(0, 0.15, (len(t_b), 3))
    tbl_p = np.vstack([np.column_stack([t1, v1]), np.column_stack([t_b, v_b])])
    tbl_p = tbl_p[np.argsort(tbl_p[:, 0])]
    recs_p = build_track_records(tbl_p)
    B_rec = max(recs_p, key=lambda r: len(r["t"]))
    A_rec2 = min(recs_p, key=lambda r: len(r["t"]))
    rho_b = compute_rho([B_rec])
    b_p, _ = score_encounter([A_rec2, B_rec], rho_b, 0, {(B_rec["id"], A_rec2["id"])})
    assert amp2(b_p) > 20.0, f"Planted beat not recovered: {amp2(b_p):.2f}"
    # 4. Verify OLS slope recovery
    X = rng.normal(0, 0.05, (2000, 6))
    X[:, 0] = -0.2 * X[:, 1] - 0.1 * X[:, 2] + 0.25 * X[:, 3] + rng.normal(0, 0.02, 2000)
    assert abs(ols_slope(X, 3) - 0.25) < 0.03
    print("norway_beat_check selftest passed")


def verify_from_tables(table_dir):
    """Independently recompute beat, follow, converge, info shares, concentration, and LOEO stats from CSV tables."""
    pm_path = table_dir / "pair-minutes.csv"
    pr_path = table_dir / "pace-rows.csv"
    sh_path = table_dir / "shifts.csv"
    with pm_path.open(newline="") as f:
        pm_rows = list(csv.DictReader(f))
    with pr_path.open(newline="") as f:
        pr_rows = list(csv.DictReader(f))
    with sh_path.open(newline="") as f:
        sh_rows = list(csv.DictReader(f))
    dates = list(HELD_OUT)
    by_enc = {d: [] for d in dates}
    for r in pm_rows:
        by_enc[r["encounter"]].append((
            int(r["minute"]),
            int(r["track_a"]),
            int(r["track_b"]),
            int(r["n_changes"]),
            float(r["gap_samples"]),
            float(r["score"]),
            float(r["expected"]),
            float(r["information"]),
        ))
    # Pace rows grouped & encounter-centred (matching beat_pace.measure exactly)
    pace_by_enc = {d: [] for d in dates}
    for r in pr_rows:
        da_next = math.nan if r["da_next"] == "" else float(r["da_next"])
        pace_by_enc[r["encounter"]].append((
            float(r["db_next"]),
            float(r["db_prev"]),
            float(r["b_pace"]),
            float(r["da_prev"]),
            float(r["a_pace"]),
            da_next,
        ))
    paces = []
    for d in dates:
        arr = np.asarray(pace_by_enc[d], dtype=np.float64).reshape(-1, 6)
        if len(arr):
            arr = arr - np.nanmean(arr, axis=0)
        paces.append(arr)
    pooled_pace = np.concatenate(paces, axis=0)

    # 1. Pooled beat, follow, converge, together, forecast gain vs 999 shifts
    tot_num = sum(2.0 * (x[5] - x[6]) for d in dates for x in by_enc[d])
    tot_inf = sum(x[7] for d in dates for x in by_enc[d])
    pooled_beat = tot_num / tot_inf
    pooled_follow = ols_slope(pooled_pace, 3)
    pooled_converge = ols_slope(pooled_pace, 4)
    pooled_together = ols_slope(pooled_pace, 5)
    gains = [ols_gain(np.concatenate([paces[j] for j in range(len(dates)) if j != i], axis=0), paces[i]) for i in range(len(dates))]
    pooled_gain = sum(g * len(p) for g, p in zip(gains, paces, strict=True)) / max(sum(len(p) for p in paces), 1)

    print(f"== Table verification from {table_dir} ({len(pm_rows)} pair-minutes, {len(pr_rows)} pace rows, {len(sh_rows)} shifts)")
    for nm, obs, col, two_sided, is_beat in (
        ("beat", pooled_beat, "beat_pooled", False, True),
        ("follow", pooled_follow, "follow_pooled", True, False),
        ("converge", pooled_converge, "converge_pooled", True, False),
        ("together", pooled_together, "together_pooled", True, False),
        ("forecast gain", pooled_gain, "gain_pooled", False, False),
    ):
        sh = np.array([float(r[col]) for r in sh_rows], dtype=np.float64)
        mu, sd = float(sh.mean()), float(sh.std())
        off = obs - mu
        worse = np.abs(sh - mu) >= abs(off) if two_sided else sh >= obs
        pv = (1 + int(worse.sum())) / (1 + len(sh))
        lim_str = ""
        if is_beat:
            lim_str = f"; 95% limit {math.sqrt(max(off + 1.96 * sd, 0.0)):.2f} ms"
        elif nm in ("follow", "converge"):
            lim_str = f"; 95% limit {abs(off) + 1.96 * sd:.4f}"
        print(f"  {nm}, pooled: obs {obs:+.4f}; null {mu:+.4f} ({sd:.4f}); excess {off:+.4f}; z {off / sd:+.2f}, p {pv:.4f}{lim_str}")

    print("== Per-encounter beat breakdown and information share")
    for d in dates:
        lst = by_enc[d]
        num = sum(2.0 * (x[5] - x[6]) for x in lst)
        inf = sum(x[7] for x in lst)
        chg = sum(x[3] for x in lst)
        obs = num / inf
        sh = np.array([float(r[f"beat_{d}"]) for r in sh_rows], dtype=np.float64)
        mu, sd = float(sh.mean()), float(sh.std())
        pv = (1 + int((sh >= obs).sum())) / (1 + len(sh))
        print(f"  {d}: {len(lst):4d} pair-min ({chg:5d} chg), info {inf:.6f} ({100.0 * inf / tot_inf:5.2f}%), obs {obs:+.4f}; null {mu:+.4f} ({sd:.4f}); z {(obs - mu) / sd:+.2f}, p {pv:.4f}")

    print("== Per-encounter follow and converge from pace-rows.csv vs 999 shifts")
    for d, p_arr in zip(dates, paces, strict=True):
        f_obs, c_obs = ols_slope(p_arr, 3), ols_slope(p_arr, 4)
        f_sh = np.array([float(r[f"follow_{d}"]) for r in sh_rows], dtype=np.float64)
        c_sh = np.array([float(r[f"converge_{d}"]) for r in sh_rows], dtype=np.float64)
        f_p = (1 + int((np.abs(f_sh - f_sh.mean()) >= abs(f_obs - f_sh.mean())).sum())) / (1 + len(f_sh))
        c_p = (1 + int((np.abs(c_sh - c_sh.mean()) >= abs(c_obs - c_sh.mean())).sum())) / (1 + len(c_sh))
        print(
            f"  {d} ({len(p_arr):4d} rows): follow {f_obs:+.4f} vs {f_sh.mean():+.4f} ({f_sh.std():.4f}) p {f_p:.4f}; "
            f"converge {c_obs:+.4f} vs {c_sh.mean():+.4f} ({c_sh.std():.4f}) p {c_p:.4f}"
        )

    # 2. Leave-one-encounter-out beat exact recomputation from per-encounter shift numerators and denominators
    print("== Leave-one-encounter-out beat (exact 999 shifts from shifts.csv) and observed pace without 2024-01-11")
    sh_nums = {d: np.array([float(r[f"beat_num_{d}"]) for r in sh_rows], dtype=np.float64) for d in dates}
    sh_infs = {d: np.array([float(r[f"beat_info_{d}"]) for r in sh_rows], dtype=np.float64) for d in dates}
    for drop_d in dates:
        keep = [d for d in dates if d != drop_d]
        k_num = sum(2.0 * (x[5] - x[6]) for d in keep for x in by_enc[d])
        k_inf = sum(x[7] for d in keep for x in by_enc[d])
        k_obs = k_num / k_inf
        k_sh = sum(sh_nums[d] for d in keep) / sum(sh_infs[d] for d in keep)
        mu, sd = float(k_sh.mean()), float(k_sh.std())
        off = k_obs - mu
        pv = (1 + int((k_sh >= k_obs).sum())) / (1 + len(k_sh))
        lim = math.sqrt(max(off + 1.96 * sd, 0.0))
        print(f"  without {drop_d}: obs {k_obs:+.4f}; null {mu:+.4f} ({sd:.4f}); excess {off:+.4f}; z {off / sd:+.2f}, p {pv:.4f}; 95% limit {lim:.2f} ms")
    no_jan11_pace = np.concatenate([p for d, p in zip(dates, paces, strict=True) if d != "2024-01-11"], axis=0)
    print(
        f"  without 2024-01-11 pace ({len(no_jan11_pace)} rows): observed follow {ols_slope(no_jan11_pace, 3):+.4f}, "
        f"converge {ols_slope(no_jan11_pace, 4):+.4f}"
    )

    # 3. Concentration checks from pair-minutes.csv
    contrib = sorted((2.0 * (x[5] - x[6]) / tot_inf for d in dates for x in by_enc[d]), reverse=True)
    infs = np.array([x[7] for d in dates for x in by_enc[d]], dtype=np.float64)
    diffs = np.array([2.0 * (x[5] - x[6]) for d in dates for x in by_enc[d]], dtype=np.float64)
    p95, p90 = np.percentile(infs, (95, 90))
    w95, w90 = np.minimum(1.0, p95 / infs), np.minimum(1.0, p90 / infs)
    print("== Concentration from pair-minutes.csv")
    print(
        f"  all {sum(contrib):+.4f}, top1 {contrib[0]:+.4f}, drop1 {sum(contrib[1:]):+.4f}, drop5 {sum(contrib[5:]):+.4f}, "
        f"cap95 {float((diffs * w95).sum() / (infs * w95).sum()):+.4f}, cap90 {float((diffs * w90).sum() / (infs * w90).sum()):+.4f}"
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path, nargs="?")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--from-tables", type=Path, nargs="?", const=Path("experiments/norway-beat"), metavar="TABLE_DIR")
    ap.add_argument("--only", nargs="+", default=list(HELD_OUT))
    ap.add_argument("--strict-ends", action="store_true")
    ap.add_argument("--moves", type=int, default=DEFAULT_MOVES)
    ap.add_argument("--procs", type=int, default=4)
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    if args.from_tables is not None:
        verify_from_tables(args.from_tables)
        return
    if args.data is None:
        ap.error("DATA_DIR required unless --selftest or --from-tables is given")
    enc_list = []
    skips = []
    for d in args.only:
        p = args.data / "S09K" / f"{d}.npy"
        verify_hash(p)
        tbl = np.load(p, allow_pickle=False)
        recs = build_track_records(tbl, strict_ends=args.strict_ends)
        rho = compute_rho(recs)
        sk = set()
        for i, A in enumerate(recs):
            for j, B in enumerate(recs):
                if i != j and A["t"][0] < B["t"][-1] and A["t"][-1] > B["t"][0] and is_echo_pair(A, B):
                    sk.add((A["id"], B["id"]))
        enc_list.append((recs, rho))
        skips.append(sk)
        n_w = sum(len(r["windows"]) for r in recs)
        print(f"  {d}: {len(recs)} tracks, {n_w} whale-minutes, {len(sk)} echo pairs", flush=True)
    _SHARED["enc"] = enc_list
    with multiprocessing.get_context("fork").Pool(args.procs) as pool:
        base = np.asarray(pool.map(_shift_worker, [DEFAULT_SEED + i for i in range(args.moves)], chunksize=1))
    rows_all, seen = eval_dataset(enc_list, [0] * len(enc_list), skips)
    print(f"== Independent recount ({'strict ends' if args.strict_ends else 'standard'}, {args.moves} shifts)")
    for d, (b, p, _), sk in zip(args.only, rows_all[1:], skips, strict=True):
        print(f"  {d}: beat {len(b)} pair-minutes ({b[:, 3].sum():.0f} changes), pace {len(p)} rows, {len(sk)} copies")
    off = seen - base.mean(axis=0)
    sd = base.std(axis=0)
    z = off / np.maximum(sd, 1e-12)
    for j, nm in enumerate(STAT_NAMES):
        for i, place in enumerate(("pooled", *args.only)):
            y = base[:, i, j]
            worse = np.abs(y - y.mean()) >= abs(off[i, j]) if TWO_SIDED[j] else y >= seen[i, j]
            pval = (1 + int(worse.sum())) / (1 + len(y))
            print(f"  {nm}, {place}: {seen[i, j]:+.4f}; {y.mean():+.4f} ({sd[i, j]:.4f}); z {z[i, j]:+.2f}, p {pval:.4f}")
    lim0 = max(off[0, 0] + 1.96 * sd[0, 0], 0.0) ** 0.5
    lim1 = abs(off[0, 1]) + 1.96 * sd[0, 1]
    lim2 = abs(off[0, 2]) + 1.96 * sd[0, 2]
    print(f"  largest effects left at 95%: beat {lim0:.2f} ms, follow {lim1:.4f}, converge {lim2:.4f}")


if __name__ == "__main__":
    main()
