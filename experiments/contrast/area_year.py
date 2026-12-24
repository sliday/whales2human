"""Area/year/click-count conditional reanalysis of T-1685. No source rows are emitted."""
import argparse
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MISSING = {"", "NA", "#N/A"}
DRAWS = 20_000
SEED = 20261223


def read(path):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SHA:
        raise ValueError(f"unexpected S02 input SHA-256: {digest}")
    rows = []
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            date = row["date"].strip()
            clan = row["clan_name"].strip()
            kind = row["coda_type"].strip()
            loc = row["loc"].strip()
            year = row["year"].strip()
            try:
                nf = float(row["nclicks"])
            except (TypeError, ValueError):
                continue
            if (len(date) != 10 or clan in MISSING or kind in MISSING
                    or loc in MISSING or year in MISSING or not nf.is_integer()
                    or not 3 <= int(nf) <= 10):
                continue
            n = int(nf)
            gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, n))
            if any(not math.isfinite(x) or x <= 0 for x in gaps):
                raise ValueError(f"invalid required ICI at retained row {len(rows) + 1}")
            rows.append((clan, kind, loc, year, date, n, gaps))
    if not rows:
        raise ValueError("no retained rows")
    return rows


def make_data(rows):
    clans = sorted({r[0] for r in rows})
    clan_id = {c: i for i, c in enumerate(clans)}
    kind_keys = sorted({(r[5], r[1]) for r in rows})
    kind_id = {k: i for i, k in enumerate(kind_keys)}
    date_keys = sorted({(r[5], r[1], r[4]) for r in rows})
    date_id = {k: i for i, k in enumerate(date_keys)}
    nrow = len(rows)
    labels = np.fromiter((clan_id[r[0]] for r in rows), dtype=np.int32, count=nrow)
    kind_code = np.fromiter((kind_id[(r[5], r[1])] for r in rows), dtype=np.int32, count=nrow)
    date_code = np.fromiter((date_id[(r[5], r[1], r[4])] for r in rows), dtype=np.int32, count=nrow)
    blocks = defaultdict(list)
    for i, r in enumerate(rows):
        blocks[(r[2], r[3], r[5])].append(i)
    block_rows = [np.asarray(v, dtype=np.int32) for _, v in sorted(blocks.items())]

    type_cells = defaultdict(list)
    for i, r in enumerate(rows):
        type_cells[(r[5], r[1])].append(r[6])
    coordinates = {}
    for key, vectors in type_cells.items():
        med = np.median(np.asarray(vectors, dtype=float), axis=0)
        coordinates[key] = np.log(med)
    distance = {}
    type_indices = {}
    for n in range(3, 11):
        kinds = [key for key in kind_keys if key[0] == n]
        if len(kinds) < 2:
            continue
        type_indices[n] = np.asarray([kind_id[k] for k in kinds], dtype=np.int32)
        x = np.asarray([coordinates[k] for k in kinds])
        mat = np.sqrt(np.mean((x[:, None, :] - x[None, :, :]) ** 2, axis=2))
        distance[n] = (kinds, mat)

    # A compact row-level index for counts and distinct dates under each label draw.
    date_to_kind = np.fromiter((kind_id[(k[0], k[1])] for k in date_keys), dtype=np.int32,
                               count=len(date_keys))
    return clans, labels, kind_code, date_code, date_to_kind, block_rows, kind_keys, distance, type_indices


