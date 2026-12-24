"""Independent standard-library check of the T-1685 conditional permutation."""
import argparse
import csv
import hashlib
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MISSING = {"", "NA", "#N/A"}
DRAWS = 5_000
SEED = 20261224


def load(path):
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != SHA:
        raise ValueError(f"unexpected S02 input SHA-256: {digest}")
    rows = []
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            date, clan, kind = r["date"].strip(), r["clan_name"].strip(), r["coda_type"].strip()
            loc, year = r["loc"].strip(), r["year"].strip()
            try:
                nf = float(r["nclicks"])
            except (ValueError, TypeError):
                continue
            if (len(date) != 10 or clan in MISSING or kind in MISSING or loc in MISSING
                    or year in MISSING or not nf.is_integer() or not 3 <= int(nf) <= 10):
                continue
            n = int(nf)
            gaps = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            if any(not math.isfinite(x) or x <= 0 for x in gaps):
                raise ValueError("invalid required ICI in retained input")
            rows.append({"clan": clan, "type": kind, "loc": loc, "year": year,
                         "date": date, "n": n, "gaps": gaps})
    return rows


def observed_reference(rows):
    clans = sorted({r["clan"] for r in rows})
    types = sorted({(r["n"], r["type"]) for r in rows})
    clan_total = Counter(r["clan"] for r in rows)
    calls, dates, gaps = defaultdict(int), defaultdict(set), defaultdict(list)
    for r in rows:
        key = (r["clan"], r["n"], r["type"])
        calls[key] += 1
        dates[key].add(r["date"])
        gaps[(r["n"], r["type"])].append(r["gaps"])
    coords = {k: tuple(math.log(statistics.median(v[i] for v in vectors))
                       for i in range(k[0] - 1)) for k, vectors in gaps.items()}
    distance = {}
    for n in range(3, 11):
        kinds = [k for k in types if k[0] == n]
        for a in kinds:
            for b in kinds:
                if a != b:
                    distance[(a, b)] = math.sqrt(sum((x-y)**2 for x, y in zip(coords[a], coords[b])) / (n-1))
    # Return canonical observed counts and score, independently of the randomized code.
    eligible = {(c, n, t) for (c, n, t), count in calls.items()
                if count >= 10 and len(dates[c, n, t]) >= 3 and count >= .005 * clan_total[c]}
    cells = defaultdict(list)
    for c, n, t in eligible:
        cells[c, n].append(t)
    cell_rows, clan_sum, clan_terms, clan_used = [], Counter(), Counter(), Counter()
    for c in clans:
        for n in range(3, 11):
            ts = sorted(cells[c, n])
            terms = []
            if len(ts) >= 2:
                for t in ts:
                    terms.append(math.log(min(distance[((n, t), (n, other))]
                                              for other in ts if other != t)))
            total = sum(terms)
            cell_rows.append((c, n, len(ts), len(terms), total))
            clan_sum[c] += total
            clan_terms[c] += len(terms)
            clan_used[c] += len(ts)
    score = sum(clan_sum.values()) / sum(clan_terms.values())
    return clans, types, cell_rows, score, clan_sum, clan_terms, clan_used


