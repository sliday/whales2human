"""T-1852 · Deterministic coda order, A-B-A return, and time reversibility across non-Pacific catalogues and single callers.

Implements experiments/coda-order-reversibility-plan.md.
Usage:
    python3 -I experiments/coda_order_reversibility.py --test
    python3 -I experiments/coda_order_reversibility.py DATA_DIR [--all]

DATA_DIR must hold the 31 SHA-256-pinned external inputs listed in
experiments/coda-order-reversibility.sha256 (outside the repository).
Requires Python 3.11+ and NumPy (xlrd only for S04 May 2018 .xls files).
"""

import argparse
import csv
import hashlib
import math
import os
import random
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

SEED = 20261223
BLOCK_PRIMARY = 10
BLOCK_SENS = 4
MIN_RAW = 20
MIN_COLLAPSED = 8
N_CHRONO_PERM = 200
N_SHUF = 1000
N_REV = 10000
EVEN_SPAN_CUT = 0.35

HEBREW_MONTHS = {"מרץ": "03", "אפר": "04", "מאי": "05"}
S04_SKIP_SHEETS = frozenset({
    "sw140b_Coda_7.xls",
    "sw140b_Coda_8.xls",
    "sw140b_Coda_27.xls",
    "sw140b_Coda_28.xls",
    "sw140b_Coda_30.xls",
    "sw140b_Coda_31.xls",
    "sw140b_Coda_33.xls",
    "sw140b_Coda_36.xls",
    "sw140b_Coda_38.xls",
    "sw143a_Coda_8.xls",
})


# ---------------------------------------------------------------------------
# 1. Manifest verification
# ---------------------------------------------------------------------------

def load_manifest() -> dict[str, str]:
    p = Path(__file__).with_name("coda-order-reversibility.sha256")
    pins = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        h, rel = line.split(None, 1)
        pins[rel] = h
    assert len(pins) == 31, f"Expected 31 pins, got {len(pins)}"
    return pins


def verify_all_inputs(data_dir: Path) -> dict[str, Path]:
    pins = load_manifest()
    out = {}
    for rel, exp in pins.items():
        path = data_dir / rel
        if not path.exists():
            raise FileNotFoundError(f"Missing pinned input: {path}")
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if got != exp:
            raise ValueError(f"SHA-256 mismatch for {rel}: got {got}, expected {exp}")
        out[rel] = path
    return out


# ---------------------------------------------------------------------------
# 2. Deterministic alphabets, chronological sort audit, collapsing & shuffles
# ---------------------------------------------------------------------------

def rhythm_det_symbol(n_clicks: int, gaps: list[float]) -> tuple[int, str]:
    mean_g = sum(gaps) / len(gaps)
    span = (max(gaps) - min(gaps)) / mean_g
    if span <= EVEN_SPAN_CUT:
        return (n_clicks, "E")
    best_idx = 0
    best_val = gaps[0]
    for i in range(1, len(gaps)):
        if gaps[i] > best_val:
            best_val = gaps[i]
            best_idx = i
    return (n_clicks, f"L{best_idx}")


def chronological_audit_ratio(counts: list[int], rng: np.random.Generator, n_perm: int = N_CHRONO_PERM) -> float:
    """Return obs_down / shuf_down, or math.nan if zero variance in click counts."""
    arr = np.asarray(counts, dtype=int)
    if len(arr) < 2 or int(arr.max()) == int(arr.min()):
        return math.nan
    obs_down = float(np.mean(arr[1:] < arr[:-1]))
    shuf_vals = np.empty(n_perm, dtype=float)
    for k in range(n_perm):
        perm = rng.permutation(arr)
        shuf_vals[k] = float(np.mean(perm[1:] < perm[:-1]))
    mean_shuf = float(shuf_vals.mean())
    return obs_down / mean_shuf if mean_shuf > 0.0 else math.nan


def collapse_sequence(seq: list, mode: str) -> list:
    if not seq:
        return []
    out = [seq[0]]
    if mode == "strict_no_pm1":
        for x in seq[1:]:
            if abs(x - out[-1]) > 1:
                out.append(x)
    elif mode == "no_repeat":
        for x in seq[1:]:
            if x != out[-1]:
                out.append(x)
    else:
        raise ValueError(f"Unknown mode: {mode}")
    return out


def _forbid_adj(a, b, mode: str) -> bool:
    if mode == "strict_no_pm1":
        return abs(a - b) <= 1
    return a == b