def score(labels, kind_code, date_code, date_to_kind, clans, kind_keys, distance, type_indices):
    nc, nk, nd = len(clans), len(kind_keys), int(date_to_kind.size)
    counts = np.bincount(labels * nk + kind_code, minlength=nc * nk).reshape(nc, nk)
    date_presence = np.bincount(labels * nd + date_code, minlength=nc * nd).reshape(nc, nd) > 0
    date_counts = np.empty((nc, nk), dtype=np.int32)
    for c in range(nc):
        date_counts[c] = np.bincount(date_to_kind, weights=date_presence[c], minlength=nk).astype(np.int32)
    clan_totals = np.bincount(labels, minlength=nc)
    eligible = (counts >= 10) & (date_counts >= 3) & (counts >= .005 * clan_totals[:, None])
    sums = np.zeros(nc, dtype=float)
    terms = np.zeros(nc, dtype=np.int32)
    used = np.zeros(nc, dtype=np.int32)
    cell_sums = np.zeros((nc, 8), dtype=float)
    cell_terms = np.zeros((nc, 8), dtype=np.int32)
    cell_used = np.zeros((nc, 8), dtype=np.int32)
    # kind_keys are sorted by n, then label, so each click-count slice is explicit.
    for c in range(nc):
        for n, (kinds, mat) in distance.items():
            j = n - 3
            ids = type_indices[n]
            selected = np.flatnonzero(eligible[c, ids])
            cell_used[c, j] = len(selected)
            used[c] += len(selected)
            if len(selected) < 2:
                continue
            sub = mat[np.ix_(selected, selected)].copy()
            np.fill_diagonal(sub, np.inf)
            cell_sums[c, j] = np.log(sub.min(axis=1)).sum()
            cell_terms[c, j] = len(selected)
            sums[c] += cell_sums[c, j]
            terms[c] += cell_terms[c, j]
    return sums, terms, used, cell_sums, cell_terms, cell_used