def randomized_score(rows, clans, types, labels, distance):
    clan_total = Counter(labels)
    calls, dates = Counter(), defaultdict(set)
    for r, c in zip(rows, labels):
        key = (c, r["n"], r["type"])
        calls[key] += 1
        dates[key].add(r["date"])
    used = defaultdict(list)
    for key, count in calls.items():
        c, n, kind = key
        if count >= 10 and len(dates[key]) >= 3 and count >= .005 * clan_total[c]:
            used[c, n].append(kind)
    clan_sum, clan_terms, clan_used = Counter(), Counter(), Counter()
    cell_rows = []
    for c in clans:
        for n in range(3, 11):
            ts = sorted(used[c, n])
            vals = [math.log(min(distance[((n, t), (n, other))]
                                for other in ts if other != t)) for t in ts] if len(ts) >= 2 else []
            cell_rows.append((c, n, len(ts), len(vals), sum(vals)))
            clan_sum[c] += sum(vals)
            clan_terms[c] += len(vals)
            clan_used[c] += len(ts)
    denominator = sum(clan_terms.values())
    if denominator == 0:
        raise ValueError("randomized draw had no nearest-type terms")
    return sum(clan_sum.values()) / denominator, clan_sum, clan_terms, clan_used, cell_rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    args = ap.parse_args()
    rows = load(args.input)
    clans, types, obs_cells, obs, obs_sum, obs_terms, obs_used = observed_reference(rows)
    if sum(terms > 0 for _, _, _, terms, _ in obs_cells) < 2:
        raise ValueError("fewer than two estimable clan × click-count cells")
    # Type distances reconstructed independently above; fixed for each label permutation.
    all_gaps = defaultdict(list)
    for r in rows:
        all_gaps[r["n"], r["type"]].append(r["gaps"])
    coords = {k: tuple(math.log(statistics.median(v[i] for v in vectors))
                       for i in range(k[0]-1)) for k, vectors in all_gaps.items()}
    distance = {}
    for n in range(3, 11):
        kinds = [k for k in types if k[0] == n]
        for a in kinds:
            for b in kinds:
                if a != b:
                    distance[(a, b)] = math.sqrt(sum((x-y)**2 for x, y in zip(coords[a], coords[b])) / (n-1))

    blocks = defaultdict(list)
    for i, r in enumerate(rows):
        blocks[(r["loc"], r["year"], r["n"])].append(i)
    block_rows = list(blocks.values())
    exchange = sum(len({rows[i]["clan"] for i in ix}) >= 2 and len({(rows[i]["n"], rows[i]["type"]) for i in ix}) >= 2
                   for ix in block_rows)
    rng = random.Random(SEED)
    null, per_sums, per_terms = [], [], []
    original = [r["clan"] for r in rows]
    for _ in range(DRAWS):
        labels = original.copy()
        for ix in block_rows:
            before_clan = Counter(labels[i] for i in ix)
            before_type = Counter((rows[i]["n"], rows[i]["type"]) for i in ix)
            shuffled = [labels[i] for i in ix]
            rng.shuffle(shuffled)
            for i, c in zip(ix, shuffled):
                labels[i] = c
            if Counter(labels[i] for i in ix) != before_clan:
                raise AssertionError("clan margin changed")
            if Counter((rows[i]["n"], rows[i]["type"]) for i in ix) != before_type:
                raise AssertionError("type margin changed")
        value, sums, terms, _, _ = randomized_score(rows, clans, types, labels, distance)
        null.append(value)
        per_sums.append(sums)
        per_terms.append(terms)

    centre = statistics.fmean(null)
    ratio = math.exp(obs-centre)
    tail = sum(abs(x-centre) >= abs(obs-centre) for x in null)
    p = (1 + tail) / (DRAWS + 1)
    p_se = math.sqrt(p * (1-p) / DRAWS)
    band = (statistics.quantiles([math.exp(x-centre) for x in null], n=40)[0],
            statistics.quantiles([math.exp(x-centre) for x in null], n=40)[-1])
    print(f"sha256 {SHA}")
    print(f"retained_rows {len(rows)}")
    print(f"blocks {len(block_rows)} exchangeable_blocks {exchange}")
    print(f"clans {len(clans)} type_cells {len(types)}")
    print(f"eligible_clan_type_entries {sum(obs_used.values())} estimable_clan_click_cells {sum(terms > 0 for _, _, _, terms, _ in obs_cells)}")
    print("clan_click_cell_counts (clan,clicks,used_types,nearest_terms)")
    for c, n, used, terms, _ in obs_cells:
        print(f"  {c},{n},{used},{terms}")
    print(f"observed_score {obs:.12f} conditional_null_mean {centre:.12f} log_difference {obs-centre:.12f}")
    print(f"distance_ratio {ratio:.8f} null_band_95 [{band[0]:.8f}, {band[1]:.8f}] p_two_sided {p:.8f} p_mc_se {p_se:.8f}")
    print(f"independent_draws {DRAWS} seed {SEED}")
    print("per_clan_ratio (diagnostic)")
    for c in clans:
        if obs_terms[c] == 0 or any(t[c] == 0 for t in per_terms):
            print(f"  {c}: not estimable")
        else:
            null_mean = statistics.fmean(s[c] / t[c] for s, t in zip(per_sums, per_terms))
            print(f"  {c}: {math.exp(obs_sum[c] / obs_terms[c] - null_mean):.8f} ({obs_used[c]} used types)")
    print("leave_one_clan_out_ratio (same draws; no separate test)")
    for omitted in clans:
        remaining = [c for c in clans if c != omitted]
        if sum(obs_terms[c] for c in remaining) == 0:
            print(f"  omit {omitted}: not estimable")
            continue
        obs_loo = sum(obs_sum[c] for c in remaining) / sum(obs_terms[c] for c in remaining)
        if any(sum(t[c] for c in remaining) == 0 for t in per_terms):
            print(f"  omit {omitted}: not estimable on all same draws")
            continue
        means = (sum(s[c] for c in remaining) / sum(t[c] for c in remaining)
                 for s, t in zip(per_sums, per_terms))
        print(f"  omit {omitted}: {math.exp(obs_loo - statistics.fmean(means)):.8f}")


if __name__ == "__main__":
    main()