def constrained_block_shuffle(seq: list, rng: random.Random, block: int, mode: str) -> list:
    """MCMC swaps inside blocks of `block` forbidding adjacent pairs per `mode`."""
    x = list(seq)
    n = len(x)
    if n < 2:
        return x
    if mode == "strict_no_pm1":
        for _ in range(12 * n):
            i = rng.randrange(n)
            b = (i // block) * block
            hi = b + block
            if hi > n:
                hi = n
            j = rng.randrange(b, hi)
            if i == j or x[i] == x[j]:
                continue
            xi, xj = x[i], x[j]
            x[i], x[j] = xj, xi
            bad = False
            if i > 0 and abs(x[i - 1] - x[i]) <= 1:
                bad = True
            elif i + 1 < n and abs(x[i] - x[i + 1]) <= 1:
                bad = True
            elif j > 0 and abs(x[j - 1] - x[j]) <= 1:
                bad = True
            elif j + 1 < n and abs(x[j] - x[j + 1]) <= 1:
                bad = True
            if bad:
                x[i], x[j] = xi, xj
    else:
        for _ in range(12 * n):
            i = rng.randrange(n)
            b = (i // block) * block
            hi = b + block
            if hi > n:
                hi = n
            j = rng.randrange(b, hi)
            if i == j or x[i] == x[j]:
                continue
            xi, xj = x[i], x[j]
            x[i], x[j] = xj, xi
            bad = False
            if i > 0 and x[i - 1] == x[i]:
                bad = True
            elif i + 1 < n and x[i] == x[i + 1]:
                bad = True
            elif j > 0 and x[j - 1] == x[j]:
                bad = True
            elif j + 1 < n and x[j] == x[j + 1]:
                bad = True
            if bad:
                x[i], x[j] = xi, xj
    return x


# ---------------------------------------------------------------------------
# 3. Exact test statistics: ABA_rate, Kontoyiannis LZ entropy, T_asym
# ---------------------------------------------------------------------------

def encode_sequences(seqs: list[list]) -> tuple[list[str], dict]:
    vocab = sorted({x for s in seqs for x in s})
    sym2ch = {v: chr(200 + idx) for idx, v in enumerate(vocab)}
    encoded = ["".join(sym2ch[x] for x in s) for s in seqs]
    return encoded, sym2ch


def lz_entropy_encoded(parts: list[str]) -> float:
    """Exact Kontoyiannis / T-1805 entropy estimator (bits/symbol) on encoded strings."""
    if not parts:
        return math.nan
    s = "".join(p + chr(5000 + j) for j, p in enumerate(parts))
    n_len = len(s)
    total = 0.0
    n_sym = 0
    size = 1
    log2 = math.log2
    find = s.find
    for i in range(1, n_len):
        size = size - 1 if size > 1 else 1
        while i + size <= n_len and find(s[i : i + size], 0, i + size - 1) != -1:
            size += 1
        if ord(s[i]) < 5000:
            total += size / log2(i + 1)
            n_sym += 1
    return n_sym / total if total > 0.0 else math.nan


def aba_stats(seqs: list[list]) -> tuple[float, float, int, int]:
    """Return (pooled_rate, equal_seq_mean_rate, n_aba, n_triples)."""
    n_aba = 0
    n_triples = 0
    seq_rates = []
    for s in seqs:
        m = len(s) - 2
        if m <= 0:
            continue
        hits = sum(1 for i in range(1, len(s) - 1) if s[i - 1] == s[i + 1])
        n_aba += hits
        n_triples += m
        seq_rates.append(hits / m)
    pooled = n_aba / n_triples if n_triples > 0 else math.nan
    eq_mean = float(np.mean(seq_rates)) if seq_rates else math.nan
    return pooled, eq_mean, n_aba, n_triples


def bigram_cond_entropy(seqs: list[list]) -> float:
    """Empirical conditional entropy H(X_t | X_{t-1}) in bits/transition."""
    bi = Counter()
    uni = Counter()
    total = 0
    for s in seqs:
        for a, b in zip(s, s[1:]):
            bi[(a, b)] += 1
            uni[a] += 1
            total += 1
    if total == 0:
        return math.nan
    h = 0.0
    for (a, b), c in bi.items():
        h -= (c / total) * math.log2(c / uni[a])
    return h


def _shuffle_worker(args: tuple) -> tuple[float, float, float, float, list[int], list[str]]:
    seqs, day_indices, n_days, sym2ch, block, mode, iter_seed = args
    rng = random.Random(iter_seed)
    shuf_seqs = [constrained_block_shuffle(s, rng, block, mode) for s in seqs]
    day_aba = [0] * n_days
    n_aba = 0
    n_triples = 0
    seq_rates = []
    for s, d_i in zip(shuf_seqs, day_indices):
        m = len(s) - 2
        if m > 0:
            hits = sum(1 for i in range(1, len(s) - 1) if s[i - 1] == s[i + 1])
            day_aba[d_i] += hits
            n_aba += hits
            n_triples += m
            seq_rates.append(hits / m)
    p_r = n_aba / n_triples if n_triples > 0 else math.nan
    eq_r = float(np.mean(seq_rates)) if seq_rates else math.nan
    enc_s = ["".join(sym2ch[x] for x in s) for s in shuf_seqs]
    h_lz = lz_entropy_encoded(enc_s)
    h_bi = bigram_cond_entropy(shuf_seqs)
    return p_r, eq_r, h_lz, h_bi, day_aba, enc_s


def _lz_l1o_worker(args: tuple) -> tuple[str, float]:
    drop_label, keep_idx, enc_obs, enc_draws = args
    obs_sub = lz_entropy_encoded([enc_obs[i] for i in keep_idx])
    null_sub = float(np.mean([lz_entropy_encoded([d[i] for i in keep_idx]) for d in enc_draws]))
    return drop_label, null_sub - obs_sub


def evaluate_order(
    seq_records: list[dict],
    alphabet: str,
    mode: str,
    block: int = BLOCK_PRIMARY,
    n_shuf: int = N_SHUF,
    seed: int = SEED,
    workers: int = 0,
) -> dict:
    """Evaluate ABA_rate, LZ_gain, and bigram H against constrained block shuffles."""
    collapsed = []
    days_used = set()
    for rec in seq_records:
        raw = rec[alphabet]
        c = collapse_sequence(raw, mode)
        if len(c) >= MIN_COLLAPSED:
            collapsed.append((rec["day"], rec["seq_id"], c))
            days_used.add(rec["day"])

    seqs = [c for _, _, c in collapsed]
    n_sym = sum(len(s) for s in seqs)
    obs_aba, obs_aba_eq, n_aba, n_triples = aba_stats(seqs)
    if not seqs or n_triples == 0:
        return dict(
            n_seqs=len(seqs),
            n_days=len(days_used),
            n_sym=n_sym,
            n_triples=n_triples,
            n_aba=n_aba,
            supported=False,
        )

    days_sorted = sorted(days_used)
    day2idx = {d: i for i, d in enumerate(days_sorted)}
    day_indices = [day2idx[d] for d, _, _ in collapsed]
    n_days = len(days_sorted)

    enc_obs, sym2ch = encode_sequences(seqs)
    obs_lz = lz_entropy_encoded(enc_obs)
    obs_bi = bigram_cond_entropy(seqs)

    n_workers = workers if workers > 0 else min(8, os.cpu_count() or 1)
    jobs = [(seqs, day_indices, n_days, sym2ch, block, mode, seed * 100003 + k) for k in range(n_shuf)]
    if n_workers > 1 and n_shuf >= 50:
        with Pool(n_workers) as pool:
            results = pool.map(_shuffle_worker, jobs, chunksize=max(1, n_shuf // (n_workers * 4)))
    else:
        results = [_shuffle_worker(j) for j in jobs]

    null_aba = np.array([r[0] for r in results], dtype=float)
    null_aba_eq = np.array([r[1] for r in results], dtype=float)
    null_lz = np.array([r[2] for r in results], dtype=float)
    null_bi = np.array([r[3] for r in results], dtype=float)
    null_day_aba = np.array([r[4] for r in results], dtype=float)  # (n_shuf, n_days)

    aba_null_mean = float(null_aba.mean())
    aba_null_sd = float(null_aba.std(ddof=1)) if n_shuf > 1 else math.nan
    aba_excess = obs_aba - aba_null_mean
    aba_z = aba_excess / aba_null_sd if aba_null_sd > 0 else math.nan
    p_aba = (1 + int(np.sum(null_aba >= obs_aba - 1e-12))) / (n_shuf + 1)

    lz_null_mean = float(null_lz.mean())
    lz_null_sd = float(null_lz.std(ddof=1)) if n_shuf > 1 else math.nan
    lz_gain = lz_null_mean - obs_lz
    lz_z = lz_gain / lz_null_sd if lz_null_sd > 0 else math.nan
    p_lz = (1 + int(np.sum(null_lz <= obs_lz + 1e-12))) / (n_shuf + 1)

    bi_gain = float(null_bi.mean()) - obs_bi
    p_bi = (1 + int(np.sum(null_bi <= obs_bi + 1e-12))) / (n_shuf + 1)

    # Exact L1O for ABA across ALL n_shuf draws (O(n_days) via additive day counts)
    l1o_aba_min = math.inf
    worst_day_aba = ""
    l1o_lz_min = math.inf
    worst_day_lz = ""
    if n_days >= 2:
        obs_day_aba = np.zeros(n_days, dtype=float)
        obs_day_tri = np.zeros(n_days, dtype=float)
        for s, d_i in zip(seqs, day_indices):
            m = len(s) - 2
            if m > 0:
                obs_day_aba[d_i] += sum(1 for i in range(1, len(s) - 1) if s[i - 1] == s[i + 1])
                obs_day_tri[d_i] += m
        mean_null_day_aba = null_day_aba.mean(axis=0)
        day_aba_contrib = []
        for d_i, d in enumerate(days_sorted):
            rem_tri = n_triples - obs_day_tri[d_i]
            if rem_tri <= 0:
                continue
            ex_a = ((n_aba - obs_day_aba[d_i]) - (mean_null_day_aba.sum() - mean_null_day_aba[d_i])) / rem_tri
            day_aba_contrib.append((ex_a, d_i, d))
            if ex_a < l1o_aba_min:
                l1o_aba_min = float(ex_a)
                worst_day_aba = str(d)

        # Exact L1O for LZ using first 100 cached shuffle encodings across all days (in parallel)
        n_l1o = min(100, n_shuf)
        enc_draws = [results[k][5] for k in range(n_l1o)]
        # If many days (> 30), evaluate all top-10 largest/most-influential days; otherwise all days
        if n_days <= 30:
            cand_days = list(range(n_days))
        else:
            by_size = sorted(range(n_days), key=lambda di: -obs_day_tri[di])[:8]
            by_aba = [di for _, di, _ in sorted(day_aba_contrib)[:8]]
            cand_days = sorted(set(by_size) | set(by_aba))
        l1o_jobs = [
            (str(days_sorted[di]), [i for i, dj in enumerate(day_indices) if dj != di], enc_obs, enc_draws)
            for di in cand_days
        ]
        if n_workers > 1 and len(l1o_jobs) >= 4:
            with Pool(n_workers) as pool:
                l1o_res = pool.map(_lz_l1o_worker, l1o_jobs)
        else:
            l1o_res = [_lz_l1o_worker(j) for j in l1o_jobs]
        for d_lbl, ex_l in l1o_res:
            if ex_l < l1o_lz_min:
                l1o_lz_min = float(ex_l)
                worst_day_lz = d_lbl
    else:
        l1o_aba_min = l1o_lz_min = math.nan

    supported = (len(days_used) >= 5) and (n_sym >= 100) and (n_triples >= 80)
    return dict(
        supported=supported,
        n_seqs=len(seqs),
        n_days=len(days_used),
        n_sym=n_sym,
        n_triples=n_triples,
        n_aba=n_aba,
        obs_aba=obs_aba,
        obs_aba_eq=obs_aba_eq,
        null_aba=aba_null_mean,
        null_aba_eq=float(null_aba_eq.mean()),
        aba_excess=aba_excess,
        aba_z=aba_z,
        p_aba=p_aba,
        obs_lz=obs_lz,
        null_lz=lz_null_mean,
        lz_gain=lz_gain,
        lz_z=lz_z,
        p_lz=p_lz,
        obs_bi=obs_bi,
        bi_gain=bi_gain,
        p_bi=p_bi,
        l1o_aba_min=l1o_aba_min,
        worst_day_aba=worst_day_aba,
        l1o_lz_min=l1o_lz_min,
        worst_day_lz=worst_day_lz,
        null_aba_draws=null_aba,
        null_lz_draws=null_lz,
    )


def evaluate_direction(
    seq_records: list[dict],
    alphabet: str,
    mode: str,
    n_rev: int = N_REV,
    seed: int = SEED,
) -> dict:
    """Exact T-1805 forward-vs-backward bigram asymmetry with whole-day synchronous flips."""
    by_day: dict = defaultdict(list)
    n_seqs = 0
    n_sym = 0
    for rec in seq_records:
        c = collapse_sequence(rec[alphabet], mode)
        if len(c) >= MIN_COLLAPSED:
            by_day[rec["day"]].append(c)
            n_seqs += 1
            n_sym += len(c)

    days = sorted(by_day)
    n_days = len(days)
    if n_days == 0:
        return dict(supported=False, n_days=0, n_seqs=0, n_sym=0, n_trans=0)

    day_idx = {d: i for i, d in enumerate(days)}
    diff_mat: dict[tuple, np.ndarray] = {}
    weights: Counter = Counter()
    n_trans = 0
    for d in days:
        j = day_idx[d]
        for s in by_day[d]:
            for a, b in zip(s, s[1:]):
                if a == b:
                    continue
                pair = (a, b) if a < b else (b, a)
                if pair not in diff_mat:
                    diff_mat[pair] = np.zeros(n_days, dtype=float)
                diff_mat[pair][j] += 1.0 if a < b else -1.0
                weights[pair] += 1
                n_trans += 1

    if not diff_mat:
        return dict(supported=False, n_days=n_days, n_seqs=n_seqs, n_sym=n_sym, n_trans=0)

    pairs = sorted(diff_mat)
    M = np.vstack([diff_mat[p] for p in pairs])  # (P, D)
    W = np.array([weights[p] for p in pairs], dtype=float)  # (P,)

    obs_sum = M.sum(axis=1)
    t_obs = float(np.sum((obs_sum ** 2) / W))

    rng = np.random.default_rng(seed)
    signs = rng.choice((-1.0, 1.0), size=(n_days, n_rev))
    proj = M @ signs  # (P, n_rev)
    t_null = np.sum((proj ** 2) / W[:, None], axis=0)
    p_dir = (1 + int(np.sum(t_null >= t_obs - 1e-12))) / (n_rev + 1)

    # Leave-one-day-out p_dir check
    l1o_max_p = 0.0
    l1o_min_p = 1.0
    most_inf_day = ""
    if n_days >= 2:
        for drop_i, drop_d in enumerate(days):
            keep = [k for k in range(n_days) if k != drop_i]
            # Recompute exact pair weights excluding dropped day
            w_sub = np.zeros(len(pairs), dtype=float)
            for p_idx, pair in enumerate(pairs):
                # Re-count transitions on remaining days for exactness
                pass
            # Faster exact recompute directly from by_day
            dm_sub: dict[tuple, np.ndarray] = {}
            wt_sub: Counter = Counter()
            for ki, dk in enumerate(days):
                if dk == drop_d:
                    continue
                pos = ki if ki < drop_i else ki - 1
                for s in by_day[dk]:
                    for a, b in zip(s, s[1:]):
                        if a == b:
                            continue
                        pr = (a, b) if a < b else (b, a)
                        if pr not in dm_sub:
                            dm_sub[pr] = np.zeros(n_days - 1, dtype=float)
                        dm_sub[pr][pos] += 1.0 if a < b else -1.0
                        wt_sub[pr] += 1
            if not dm_sub:
                continue
            ps = sorted(dm_sub)
            Ms = np.vstack([dm_sub[p] for p in ps])
            Ws = np.array([wt_sub[p] for p in ps], dtype=float)
            to_s = float(np.sum((Ms.sum(axis=1) ** 2) / Ws))
            sn_s = signs[keep, :]
            tn_s = np.sum(((Ms @ sn_s) ** 2) / Ws[:, None], axis=0)
            p_s = (1 + int(np.sum(tn_s >= to_s - 1e-12))) / (n_rev + 1)
            if p_s > l1o_max_p:
                l1o_max_p = p_s
                most_inf_day = str(drop_d)
            if p_s < l1o_min_p:
                l1o_min_p = p_s
    else:
        l1o_max_p = l1o_min_p = p_dir

    # Top 3 asymmetric pairs for transparent reporting
    pair_contribs = sorted(
        (
            (float((obs_sum[i] ** 2) / W[i]), pairs[i], int((W[i] + obs_sum[i]) / 2), int((W[i] - obs_sum[i]) / 2))
            for i in range(len(pairs))
        ),
        reverse=True,
    )[:3]

    return dict(
        supported=(n_days >= 5 and n_sym >= 100),
        n_days=n_days,
        n_seqs=n_seqs,
        n_sym=n_sym,
        n_trans=n_trans,
        t_obs=t_obs,
        t_null_mean=float(t_null.mean()),
        p_dir=p_dir,
        l1o_p_range=(l1o_min_p, l1o_max_p),
        most_inf_day=most_inf_day,
        top_pairs=pair_contribs,
    )


# ---------------------------------------------------------------------------
# 4. Collection loaders (S782M, S28V .xlsx native parser, S03, S19A, S04)
# ---------------------------------------------------------------------------

def _extract_ici_gaps(row: dict, n_clicks: int, prefix: str = "ICI") -> list[float] | None:
    gaps = []
    for k in range(1, n_clicks):
        val = row.get(f"{prefix}{k}", "")
        if val is None or str(val).strip() in ("", "NA", "NaN", "nan"):
            return None
        g = float(val)
        if not math.isfinite(g) or g <= 0.0:
            return None
        gaps.append(g)
    return gaps


def _audit_and_pack_sequences(
    grouped_codas: dict[tuple, list[dict]],
    chrono_seed: int = SEED,
) -> tuple[list[dict], Counter, list[tuple]]:
    """Apply MIN_RAW and T-1459 chronological sort guard before scoring."""
    recon = Counter()
    kept = []
    excluded_days = []
    rng = np.random.default_rng(chrono_seed)

    for key in sorted(grouped_codas):
        codas = grouped_codas[key]
        recon["groups_total"] += 1
        recon["codas_in_groups"] += len(codas)
        if len(codas) < MIN_RAW:
            recon["drop_lt_20_codas"] += 1
            continue
        counts = [c["n_clicks"] for c in codas]
        ratio = chronological_audit_ratio(counts, rng)
        if math.isfinite(ratio) and ratio < 0.50:
            recon["drop_sorted_artifact"] += 1
            excluded_days.append((key, len(codas), round(ratio, 3)))
            continue
        recon["retained_groups"] += 1
        recon["retained_codas"] += len(codas)
        kept.append(
            dict(
                seq_id=key,
                day=codas[0]["day"],
                sub=codas[0].get("sub", ""),
                COUNT=counts,
                RHYTHM_DET=[c["rhythm"] for c in codas],
                chrono_ratio=ratio,
            )
        )
    return kept, recon, excluded_days


def load_s782m(path: Path) -> tuple[list[dict], list[dict], Counter, list[tuple]]:
    """Load S782M Mediterranean codas (clean rows, ordered by codanum)."""
    recon = Counter()
    by_day: dict[tuple, list[dict]] = defaultdict(list)
    by_file: dict[tuple, list[dict]] = defaultdict(list)

    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            recon["raw_rows"] += 1
            if r.get("codacontam") != "clean":
                recon["drop_not_clean"] += 1
                continue
            try:
                n = int(float(r["nclicks"]))
                cnum = int(float(r["codanum"]))
            except (ValueError, TypeError):
                recon["drop_bad_num"] += 1
                continue
            if n < 3:
                recon["drop_lt3_clicks"] += 1
                continue
            gaps = _extract_ici_gaps(r, n, prefix="ICI")
            if gaps is None:
                recon["drop_bad_ici"] += 1
                continue
            day_str = str(r["date"]).strip()
            loc = str(r["loc"]).strip()
            dialect = str(r.get("dialectname", "")).strip()
            fname = str(r.get("file", "")).strip()
            item = dict(
                order=cnum,
                day=(loc, day_str),
                sub=dialect,
                n_clicks=n,
                rhythm=rhythm_det_symbol(n, gaps),
            )
            by_day[(loc, day_str)].append(item)
            by_file[(loc, day_str, fname)].append(item)
            recon["valid_codas"] += 1

    for seq in by_day.values():
        seq.sort(key=lambda x: x["order"])
    for seq in by_file.values():
        seq.sort(key=lambda x: x["order"])

    day_seqs, d_rec, d_excl = _audit_and_pack_sequences(by_day, chrono_seed=SEED + 1)
    file_seqs, f_rec, _ = _audit_and_pack_sequences(by_file, chrono_seed=SEED + 2)
    recon.update({f"day_{k}": v for k, v in d_rec.items()})
    recon.update({f"file_{k}": v for k, v in f_rec.items()})
    return day_seqs, file_seqs, recon, d_excl


def _col_letters_to_idx(col_ref: str) -> int:
    col = 0
    for ch in col_ref:
        if "A" <= ch <= "Z":
            col = col * 26 + (ord(ch) - ord("A") + 1)
        else:
            break
    return col - 1


def _read_xlsx_sheet(path: Path, target_sheet: str) -> list[dict[str, str]]:
    """Zero-dependency standard-library XLSX reader for a named worksheet."""
    ns_main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    ns_rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    with zipfile.ZipFile(path) as zf:
        # Shared strings
        shared: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root.findall(f"{{{ns_main}}}si"):
                parts = [t.text or "" for t in si.iter(f"{{{ns_main}}}t")]
                shared.append("".join(parts))

        # Resolve target_sheet -> target XML path
        wb = ET.fromstring(zf.read("xl/workbook.xml"))
        rid = None
        for sh in wb.iter(f"{{{ns_main}}}sheet"):
            if sh.attrib.get("name") == target_sheet:
                rid = sh.attrib.get(f"{{{ns_rel}}}id")
                break
        if rid is None:
            raise ValueError(f"Sheet {target_sheet!r} not found in {path}")

        rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        target_xml = None
        for rel in rels:
            if rel.attrib.get("Id") == rid:
                t = rel.attrib["Target"].lstrip("/")
                target_xml = t if t.startswith("xl/") else f"xl/{t}"
                break
        if target_xml is None:
            raise ValueError(f"Relationship {rid} not found in {path}")

        rows_raw: list[dict[int, str]] = []
        with zf.open(target_xml) as f:
            for event, elem in ET.iterparse(f, events=("end",)):
                if elem.tag == f"{{{ns_main}}}row":
                    row_map: dict[int, str] = {}
                    for c in elem:
                        if c.tag != f"{{{ns_main}}}c":
                            continue
                        ref = c.attrib.get("r", "")
                        ci = _col_letters_to_idx(ref) if ref else len(row_map)
                        ctype = c.attrib.get("t", "")
                        if ctype == "s":
                            v_el = c.find(f"{{{ns_main}}}v")
                            val = shared[int(v_el.text)] if v_el is not None and v_el.text is not None else ""
                        elif ctype == "inlineStr":
                            val = "".join(t.text or "" for t in c.iter(f"{{{ns_main}}}t"))
                        else:
                            v_el = c.find(f"{{{ns_main}}}v")
                            val = v_el.text if v_el is not None and v_el.text is not None else ""
                        row_map[ci] = val
                    rows_raw.append(row_map)
                    elem.clear()

    if not rows_raw:
        return []
    header_map = rows_raw[0]
    max_col = max(header_map) + 1
    headers = [header_map.get(i, "").strip() for i in range(max_col)]
    out = []
    for rm in rows_raw[1:]:
        d = {headers[i]: rm.get(i, "") for i in range(max_col) if headers[i]}
        out.append(d)
    return out


def load_s28v(path: Path) -> tuple[list[dict], list[dict], list[dict], Counter, list[tuple]]:
    """Load S28V FULL sheet: primary 2018-2020 + sensitivities 1981-1995 and 2011-2012."""
    recon = Counter()
    rows = _read_xlsx_sheet(path, "FULL")
    by_day_2018: dict[tuple, list[dict]] = defaultdict(list)
    by_day_early: dict[tuple, list[dict]] = defaultdict(list)
    by_day_2011: dict[tuple, list[dict]] = defaultdict(list)

    for row_idx, r in enumerate(rows, 2):
        recon["raw_rows"] += 1
        y_str = r.get("Year", "").strip()
        m_str = r.get("Month", "").strip()
        d_str = r.get("Day", "").strip()
        n_str = r.get("NumClicks", "").strip()
        if not (y_str and m_str and d_str and n_str):
            recon["drop_missing_fields"] += 1
            continue
        try:
            year = int(float(y_str))
            month = int(float(m_str))
            day = int(float(d_str))
            n = int(float(n_str))
        except ValueError:
            recon["drop_bad_num"] += 1
            continue
        if n < 3:
            recon["drop_lt3_clicks"] += 1
            continue
        gaps = _extract_ici_gaps(r, n, prefix="ICI")
        if gaps is None:
            recon["drop_bad_ici"] += 1
            continue
        loc = r.get("LocName", "").strip() or "no_place"
        date_iso = f"{year:04d}-{month:02d}-{day:02d}"
        unit = (r.get("FVUnit", "") or r.get("SGUnit", "")).strip()
        item = dict(
            order=row_idx,
            day=(loc, date_iso),
            sub=unit,
            n_clicks=n,
            rhythm=rhythm_det_symbol(n, gaps),
        )
        if 2018 <= year <= 2020:
            by_day_2018[(loc, date_iso)].append(item)
            recon["valid_2018_2020"] += 1
        elif 1981 <= year <= 1995:
            by_day_early[(loc, date_iso)].append(item)
            recon["valid_1981_1995"] += 1
        elif 2011 <= year <= 2012:
            by_day_2011[(loc, date_iso)].append(item)
            recon["valid_2011_2012"] += 1
        elif 2005 <= year <= 2010:
            recon["excl_2005_2010_sorted_period"] += 1
        else:
            recon["excl_2014_2016_or_other"] += 1

    s18, r18, ex18 = _audit_and_pack_sequences(by_day_2018, chrono_seed=SEED + 10)
    s81, r81, _ = _audit_and_pack_sequences(by_day_early, chrono_seed=SEED + 11)
    s11, r11, _ = _audit_and_pack_sequences(by_day_2011, chrono_seed=SEED + 12)
    recon.update({f"y2018_{k}": v for k, v in r18.items()})
    recon.update({f"y1981_{k}": v for k, v in r81.items()})
    recon.update({f"y2011_{k}": v for k, v in r11.items()})
    return s18, s81, s11, recon, ex18


def _num_suffix(s: str) -> tuple[str, int]:
    m = re.search(r"(\d+)$", str(s).strip())
    if not m:
        return (str(s), 0)
    return (str(s)[: m.start()], int(m.group(1)))


def load_s03(path: Path) -> tuple[list[dict], Counter, list[tuple]]:
    """Load S03 Galápagos codas ordered by numeric codanum within date."""
    recon = Counter()
    by_day: dict[tuple, list[dict]] = defaultdict(list)

    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        ici_cols = sorted(
            [c for c in (reader.fieldnames or []) if re.fullmatch(r"ICI\d+", c)],
            key=lambda c: int(c[3:]),
        )
        for row_idx, r in enumerate(reader, 2):
            recon["raw_rows"] += 1
            day_str = str(r.get("date", "")).strip()
            if not day_str:
                recon["drop_missing_date"] += 1
                continue
            gaps = []
            for c in ici_cols:
                v = r.get(c, "")
                if v is None or str(v).strip() in ("", "NA", "0", "0.0"):
                    continue
                g = float(v)
                if math.isfinite(g) and g > 0.0:
                    gaps.append(g)
            # Re-verify strictly contiguous ICI1..ICI_{n-1}
            n = len(gaps) + 1
            if n < 3:
                recon["drop_lt3_clicks"] += 1
                continue
            strict_gaps = _extract_ici_gaps(r, n, prefix="ICI")
            if strict_gaps is None:
                recon["drop_noncontiguous_ici"] += 1
                continue
            pref, cnum = _num_suffix(r.get("codanum", str(row_idx)))
            by_day[(day_str, pref)].append(
                dict(
                    order=(cnum, row_idx),
                    day=day_str,
                    sub=pref,
                    n_clicks=n,
                    rhythm=rhythm_det_symbol(n, strict_gaps),
                )
            )
            recon["valid_codas"] += 1

    for seq in by_day.values():
        seq.sort(key=lambda x: x["order"])
    seqs, rec, excl = _audit_and_pack_sequences(by_day, chrono_seed=SEED + 20)
    recon.update({f"day_{k}": v for k, v in rec.items()})
    return seqs, recon, excl


def _parse_s19a_date(text: str) -> str:
    d, m, y = str(text).strip().replace("/", "-").split("-")
    for k, v in HEBREW_MONTHS.items():
        if m.startswith(k):
            m_num = int(v)
            break
    else:
        m_num = int(m)
    return f"{int(y):04d}-{m_num:02d}-{int(d):02d}"


def load_s19a(path: Path) -> tuple[list[dict], list[dict], list[dict], Counter]:
    """Load S19A (14 parsed dates, one richest tag/date, excl sw133b): by_whale, focal_only, all_pooled."""
    recon = Counter()
    raw = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row_idx, r in enumerate(csv.DictReader(f), 2):
            recon["raw_rows"] += 1
            tag = r["Tag"].strip()
            if tag == "sw133b":
                recon["drop_sw133b"] += 1
                continue
            day = _parse_s19a_date(r["Date"])
            raw.append((day, tag, row_idx, r))

    # Select richest tag per parsed calendar date (matching T-1805 score.py)
    tag_counts = Counter((day, tag) for day, tag, _, _ in raw)
    best_tag: dict[str, str] = {}
    for (day, tag), cnt in sorted(tag_counts.items()):
        if day not in best_tag or cnt > tag_counts[(day, best_tag[day])]:
            best_tag[day] = tag
    recon["parsed_dates"] = len(best_tag)

    by_whale: dict[tuple, list[dict]] = defaultdict(list)
    by_focal: dict[tuple, list[dict]] = defaultdict(list)
    by_pooled: dict[tuple, list[dict]] = defaultdict(list)

    for day, tag, row_idx, r in raw:
        if tag != best_tag[day]:
            recon["drop_second_tag_same_day"] += 1
            continue
        try:
            n = int(float(r["nClicks"]))
            tsto = float(r["TsTo"])
        except (ValueError, TypeError):
            recon["drop_bad_num"] += 1
            continue
        if n < 3 or not math.isfinite(tsto):
            recon["drop_lt3_or_bad_time"] += 1
            continue
        gaps = _extract_ici_gaps(r, n, prefix="ICI")
        if gaps is None:
            recon["drop_bad_ici"] += 1
            continue
        whale = str(r.get("Whale", "")).strip()
        focal = str(r.get("Focal", "")).strip() in ("1", "1.0", "TRUE", "True", "true")
        rec_name = str(r.get("REC", "")).strip()
        item = dict(
            order=(tsto, row_idx),
            day=day,
            sub=tag,
            n_clicks=n,
            rhythm=rhythm_det_symbol(n, gaps),
        )
        if whale and whale != "NA":
            by_whale[(day, whale)].append(item)
        if focal:
            by_focal[(day, tag)].append(item)
        by_pooled[(day, tag)].append(item)
        recon["valid_selected_codas"] += 1

    for grp in (by_whale, by_focal, by_pooled):
        for seq in grp.values():
            seq.sort(key=lambda x: x["order"])

    s_whale, r_w, _ = _audit_and_pack_sequences(by_whale, chrono_seed=SEED + 30)
    s_focal, r_f, _ = _audit_and_pack_sequences(by_focal, chrono_seed=SEED + 31)
    s_pool, r_p, _ = _audit_and_pack_sequences(by_pooled, chrono_seed=SEED + 32)
    recon.update({f"whale_{k}": v for k, v in r_w.items()})
    recon.update({f"focal_{k}": v for k, v in r_f.items()})
    recon.update({f"pooled_{k}": v for k, v in r_p.items()})
    return s_whale, s_focal, s_pool, recon


def load_s04(paths: dict[str, Path]) -> tuple[list[dict], list[dict], list[dict], Counter]:
    """Load S04 May 2018 launch worksheets (17 valid non-blank sheets)."""
    import xlrd

    recon = Counter()
    by_whale: dict[tuple, list[dict]] = defaultdict(list)
    by_focal: dict[tuple, list[dict]] = defaultdict(list)
    by_pooled: dict[tuple, list[dict]] = defaultdict(list)

    s04_keys = sorted(k for k in paths if k.startswith("S04/"))
    for rel in s04_keys:
        fname = Path(rel).name
        if fname in S04_SKIP_SHEETS:
            recon["skip_sheet_per_33"] += 1
            continue
        tag = fname.split("_")[0]
        day = "2018-05-20" if tag.startswith("sw140") else "2018-05-23"
        clip_id = fname[:-4]
        wb = xlrd.open_workbook(paths[rel])
        sh = wb.sheet_by_index(0)
        headers = [str(sh.cell_value(0, c)).strip() for c in range(sh.ncols)]
        c_size = headers.index("Coda size")
        c_focal = headers.index("Focal")
        # Click columns start at first numeric click arrival column (typically col 5 or "Click 1")
        click_cols = [
            i for i, h in enumerate(headers) if re.fullmatch(r"Click\s*\d+|C\d+|T\d+", h, re.I)
        ]
        if not click_cols:
            # Fallback matching closing.py / S04 standard layout: columns after IPI [ms]
            c_ipi = next(i for i, h in enumerate(headers) if "IPI" in h.upper())
            click_cols = list(range(c_ipi + 1, sh.ncols))

        for r_i in range(1, sh.nrows):
            recon["raw_rows"] += 1
            sz_val = sh.cell_value(r_i, c_size)
            if sz_val == "" or sz_val is None:
                continue
            n = int(round(float(sz_val)))
            if n < 3:
                recon["drop_lt3_clicks"] += 1
                continue
            times = []
            for cc in click_cols[:n]:
                v = sh.cell_value(r_i, cc)
                if v == "" or v is None:
                    break
                times.append(float(v))
            if len(times) != n:
                recon["drop_bad_clicks"] += 1
                continue
            gaps = [times[k + 1] - times[k] for k in range(n - 1)]
            if any(not math.isfinite(g) or g <= 0.0 for g in gaps):
                recon["drop_nonpos_gap"] += 1
                continue
            f_val = str(sh.cell_value(r_i, c_focal)).strip()
            if f_val == "":
                continue
            is_focal = f_val in ("1", "1.0", "TRUE", "True", "true")
            role = "focal" if is_focal else "nonfocal"
            item = dict(
                order=(times[0], r_i),
                day=day,
                sub=clip_id,
                n_clicks=n,
                rhythm=rhythm_det_symbol(n, gaps),
            )
            by_whale[(day, clip_id, role)].append(item)
            if is_focal:
                by_focal[(day, clip_id)].append(item)
            by_pooled[(day, clip_id)].append(item)
            recon["valid_codas"] += 1

    for grp in (by_whale, by_focal, by_pooled):
        for seq in grp.values():
            seq.sort(key=lambda x: x["order"])

    s_w, r_w, _ = _audit_and_pack_sequences(by_whale, chrono_seed=SEED + 40)
    s_f, r_f, _ = _audit_and_pack_sequences(by_focal, chrono_seed=SEED + 41)
    s_p, r_p, _ = _audit_and_pack_sequences(by_pooled, chrono_seed=SEED + 42)
    recon.update({f"whale_{k}": v for k, v in r_w.items()})
    recon.update({f"focal_{k}": v for k, v in r_f.items()})
    recon.update({f"pooled_{k}": v for k, v in r_p.items()})
    return s_w, s_f, s_p, recon


# ---------------------------------------------------------------------------
# 5. Pre-scoring synthetic self-tests (Section 6)
# ---------------------------------------------------------------------------

def _make_synthetic_records(world: str, n_days: int = 15, seq_len: int = 120, seed: int = 99) -> list[dict]:
    rng = random.Random(seed)
    # Alphabet of 6 well-separated counts (gap >= 2 so strict_no_pm1 keeps them all cleanly!)
    syms = [3, 5, 7, 9, 11, 13]
    recs = []
    for d in range(n_days):
        seq = [rng.choice(syms)]
        while len(seq) < seq_len:
            prev = seq[-1]
            cands = [s for s in syms if abs(s - prev) > 1]
            if world == "aba" and len(seq) >= 2 and rng.random() < 0.45:
                nxt = seq[-2]
                if abs(nxt - prev) > 1:
                    seq.append(nxt)
                    continue
            elif world == "directed" and rng.random() < 0.20:
                idx = syms.index(prev)
                nxt = syms[(idx + 1) % len(syms)]
                if abs(nxt - prev) > 1:
                    seq.append(nxt)
                    continue
            seq.append(rng.choice(cands))
        recs.append(dict(seq_id=f"D{d:02d}", day=f"2026-01-{d+1:02d}", COUNT=seq, RHYTHM_DET=[(c, "E") for c in seq]))
    return recs


def run_self_tests() -> None:
    print("Running pre-scoring synthetic self-tests (T-1852)...")

    # Test 1: Exact MCMC block-shuffle invariants
    rng_t = random.Random(1234)
    sample = [3, 7, 5, 11, 3, 9, 5, 13, 7, 3, 11, 5, 9, 3, 7, 13, 5, 9, 11, 3, 7, 11, 5, 9]
    for mode in ("strict_no_pm1", "no_repeat"):
        col = collapse_sequence(sample, mode)
        for _ in range(500):
            sh = constrained_block_shuffle(col, rng_t, BLOCK_PRIMARY, mode)
            assert len(sh) == len(col)
            # Check exact multiset preserved in every block
            for b in range(0, len(col), BLOCK_PRIMARY):
                assert Counter(sh[b : b + BLOCK_PRIMARY]) == Counter(col[b : b + BLOCK_PRIMARY])
            # Check zero forbidden adjacent pairs
            for a, b in zip(sh, sh[1:]):
                assert not _forbid_adj(a, b, mode), f"Forbidden pair ({a},{b}) in {mode}"
    print("  [PASS] Test 1: MCMC block-shuffle exact multiset & adjacency invariants (500 draws x 2 modes)")

    # Tests 2, 3: Worlds A (ABA reversible) & B (Directed cycle)
    for label, wname in [
        ("World A (symmetric ABA return)", "aba"),
        ("World B (directed cycle A->B->C)", "directed"),
    ]:
        recs = _make_synthetic_records(wname, n_days=15, seq_len=120, seed=100 + len(wname))
        ord_res = evaluate_order(recs, "COUNT", "strict_no_pm1", block=BLOCK_PRIMARY, n_shuf=300, seed=SEED)
        dir_res = evaluate_direction(recs, "COUNT", "strict_no_pm1", n_rev=5000, seed=SEED)
        print(
            f"  [{label}] ABA={ord_res['obs_aba']:.3f} vs {ord_res['null_aba']:.3f} (p={ord_res['p_aba']:.4f}) | "
            f"LZ_gain={ord_res['lz_gain']:+.4f} (p={ord_res['p_lz']:.4f}) | "
            f"T_asym={dir_res['t_obs']:.1f} vs {dir_res['t_null_mean']:.1f} (p_dir={dir_res['p_dir']:.4f})"
        )
        if wname == "aba":
            assert ord_res["aba_excess"] > 0 and ord_res["p_aba"] <= 0.01
            assert ord_res["lz_gain"] > 0 and ord_res["p_lz"] <= 0.01
            assert dir_res["p_dir"] > 0.05
        elif wname == "directed":
            assert ord_res["lz_gain"] > 0 and ord_res["p_lz"] <= 0.01
            assert dir_res["p_dir"] <= 0.01

    # Test 4: World C (pure Markov-0 null calibrated: 5 order runs + 100 direction Type-I calibration runs)
    null_aba_ex, null_lz_g = [], []
    false_pos_order = 0
    for r_i in range(5):
        recs = _make_synthetic_records("null", n_days=15, seq_len=120, seed=200 + r_i)
        ord_res = evaluate_order(recs, "COUNT", "strict_no_pm1", block=BLOCK_PRIMARY, n_shuf=200, seed=SEED + r_i)
        null_aba_ex.append(ord_res["aba_excess"])
        null_lz_g.append(ord_res["lz_gain"])
        if ord_res["p_aba"] <= 0.01 and ord_res["p_lz"] <= 0.01:
            false_pos_order += 1
    dir_null_ps = []
    for r_i in range(100):
        recs = _make_synthetic_records("null", n_days=15, seq_len=120, seed=1000 + r_i)
        dir_res = evaluate_direction(recs, "COUNT", "strict_no_pm1", n_rev=1000, seed=2000 + r_i)
        dir_null_ps.append(dir_res["p_dir"])
    dir_null_arr = np.array(dir_null_ps)
    fp_dir_01 = int(np.sum(dir_null_arr <= 0.01))
    print(
        f"  [World C (pure null)] 5x order: mean ABA_excess={np.mean(null_aba_ex):+.4f}, "
        f"mean LZ_gain={np.mean(null_lz_g):+.4f}, false_pos_order={false_pos_order}/5 | "
        f"100x dir: mean_p={dir_null_arr.mean():.3f}, p<=0.01: {fp_dir_01}/100"
    )
    assert abs(float(np.mean(null_aba_ex))) < 0.015 and abs(float(np.mean(null_lz_g))) < 0.015
    assert false_pos_order == 0 and 0.40 <= float(dir_null_arr.mean()) <= 0.60 and fp_dir_01 <= 4
    print("  [PASS] Tests 2, 3, 4: Synthetic Worlds A, B, C behaved as specified")

    # Test 5: Chronological sort detector (World D)
    rng_d = np.random.default_rng(42)
    sorted_caught = 0
    random_flagged = 0
    for _ in range(30):
        raw_c = rng_d.integers(3, 11, size=60).tolist()
        if chronological_audit_ratio(sorted(raw_c), rng_d, n_perm=100) < 0.50:
            sorted_caught += 1
        if chronological_audit_ratio(raw_c, rng_d, n_perm=100) < 0.50:
            random_flagged += 1
    assert sorted_caught == 30 and random_flagged == 0, (sorted_caught, random_flagged)
    print(f"  [PASS] Test 5: Chronological sort detector caught {sorted_caught}/30 sorted and flagged {random_flagged}/30 random")
    print("All self-tests passed.")


# ---------------------------------------------------------------------------
# 6. Frozen verdict evaluators & printers
# ---------------------------------------------------------------------------

def print_order_block(title: str, res: dict) -> None:
    print(f"\n--- {title} ---")
    if not res.get("n_seqs"):
        print("  No qualifying sequences.")
        return
    sup = "SUPPORTED" if res["supported"] else "INSUFFICIENT SUPPORT"
    print(f"  Status / counts  : {sup} | seqs={res['n_seqs']}, days={res['n_days']}, symbols={res['n_sym']}, triples={res['n_triples']}")
    print(
        f"  A-B-A return     : obs={res['obs_aba']:.4f} ({res['n_aba']}/{res['n_triples']}, eq-seq={res['obs_aba_eq']:.4f}) "
        f"vs null={res['null_aba']:.4f} | excess={res['aba_excess']:+.4f} (z={res['aba_z']:+.2f}, p={res['p_aba']:.4f})"
    )
    print(
        f"  LZ entropy       : obs={res['obs_lz']:.4f} vs null={res['null_lz']:.4f} | "
        f"gain={res['lz_gain']:+.4f} bits (z={res['lz_z']:+.2f}, p={res['p_lz']:.4f}) | bigram_gain={res['bi_gain']:+.4f} (p={res['p_bi']:.4f})"
    )
    print(
        f"  Leave-one-day-out: min ABA_excess={res['l1o_aba_min']:+.4f} (drop {res['worst_day_aba']}) | "
        f"min LZ_gain={res['l1o_lz_min']:+.4f} (drop {res['worst_day_lz']})"
    )


def print_dir_block(title: str, res: dict) -> None:
    print(f"\n--- {title} ---")
    if not res.get("n_trans"):
        print("  No qualifying transitions.")
        return
    sup = "SUPPORTED" if res["supported"] else "INSUFFICIENT SUPPORT"
    print(
        f"  Status / counts  : {sup} | days={res['n_days']}, seqs={res['n_seqs']}, symbols={res['n_sym']}, transitions={res['n_trans']}"
    )
    print(
        f"  Whole-day T_asym : obs={res['t_obs']:.2f} vs null_mean={res['t_null_mean']:.2f} | "
        f"p_dir={res['p_dir']:.4f} | L1O p range=[{res['l1o_p_range'][0]:.4f}, {res['l1o_p_range'][1]:.4f}] (most inf: {res['most_inf_day']})"
    )
    top_str = ", ".join(f"{pr}: {fwd} vs {bwd} (T={c:.1f})" for c, pr, fwd, bwd in res["top_pairs"])
    print(f"  Top asym pairs   : {top_str}")


def run_all(data_dir: Path) -> None:
    paths = verify_all_inputs(data_dir)
    print("SHA-256 verification passed for all 31 pinned inputs.")

    # Load all collections with pre-scoring chronological audit
    s782_day, s782_file, r782, ex782 = load_s782m(paths["S782M/mediterranean_codas.csv"])
    s28_18, s28_81, s28_11, r28, ex28 = load_s28v(paths["S28V/rsos211737_si_002.xlsx"])
    s03_day, r03, ex03 = load_s03(paths["S03/codasp.galapagos.20260423.csv"])
    s19_w, s19_f, s19_p, r19 = load_s19a(paths["S19A/dswp-2014-2016-retagged-maor-2025.csv"])
    s04_w, s04_f, s04_p, r04 = load_s04(paths)

    print("\n================ 0. CHRONOLOGICAL SORT AUDIT & RECONCILIATION ================")
    print("S782M Mediterranean :", dict(r782))
    print("  Excluded sorted days (down/shuf < 0.50):", ex782)
    print("S28V Caribbean      :", dict(r28))
    print("  Excluded sorted 2018-2020 days:", ex28)
    print("S03 Galápagos       :", dict(r03))
    print("  Excluded sorted days:", ex03)
    print("S19A Dominica (14d) :", dict(r19))
    print("S04 May 2018        :", dict(r04))

    # =========================================================================
    # 1. PRIMARY TEST 1: Order & A-B-A return (COUNT, strict_no_pm1, BLOCK=10)
    # =========================================================================
    print("\n================ 1. PRIMARY TEST 1: ORDER & A-B-A (COUNT, strict_no_pm1, BLOCK=10) ================")
    indep_colls = [
        ("S782M Mediterranean (by day)", s782_day),
        ("S28V Caribbean 2018-2020 (by day)", s28_18),
        ("S03 Galápagos (by day)", s03_day),
    ]
    prim_res = {}
    for idx, (name, seqs) in enumerate(indep_colls):
        res = evaluate_order(seqs, "COUNT", "strict_no_pm1", block=BLOCK_PRIMARY, n_shuf=N_SHUF, seed=SEED + 100 + idx)
        prim_res[name] = res
        print_order_block(f"PRIMARY 1 · {name}", res)

    # Equal-collection pooled summary across supported independent non-Pacific collections
    sup_names = [nm for nm, r in prim_res.items() if r["supported"]]
    print(f"\nSupported independent non-Pacific collections: {len(sup_names)}/{len(indep_colls)} ({sup_names})")
    if sup_names:
        obs_aba_pool = float(np.mean([prim_res[nm]["obs_aba"] for nm in sup_names]))
        null_aba_pool = np.mean([prim_res[nm]["null_aba_draws"] for nm in sup_names], axis=0)
        aba_ex_pool = obs_aba_pool - float(null_aba_pool.mean())
        p_aba_pool = (1 + int(np.sum(null_aba_pool >= obs_aba_pool - 1e-12))) / (N_SHUF + 1)

        obs_lz_pool = float(np.mean([prim_res[nm]["obs_lz"] for nm in sup_names]))
        null_lz_pool = np.mean([prim_res[nm]["null_lz_draws"] for nm in sup_names], axis=0)
        lz_gain_pool = float(null_lz_pool.mean()) - obs_lz_pool
        p_lz_pool = (1 + int(np.sum(null_lz_pool <= obs_lz_pool + 1e-12))) / (N_SHUF + 1)

        indiv_pass = sum(
            1
            for nm in sup_names
            if prim_res[nm]["aba_excess"] > 0
            and prim_res[nm]["lz_gain"] > 0
            and prim_res[nm]["p_aba"] <= 0.025
            and prim_res[nm]["p_lz"] <= 0.025
        )
        l1o_ok = all(prim_res[nm]["l1o_aba_min"] > 0 and prim_res[nm]["l1o_lz_min"] > 0 for nm in sup_names)
        print(
            f"  POOLED EQUAL-COLLECTION ({len(sup_names)} collections): "
            f"ABA excess={aba_ex_pool:+.4f} (p={p_aba_pool:.4f}) | "
            f"LZ gain={lz_gain_pool:+.4f} bits (p={p_lz_pool:.4f}) | "
            f"indiv pass={indiv_pass}/{len(sup_names)} | all L1O > 0: {l1o_ok}"
        )
        need_indiv = 2 if len(sup_names) >= 2 else 1
        if aba_ex_pool > 0 and p_aba_pool <= 0.01 and lz_gain_pool > 0 and p_lz_pool <= 0.01 and indiv_pass >= need_indiv and l1o_ok:
            v1 = "Reversible order holds"
        elif (aba_ex_pool <= 0 and lz_gain_pool <= 0) or all(prim_res[nm]["p_aba"] > 0.05 and prim_res[nm]["p_lz"] > 0.05 for nm in sup_names):
            v1 = "Order fails"
        else:
            v1 = "Inconclusive"
        print(f"\n>>> FROZEN VERDICT (PRIMARY TEST 1 — Multi-Ocean Order & A-B-A): {v1}")
    else:
        print("\n>>> FROZEN VERDICT (PRIMARY TEST 1): Insufficient support")

    # =========================================================================
    # 2. PRIMARY TEST 2: Deterministic Time Reversibility (whole-day flips)
    # =========================================================================
    print("\n================ 2. PRIMARY TEST 2: DETERMINISTIC TIME REVERSIBILITY (10,000 whole-day flips) ================")
    print("\n--- 2a. Dominica S19A Single Callers (resolving T-1805 k-means instability) & S04 ---")
    d_19_cnt_nr = evaluate_direction(s19_w, "COUNT", "no_repeat", seed=SEED + 201)
    d_19_cnt_st = evaluate_direction(s19_w, "COUNT", "strict_no_pm1", seed=SEED + 202)
    d_19_rhy_nr = evaluate_direction(s19_w, "RHYTHM_DET", "no_repeat", seed=SEED + 203)
    d_19_foc_nr = evaluate_direction(s19_f, "COUNT", "no_repeat", seed=SEED + 204)
    d_19_foc_rh = evaluate_direction(s19_f, "RHYTHM_DET", "no_repeat", seed=SEED + 205)
    print_dir_block("2a-1: S19A by-Whale (COUNT, no_repeat)", d_19_cnt_nr)
    print_dir_block("2a-2: S19A by-Whale (COUNT, strict_no_pm1)", d_19_cnt_st)
    print_dir_block("2a-3: S19A by-Whale (RHYTHM_DET, no_repeat)", d_19_rhy_nr)
    print_dir_block("2a-4: S19A Focal-only (COUNT, no_repeat)", d_19_foc_nr)
    print_dir_block("2a-5: S19A Focal-only (RHYTHM_DET, no_repeat)", d_19_foc_rh)

    # Verdict for 2a (S19A by-Whale across COUNT and RHYTHM_DET)
    if d_19_cnt_nr["p_dir"] < 0.025 and d_19_rhy_nr["p_dir"] < 0.025 and d_19_cnt_nr["l1o_p_range"][1] < 0.05 and d_19_rhy_nr["l1o_p_range"][1] < 0.05:
        v2a = "Directed asymmetry detected"
    elif d_19_cnt_nr["p_dir"] >= 0.025 and d_19_rhy_nr["p_dir"] >= 0.025:
        v2a = "No time direction detected (reversible)"
    else:
        v2a = "Inconclusive"
    print(f"\n>>> FROZEN VERDICT (PRIMARY TEST 2a — Deterministic S19A Single Callers): {v2a}")

    d_04_w = evaluate_direction(s04_w, "COUNT", "no_repeat", seed=SEED + 206)
    d_04_r = evaluate_direction(s04_w, "RHYTHM_DET", "no_repeat", seed=SEED + 207)
    print_dir_block("2a-6: S04 May 2018 by-role (COUNT, no_repeat)", d_04_w)
    print_dir_block("2a-7: S04 May 2018 by-role (RHYTHM_DET, no_repeat)", d_04_r)

    print("\n--- 2b. Independent Non-Pacific Collections (COUNT & RHYTHM_DET) ---")
    v2b_votes = []
    for idx, (name, seqs) in enumerate(indep_colls):
        dc_nr = evaluate_direction(seqs, "COUNT", "no_repeat", seed=SEED + 220 + 3 * idx)
        dc_st = evaluate_direction(seqs, "COUNT", "strict_no_pm1", seed=SEED + 221 + 3 * idx)
        dr_nr = evaluate_direction(seqs, "RHYTHM_DET", "no_repeat", seed=SEED + 222 + 3 * idx)
        print_dir_block(f"2b · {name} (COUNT, no_repeat)", dc_nr)
        print_dir_block(f"2b · {name} (COUNT, strict_no_pm1)", dc_st)
        print_dir_block(f"2b · {name} (RHYTHM_DET, no_repeat)", dr_nr)
        if dc_nr["supported"]:
            if dc_nr["p_dir"] < 0.025 and dr_nr["p_dir"] < 0.025 and dc_nr["l1o_p_range"][1] < 0.05 and dr_nr["l1o_p_range"][1] < 0.05:
                v_c = "Directed asymmetry detected"
            elif dc_nr["p_dir"] >= 0.025 and dr_nr["p_dir"] >= 0.025:
                v_c = "No time direction detected (reversible)"
            else:
                v_c = "Inconclusive"
        else:
            v_c = "Insufficient support"
        v2b_votes.append((name, v_c))
        print(f"  >>> Verdict ({name}): {v_c}")

    # =========================================================================
    # 3. RIVAL DECOMPOSITION (S4): Single focal caller vs. all voices pooled
    # =========================================================================
    print("\n================ 3. RIVAL S4: SINGLE FOCAL CALLER VS. POOLED VOICES (S19A & S04) ================")
    for label, seqs, alph, mode, sd in [
        ("S19A Focal-only (COUNT, strict_no_pm1)", s19_f, "COUNT", "strict_no_pm1", SEED + 301),
        ("S19A by-Whale   (COUNT, strict_no_pm1)", s19_w, "COUNT", "strict_no_pm1", SEED + 302),
        ("S19A All-pooled (COUNT, strict_no_pm1)", s19_p, "COUNT", "strict_no_pm1", SEED + 303),
        ("S19A Focal-only (COUNT, no_repeat)", s19_f, "COUNT", "no_repeat", SEED + 304),
        ("S19A by-Whale   (COUNT, no_repeat)", s19_w, "COUNT", "no_repeat", SEED + 305),
        ("S19A All-pooled (COUNT, no_repeat)", s19_p, "COUNT", "no_repeat", SEED + 306),
        ("S19A Focal-only (RHYTHM_DET, no_repeat)", s19_f, "RHYTHM_DET", "no_repeat", SEED + 307),
        ("S19A by-Whale   (RHYTHM_DET, no_repeat)", s19_w, "RHYTHM_DET", "no_repeat", SEED + 308),
        ("S19A All-pooled (RHYTHM_DET, no_repeat)", s19_p, "RHYTHM_DET", "no_repeat", SEED + 309),
        ("S04 Focal-only  (COUNT, strict_no_pm1)", s04_f, "COUNT", "strict_no_pm1", SEED + 310),
        ("S04 All-pooled  (COUNT, strict_no_pm1)", s04_p, "COUNT", "strict_no_pm1", SEED + 311),
        ("S04 All-pooled  (RHYTHM_DET, no_repeat)", s04_p, "RHYTHM_DET", "no_repeat", SEED + 312),
    ]:
        print_order_block(label, evaluate_order(seqs, alph, mode, block=BLOCK_PRIMARY, n_shuf=N_SHUF, seed=sd))

    # =========================================================================
    # 4. PRE-REGISTERED SENSITIVITIES S1, S2, S3, S5
    # =========================================================================
    print("\n================ 4. PRE-REGISTERED SENSITIVITIES (S1 BLOCK=4, S2 S782M file/dialect, S3 S28V eras, S5 RHYTHM_DET) ================")
    for idx, (name, seqs) in enumerate(indep_colls):
        print_order_block(f"S1 (BLOCK=4) · {name} (COUNT, strict_no_pm1)", evaluate_order(seqs, "COUNT", "strict_no_pm1", block=BLOCK_SENS, n_shuf=N_SHUF, seed=SEED + 400 + idx))
        print_order_block(f"S1b (no_repeat, BLOCK=10) · {name} (COUNT)", evaluate_order(seqs, "COUNT", "no_repeat", block=BLOCK_PRIMARY, n_shuf=N_SHUF, seed=SEED + 410 + idx))
        print_order_block(f"S5 (RHYTHM_DET, no_repeat, BLOCK=10) · {name}", evaluate_order(seqs, "RHYTHM_DET", "no_repeat", block=BLOCK_PRIMARY, n_shuf=N_SHUF, seed=SEED + 420 + idx))

    # S2: S782M by individual audio file & by dialect (Balearic vs Hellenic)
    print_order_block("S2a: S782M by individual file (COUNT, strict_no_pm1)", evaluate_order(s782_file, "COUNT", "strict_no_pm1", block=BLOCK_PRIMARY, n_shuf=N_SHUF, seed=SEED + 430))
    for d_name in sorted({r["sub"] for r in s782_day if r["sub"]}):
        sub_d = [r for r in s782_day if r["sub"] == d_name]
        print_order_block(f"S2b: S782M dialect={d_name} (COUNT, strict_no_pm1)", evaluate_order(sub_d, "COUNT", "strict_no_pm1", block=BLOCK_PRIMARY, n_shuf=N_SHUF, seed=SEED + 431))
        print_dir_block(f"S2c: S782M dialect={d_name} direction (COUNT, no_repeat)", evaluate_direction(sub_d, "COUNT", "no_repeat", seed=SEED + 432))

    # S3: S28V historical sensitivities 1981-1995 and 2011-2012
    print_order_block("S3a: S28V 1981-1995 (COUNT, strict_no_pm1)", evaluate_order(s28_81, "COUNT", "strict_no_pm1", block=BLOCK_PRIMARY, n_shuf=N_SHUF, seed=SEED + 440))
    print_dir_block("S3a-dir: S28V 1981-1995 direction (COUNT, no_repeat)", evaluate_direction(s28_81, "COUNT", "no_repeat", seed=SEED + 441))
    print_order_block("S3b: S28V 2011-2012 (COUNT, strict_no_pm1)", evaluate_order(s28_11, "COUNT", "strict_no_pm1", block=BLOCK_PRIMARY, n_shuf=N_SHUF, seed=SEED + 442))
    print_dir_block("S3b-dir: S28V 2011-2012 direction (COUNT, no_repeat)", evaluate_direction(s28_11, "COUNT", "no_repeat", seed=SEED + 443))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data_dir", nargs="?", type=Path, help="External directory holding 31 pinned inputs")
    ap.add_argument("--test", action="store_true", help="Run synthetic self-tests (no external data)")
    ap.add_argument("--all", action="store_true", help="Run all planned tests")
    args = ap.parse_args()

    if args.test:
        run_self_tests()
        return
    if args.data_dir is None:
        ap.error("Provide DATA_DIR or --test")
    run_all(args.data_dir)


if __name__ == "__main__":
    main()