def summarize(scores, terms, names):
    keep = terms > 0
    if not np.any(keep):
        raise ValueError("non-estimable score: no used type has an eligible same-clan neighbour")
    s = float(scores[keep].sum() / terms[keep].sum())
    return s


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--gate", action="store_true", help="check exchangeability only; do not score")
    args = parser.parse_args()
    rows = read(args.input)
    clans, labels, kind_code, date_code, date_to_kind, block_rows, kind_keys, distance, type_indices = make_data(rows)
    frozen_type_codes = [kind_code[ix].copy() for ix in block_rows]
    frozen_type_margins = [np.bincount(code, minlength=len(kind_keys)) for code in frozen_type_codes]
    blocks = Counter()
    for idx in block_rows:
        if np.unique(labels[idx]).size >= 2 and np.unique(kind_code[idx]).size >= 2:
            blocks["exchangeable"] += 1
            blocks["exchangeable_rows"] += len(idx)
    if blocks["exchangeable"] == 0:
        raise ValueError("conditional support gate failed")

    # Structural-only gate: verify random assignments preserve both margins in every block.
    if args.gate:
        gate_rng = np.random.default_rng(SEED)
        for _ in range(100):
            shuffled_gate = labels.copy()
            for ix, frozen_codes, frozen_margin in zip(block_rows, frozen_type_codes, frozen_type_margins):
                before = np.bincount(labels[ix], minlength=len(clans))
                shuffled_gate[ix] = gate_rng.permutation(labels[ix])
                after = np.bincount(shuffled_gate[ix], minlength=len(clans))
                if not np.array_equal(before, after):
                    raise AssertionError("clan margin changed in structural gate")
                if not np.array_equal(kind_code[ix], frozen_codes):
                    raise AssertionError("type assignment changed in structural gate")
                if not np.array_equal(np.bincount(kind_code[ix], minlength=len(kind_keys)), frozen_margin):
                    raise AssertionError("type margin changed in structural gate")
        print(f"structural_gate_ok rows={len(rows)} blocks={len(block_rows)} exchangeable={blocks['exchangeable']} trials=100 exact_clan_and_type_margins=true")
        return

    observed_sum, observed_terms, observed_used, observed_cell_sum, observed_cell_terms, observed_cell_used = score(
        labels, kind_code, date_code, date_to_kind, clans, kind_keys, distance, type_indices)
    observed = summarize(observed_sum, observed_terms, clans)
    if np.count_nonzero(observed_cell_terms) < 2:
        raise ValueError("fewer than two estimable clan × click-count cells")

    rng = np.random.default_rng(SEED)
    null = np.empty(DRAWS, dtype=float)
    clan_null_sum = np.empty((DRAWS, len(clans)), dtype=float)
    clan_null_terms = np.empty((DRAWS, len(clans)), dtype=np.int32)
    active_blocks = [ix for ix in block_rows if np.unique(labels[ix]).size > 1]
    for b in range(DRAWS):
        shuffled = labels.copy()
        for ix in active_blocks:
            before = np.bincount(labels[ix], minlength=len(clans))
            shuffled[ix] = rng.permutation(labels[ix])
            if not np.array_equal(before, np.bincount(shuffled[ix], minlength=len(clans))):
                raise AssertionError("clan margin changed in primary permutation")
        for ix, frozen_codes, frozen_margin in zip(block_rows, frozen_type_codes, frozen_type_margins):
            if not np.array_equal(kind_code[ix], frozen_codes):
                raise AssertionError("type assignment changed in primary permutation")
            if not np.array_equal(np.bincount(kind_code[ix], minlength=len(kind_keys)), frozen_margin):
                raise AssertionError("type margin changed in primary permutation")
        sums, terms, _, _, _, _ = score(shuffled, kind_code, date_code, date_to_kind, clans, kind_keys, distance, type_indices)
        null[b] = summarize(sums, terms, clans)
        clan_null_sum[b] = sums
        clan_null_terms[b] = terms
    centre = float(null.mean())
    ratio = math.exp(observed - centre)
    p = (1 + int(np.count_nonzero(np.abs(null - centre) >= abs(observed - centre)))) / (DRAWS + 1)
    band = np.quantile(np.exp(null - centre), [.025, .975])
    p_se = math.sqrt(p * (1 - p) / DRAWS)

    print(f"sha256 {SHA}")
    print(f"retained_rows {len(rows)}")
    print(f"blocks {len(block_rows)} exchangeable_blocks {blocks['exchangeable']} exchangeable_rows {blocks['exchangeable_rows']}")
    print(f"clans {len(clans)} type_cells {len(kind_keys)}")
    print(f"eligible_clan_type_entries {int(observed_used.sum())} estimable_clan_click_cells {int(np.count_nonzero(observed_cell_terms))}")
    print("clan_click_cell_counts (clan,clicks,used_types,nearest_terms)")
    for c, name in enumerate(clans):
        for n in range(3, 11):
            j = n - 3
            print(f"  {name},{n},{observed_cell_used[c,j]},{observed_cell_terms[c,j]}")
    print(f"observed_score {observed:.12f} conditional_null_mean {centre:.12f} log_difference {observed-centre:.12f}")
    print(f"distance_ratio {ratio:.8f} null_band_95 [{band[0]:.8f}, {band[1]:.8f}] p_two_sided {p:.8f} p_mc_se {p_se:.8f}")
    print("per_clan_ratio (diagnostic)")
    for c, name in enumerate(clans):
        if observed_terms[c] == 0 or np.any(clan_null_terms[:, c] == 0):
            print(f"  {name}: not estimable")
        else:
            clan_null_mean = float(np.mean(clan_null_sum[:, c] / clan_null_terms[:, c]))
            print(f"  {name}: {math.exp(observed_sum[c]/observed_terms[c]-clan_null_mean):.8f} ({observed_used[c]} used types)")
    print("leave_one_clan_out_ratio (same draws; no separate test)")
    for omit, name in enumerate(clans):
        keep = np.arange(len(clans)) != omit
        valid_draws = (clan_null_terms[:, keep] > 0).any(axis=1)
        if observed_terms[keep].sum() == 0 or not valid_draws.all():
            print(f"  omit {name}: not estimable on all same draws")
            continue
        obs_loo = observed_sum[keep].sum() / observed_terms[keep].sum()
        null_loo = np.sum(clan_null_sum[:, keep], axis=1) / np.sum(clan_null_terms[:, keep], axis=1)
        print(f"  omit {name}: {math.exp(obs_loo-float(null_loo.mean())):.8f}")


if __name__ == "__main__":
    main()
