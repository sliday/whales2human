"""Independent recount for far_groups_one_to_one.py.

Run from the worktree root: python -I experiments/far_groups_one_to_one_check.py
This check independently counts all event pairs, cross-checks observed maximum
matching with a dynamic-programming solver, then replays the frozen shift null.
It imports only T-1090's inherited geometry/call eligibility functions.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))
import far_groups as inherited

HASHES = (
    ("far-groups-codas.csv", "826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60"),
    ("far-groups-clicks.csv", "daa20e10f06c6e0fc18a4d2767b7992ccfe92fd93da5bd8c390f18fc8f444f39"),
    ("far-groups-ship.csv", "627dfbb7cc9331e2b87bbe829695e22eb243692e3d337b3a516f1442ec523fb7"),
)
BINS = inherited.LAGS
DIRECTIONS = inherited.ORDER
TARGET = DIRECTIONS.index(("D", "C"))
TARGET_BIN = list(BINS).index(8.0)
DRAWS = 10_000
RNG_SEED = 20_261_223


def verify():
    for name, digest in HASHES:
        actual = hashlib.sha256((BASE / name).read_bytes()).hexdigest()
        assert len(digest) == 64 and actual == digest, (name, actual, digest)


def load_legs():
    ship = np.loadtxt(BASE / "far-groups-ship.csv", delimiter=",", skiprows=1).T
    array = inherited.Array(ship)
    calls = inherited.read_calls(BASE / "far-groups-codas.csv", array)
    return inherited.trains(calls, array)


def hist_count(x, y, low, high):
    """Count all signed edges in each half-open bin, using ordered insertion."""
    edges = np.concatenate((low[:1], high))
    cumulative = [int(np.searchsorted(y, x + edge, side="left").sum()) for edge in edges]
    return np.diff(cumulative)


def pair_tables(legs):
    counts = np.zeros((2, len(DIRECTIONS), len(BINS) - 1), dtype=np.int64)
    for period, groups in legs:
        for k, (first, second) in enumerate(DIRECTIONS):
            if first not in groups or second not in groups:
                continue
            counts[period, k] += hist_count(groups[first], groups[second], BINS[:-1], BINS[1:])
    return counts


def interval_match(x, y, lo, hi):
    """Independent two-pointer count of the maximum matching in ordered interval edges."""
    i = j = total = 0
    pairs = []
    while i != len(x) and j != len(y):
        delta = y[j] - x[i]
        if delta < lo:
            j += 1
        elif delta >= hi:
            i += 1
        else:
            pairs.append((i, j))
            total += 1
            i += 1
            j += 1
    return total, pairs


def dynamic_match(x, y, lo, hi):
    """Independent observed-data check using the full bipartite recurrence."""
    dp = np.zeros((len(x) + 1, len(y) + 1), dtype=np.int32)
    for i in range(len(x) - 1, -1, -1):
        for j in range(len(y) - 1, -1, -1):
            best = max(int(dp[i + 1, j]), int(dp[i, j + 1]))
            delta = y[j] - x[i]
            if lo <= delta < hi:
                best = max(best, 1 + int(dp[i + 1, j + 1]))
            dp[i, j] = best
    return int(dp[0, 0])


def matches_by_period(legs):
    out = np.zeros((2, len(DIRECTIONS), len(BINS) - 1), dtype=np.int64)
    detail = {}
    for leg_no, (period, groups) in enumerate(legs):
        for k, (first, second) in enumerate(DIRECTIONS):
            if first not in groups or second not in groups:
                continue
            for bi, (lo, hi) in enumerate(zip(BINS[:-1], BINS[1:])):
                value, selected = interval_match(groups[first], groups[second], lo, hi)
                out[period, k, bi] += value
                if (period, k, bi) == (0, TARGET, TARGET_BIN):
                    detail[leg_no] = (groups[first], groups[second], selected)
    return out, detail


def shift_legs(legs, rng):
    changed = []
    for period, groups in legs:
        moved = {}
        for group, times in groups.items():
            distance = rng.uniform(*inherited.SHIFT)
            sign = rng.choice((-1, 1))
            moved[group] = times + distance * sign
        changed.append((period, moved))
    return changed


def components_for(x, y):
    parent = list(range(len(x) + len(y)))

    def find(i):
        if parent[i] != i:
            parent[i] = find(parent[i])
        return parent[i]

    component_edges = []
    for i, xt in enumerate(x):
        for j, yt in enumerate(y):
            if 0.15 <= abs(yt - xt) < 40.0:
                component_edges.append((i, j))
                ri, rj = find(i), find(len(x) + j)
                if ri != rj:
                    parent[rj] = ri
    counts = {}
    for i, j in component_edges:
        counts[find(i)] = counts.get(find(i), 0) + 1
    matched = interval_match(x, y, 8.0, 10.0)[1]
    selected_by_root = {}
    for i, j in matched:
        component = find(i)
        selected_by_root[component] = selected_by_root.get(component, 0) + 1
    return counts, selected_by_root


def main():
    verify()
    legs = load_legs()
    all_counts = pair_tables(legs)
    matched_counts, target_legs = matches_by_period(legs)
    # DP is independently computed per leg; aggregate and verify the fast count.
    dp_counts = np.zeros_like(matched_counts)
    for period, groups in legs:
        for k, (first, second) in enumerate(DIRECTIONS):
            if first not in groups or second not in groups:
                continue
            for bi, (lo, hi) in enumerate(zip(BINS[:-1], BINS[1:])):
                dp_counts[period, k, bi] += dynamic_match(groups[first], groups[second], lo, hi)
    if not np.array_equal(dp_counts, matched_counts):
        raise AssertionError("observed greedy matching differs from independent DP")
    rng = np.random.default_rng(RNG_SEED)
    all_null = np.empty((DRAWS, *all_counts.shape), dtype=np.int64)
    matched_null = np.empty_like(all_null)
    for draw in range(DRAWS):
        shifted = shift_legs(legs, rng)
        all_null[draw] = pair_tables(shifted)
        matched_null[draw] = matches_by_period(shifted)[0]

    a_mean = all_null.mean(0)
    a_sd = np.maximum(all_null.std(0), 0.5)
    m_mean = matched_null.mean(0)
    m_sd = np.maximum(matched_null.std(0), 0.5)
    a_z = (all_counts - a_mean) / a_sd
    m_z = (matched_counts - m_mean) / m_sd
    a_max = ((all_null - a_mean) / a_sd).max((1, 2, 3))
    m_max = ((matched_null - m_mean) / m_sd).max((1, 2, 3))
    selected_z = m_z[0, TARGET, TARGET_BIN]
    selected_p = (1 + np.count_nonzero(m_max >= selected_z - 1e-12)) / (DRAWS + 1)
    original_p = (1 + np.count_nonzero(a_max >= a_z[0, TARGET, TARGET_BIN] - 1e-12)) / (DRAWS + 1)

    print("INPUTS all 3 SHA-256 verified; inherited T-1090 geometry/eligibility only")
    print("CHECK independent direct all-pairs count + DP maximum matching on observed legs")
    print("period,from,to,lag_lo,lag_hi,all_pairs,all_mean,matched,matched_mean,matched_z")
    for p in range(2):
        for k, (a, b) in enumerate(DIRECTIONS):
            for bi, (lo, hi) in enumerate(zip(BINS[:-1], BINS[1:])):
                print(f"CELL,{p},{a},{b},{lo:g},{hi:g},{all_counts[p,k,bi]},"
                      f"{a_mean[p,k,bi]:.5f},{matched_counts[p,k,bi]},"
                      f"{m_mean[p,k,bi]:.5f},{m_z[p,k,bi]:.5f}")
    print(f"ALLPAIRS_SELECTED,observed={all_counts[0,TARGET,TARGET_BIN]},"
          f"shift_mean={a_mean[0,TARGET,TARGET_BIN]:.5f},z={a_z[0,TARGET,TARGET_BIN]:.5f},"
          f"p_vs_max240={original_p:.5f}")
    print(f"MATCHED_SELECTED,observed={matched_counts[0,TARGET,TARGET_BIN]},"
          f"shift_mean={m_mean[0,TARGET,TARGET_BIN]:.5f},z={selected_z:.5f},"
          f"p_vs_max240={selected_p:.5f},null_max95={np.quantile(m_max,.95):.5f}")
    matched_components = 0
    for leg_no, (x, y, selected) in sorted(target_legs.items()):
        comp_counts, per_component = components_for(x, y)
        matched_components += len(per_component)
        print(f"LEG,{leg_no+1},edge_components={len(comp_counts)},"
              f"components_with_selected_match={len(per_component)},"
              f"component_match_counts={sorted(per_component.values())}")
        chosen = set(selected)
        all_selected_edges = [(i, j) for i, xt in enumerate(x) for j, yt in enumerate(y) if 8.0 <= yt-xt < 10.0]
        for i, j in all_selected_edges:
            print(f"EDGE,leg={leg_no+1},D_rank={i+1},C_rank={j+1},matched={int((i,j) in chosen)}")
    print(f"EPISODES_SELECTED,components_with_match={matched_components}")
    verdict = "INCONCLUSIVE_OR_ARTIFACT" if selected_p > 0.05 or matched_components < 2 else "NARROW_MATCHING_SIGNAL"
    print(f"VERDICT,{verdict}")


if __name__ == "__main__":
    main()
