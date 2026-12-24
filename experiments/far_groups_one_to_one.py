"""T-1090 one-to-one event and call-component dependence audit (exploratory).

Run from the worktree root: python -I experiments/far_groups_one_to_one.py
Uses published derived tables only; no raw audio is read.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import far_groups as fg

FILES = {
    "far-groups-codas.csv": "826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60",
    "far-groups-clicks.csv": "daa20e10f06c6e0fc18a4d2767b7992ccfe92fd93da5bd8c390f18fc8f444f39",
    "far-groups-ship.csv": "627dfbb7cc9331e2b87bbe829695e22eb243692e3d337b3a516f1442ec523fb7",
}
EDGES = fg.LAGS
ORDERS = fg.ORDER
SELECTED_ORDER = ORDERS.index(("D", "C"))
SELECTED_BIN = list(EDGES).index(8.0)
N_SHIFTS = 10_000
SEED = 20_261_223


def check_inputs():
    for name, expected in FILES.items():
        actual = hashlib.sha256((HERE / name).read_bytes()).hexdigest()
        if actual != expected or len(expected) != 64:
            raise SystemExit(f"SHA-256 mismatch: {name}: {actual} != {expected}")


def inputs():
    ship = np.loadtxt(HERE / "far-groups-ship.csv", delimiter=",", skiprows=1).T
    array = fg.Array(ship)
    calls = fg.read_calls(HERE / "far-groups-codas.csv", array)
    return calls, array


def one_to_one(legs):
    """Two-pointer maximum matching, separately per physical leg and lag cell."""
    counts = np.zeros((2, len(ORDERS), len(EDGES) - 1), dtype=np.int64)
    details = {}
    for leg_no, (period, trains) in enumerate(legs):
        for oi, (a, b) in enumerate(ORDERS):
            if a not in trains or b not in trains:
                continue
            x, y = trains[a], trains[b]
            for bi, (lo, hi) in enumerate(zip(EDGES[:-1], EDGES[1:])):
                pairs = match_sorted(x, y, float(lo), float(hi))
                counts[period, oi, bi] += len(pairs)
                if (period, oi, bi) == (0, SELECTED_ORDER, SELECTED_BIN):
                    details[leg_no] = (x, y, pairs)
    return counts, details


def match_sorted(x, y, lo, hi):
    i = j = 0
    out = []
    while i < len(x) and j < len(y):
        lag = y[j] - x[i]
        if lag < lo:
            j += 1
        elif lag >= hi:
            i += 1
        else:
            out.append((i, j))
            i += 1
            j += 1
    return out


def shifted(legs, rng):
    return [
        (period, {g: t + rng.uniform(*fg.SHIFT) * rng.choice([-1, 1]) for g, t in trains.items()})
        for period, trains in legs
    ]


def components(x, y):
    n = len(x) + len(y)
    parent = list(range(n))
    size = [1] * n

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a, b):
        a, b = root(a), root(b)
        if a == b:
            return
        if size[a] < size[b]:
            a, b = b, a
        parent[b] = a
        size[a] += size[b]

    edges = []
    for i, a in enumerate(x):
        for j, b in enumerate(y):
            lag = abs(b - a)
            if 0.15 <= lag < 40.0:
                edges.append((i, j))
                union(i, len(x) + j)
    groups = {}
    for i, j in edges:
        groups.setdefault(root(i), []).append((i, j))
    return list(groups.values())


def main():
    check_inputs()
    calls, array = inputs()
    legs = fg.trains(calls, array)
    observed_all = fg.answers(legs).astype(np.int64)
    observed_match, selected_details = one_to_one(legs)
    rng = np.random.default_rng(SEED)
    all_null = np.empty((N_SHIFTS, *observed_all.shape), dtype=np.int64)
    match_null = np.empty_like(all_null)
    for k in range(N_SHIFTS):
        draw = shifted(legs, rng)
        all_null[k] = fg.answers(draw)
        match_null[k] = one_to_one(draw)[0]

    all_mean, all_sd = all_null.mean(0), np.maximum(all_null.std(0), 0.5)
    match_mean, match_sd = match_null.mean(0), np.maximum(match_null.std(0), 0.5)
    all_z = (observed_all - all_mean) / all_sd
    match_z = (observed_match - match_mean) / match_sd
    all_max = ((all_null - all_mean) / all_sd).max((1, 2, 3))
    match_max = ((match_null - match_mean) / match_sd).max((1, 2, 3))
    chosen_z = match_z[0, SELECTED_ORDER, SELECTED_BIN]
    p_selected = (1 + np.count_nonzero(match_max >= chosen_z - 1e-12)) / (N_SHIFTS + 1)
    selected_all_z = all_z[0, SELECTED_ORDER, SELECTED_BIN]
    p_all_selected = (1 + np.count_nonzero(all_max >= selected_all_z - 1e-12)) / (N_SHIFTS + 1)

    print("INPUTS all 3 SHA-256 verified; inherited eligibility, group bearings, leg limits and fixed-point clock from T-1090")
    print("STAT period, first, second, lag_lo, lag_hi, all_pairs, all_mean, matched, matched_mean, matched_z")
    for period in range(2):
        for oi, (a, b) in enumerate(ORDERS):
            for bi, (lo, hi) in enumerate(zip(EDGES[:-1], EDGES[1:])):
                print(
                    f"CELL,{period},{a},{b},{lo:g},{hi:g},{observed_all[period,oi,bi]},"
                    f"{all_mean[period,oi,bi]:.5f},{observed_match[period,oi,bi]},"
                    f"{match_mean[period,oi,bi]:.5f},{match_z[period,oi,bi]:.5f}"
                )
    print(
        f"ALLPAIRS_SELECTED,C_after_D_8_10,observed={observed_all[0,SELECTED_ORDER,SELECTED_BIN]},"
        f"shift_mean={all_mean[0,SELECTED_ORDER,SELECTED_BIN]:.5f},z={selected_all_z:.5f},"
        f"p_vs_max240={p_all_selected:.5f},"
        f"global_max_p={(1+np.count_nonzero(all_max >= all_z.max()-1e-12))/(N_SHIFTS+1):.5f}"
    )
    print(
        f"MATCHED_SELECTED,C_after_D_8_10,observed={observed_match[0,SELECTED_ORDER,SELECTED_BIN]},"
        f"shift_mean={match_mean[0,SELECTED_ORDER,SELECTED_BIN]:.5f},z={chosen_z:.5f},"
        f"p_vs_max240={p_selected:.5f},null_max95={np.quantile(match_max,.95):.5f}"
    )
    print("SELECTED_EDGES, per-leg 1-based sorted D/C onset ranks; matched=yes/no")
    n_components = 0
    n_components_with_matches = 0
    for leg_no, (x, y, matched) in sorted(selected_details.items()):
        chosen = set(matched)
        all_edges = [(i, j) for i, a in enumerate(x) for j, b in enumerate(y) if 8.0 <= b - a < 10.0]
        comps = components(x, y)
        member = {edge: k for k, comp in enumerate(comps, 1) for edge in comp}
        hit_counts = {}
        for edge in matched:
            hit_counts[member[edge]] = hit_counts.get(member[edge], 0) + 1
        n_components += len(comps)
        n_components_with_matches += len(hit_counts)
        print(
            f"LEG,{leg_no+1},edge_components={len(comps)},matched_components={len(hit_counts)},"
            f"matched_edges={len(matched)},component_match_counts={sorted(hit_counts.values())}"
        )
        for i, j in all_edges:
            print(f"EDGE,leg={leg_no+1},D_rank={i+1},C_rank={j+1},matched={int((i,j) in chosen)}")
    print(f"EPISODES_SELECTED,components={n_components},components_with_match={n_components_with_matches}")
    verdict = "INCONCLUSIVE_OR_ARTIFACT" if p_selected > 0.05 or n_components_with_matches < 2 else "NARROW_MATCHING_SIGNAL"
    print(f"VERDICT,{verdict}")


if __name__ == "__main__":
    main()
