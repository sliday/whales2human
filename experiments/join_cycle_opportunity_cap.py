"""T-548 one-to-one cue/event opportunity audit; standard library only."""
import argparse
import bisect
import importlib.util
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("join_cycle", HERE / "join_cycle.py")
JC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(JC)


def matching_size(edges):
    """Maximum cardinality event->cue matching; deterministic Kuhn augmenting paths."""
    owner = {}

    def augment(event, seen):
        for cue in edges[event]:
            if cue in seen:
                continue
            seen.add(cue)
            if cue not in owner or augment(owner[cue], seen):
                owner[cue] = event
                return True
        return False

    total = 0
    for event in sorted(edges):
        total += int(augment(event, set()))
    return total


def cue_edges(events, cues):
    by_tag = defaultdict(list)
    for cid, tag, start in cues:
        by_tag[tag].append((start, cid))
    for values in by_tag.values():
        values.sort()
    edges = {}
    for eid, tag, when in events:
        values = by_tag[tag]
        left = bisect.bisect_right(values, (when - JC.CUE, float("inf")))
        right = bisect.bisect_right(values, (when, float("inf")))
        edges[eid] = tuple(cid for _, cid in values[left:right])
    return edges


def union_length(intervals):
    intervals = sorted((a, b) for a, b in intervals if b > a)
    if not intervals:
        return 0
    total = 0
    a, b = intervals[0]
    for x, y in intervals[1:]:
        if x > b:
            total += b - a
            a, b = x, y
        else:
            b = max(b, y)
    return total + b - a


def overlap_fraction(shifted, ctx, flagged):
    total_overlap = total_shifted = 0
    for tag in sorted(ctx):
        for lo, hi, members in ctx[tag]["clusters"]:
            a = [(max(lo, r["start"]), min(hi, r["start"] + JC.CUE))
                 for r in members if r["focal"] == 1 and r["line"] not in flagged]
            b = [(max(lo, r["start"] + shifted[tag][r["line"]]),
                  min(hi, r["start"] + shifted[tag][r["line"]] + JC.CUE))
                 for r in members if r["focal"] == 1 and r["line"] not in flagged]
            la, lb = union_length(a), union_length(b)
            both = union_length(a + b)
            # Inclusion-exclusion: |A ∩ B| = |A| + |B| - |A ∪ B|.
            total_overlap += la + lb - both
            total_shifted += lb
    return total_overlap / total_shifted if total_shifted else 0.0


def event_groups(events, tag_dates):
    groups = {
        "date": {date: [] for date in sorted(set(tag_dates.values()))},
        "tag": {tag: [] for tag in sorted(tag_dates)},
    }
    for eid, tag, _ in events:
        groups["date"][tag_dates[tag]].append(eid)
        groups["tag"][tag].append(eid)
    return groups


def print_groups(groups, observed, rotations):
    for unit, strata in groups.items():
        for name, ids in strata.items():
            count = matching_size({eid: observed[eid] for eid in ids})
            mean = statistics.fmean(
                matching_size({eid: edges[eid] for eid in ids}) for edges in rotations
            )
            print(f"{unit} {name} events={len(ids)} observed={count} rotation_mean={mean:.6f}")


def analyze(root, R=JC.ROTATIONS, private_edges=None, details=False):
    rows = JC.load(Path(root), JC.manifest())
    tdate = JC.tag_dates(rows)
    flagged = JC.flag_duplicates(rows, tdate)
    ivs, why, ctx, dup = JC.build(rows, tdate, flagged)
    events = [(i, iv["tag"], iv["E"] + iv["L"])
              for i, iv in enumerate(ivs) if iv["event"]]
    original_cues = [(r["line"], r["tag"], r["start"])
                     for r in rows if r["focal"] == 1 and r["line"] not in flagged]
    obs_edges = cue_edges(events, original_cues)
    obs = matching_size(obs_edges)
    z_obs = sum(bool(es) for es in obs_edges.values())
    degree = Counter(len(es) for es in obs_edges.values())
    cue_use = Counter(cue for es in obs_edges.values() for cue in es)
    shifts = JC.rotation_shifts(ctx, R)
    rotated, contaminated, overlap, rotation_edges = [], [], [], []
    for shift in shifts:
        cues = [(r["line"], r["tag"], r["start"] + shift[r["tag"]][r["line"]])
                for r in rows if r["focal"] == 1 and r["line"] not in flagged]
        edges = cue_edges(events, cues)
        rotation_edges.append(edges)
        rotated.append(matching_size(edges))
        pos = {eid for eid, es in edges.items() if es}
        contaminated.append(sum(bool(obs_edges[eid]) for eid in pos) / len(pos) if pos else 0.0)
        overlap.append(overlap_fraction(shift, ctx, flagged))

    mean = statistics.fmean(rotated)
    p = (1 + sum(x >= obs for x in rotated)) / (R + 1)
    # Reproduce the published binary rotation count, not the original Cox fit.
    binary_rot = []
    for shift in shifts:
        n = 0
        for i, tag, when in events:
            n += int(any(when - JC.CUE < r["start"] + shift[tag][r["line"]] <= when
                         for r in ctx[tag]["group"]
                         if r["focal"] == 1 and r["line"] not in flagged))
        binary_rot.append(n)
    print(f"candidates={sum(r['focal'] == 0 for r in rows)} intervals={len(ivs)} events={len(events)}")
    print(f"observed_binary={z_obs} observed_one_to_one={obs} edges_degree={dict(sorted(degree.items()))}")
    print(f"positive_cue_row_use={dict(sorted(Counter(cue_use.values()).items()))}")
    print(f"rotation_one_to_one_mean={mean:.6f} p_upper={p:.6f} q95={sorted(rotated)[int(.95*(R-1))]}")
    print(f"rotation_binary_mean={statistics.fmean(binary_rot):.6f} q95={sorted(binary_rot)[int(.95*(R-1))]}")
    print(f"control_endpoint_contamination_mean={statistics.fmean(contaminated):.6f} max={max(contaminated):.6f}")
    print(f"cue_union_overlap_fraction_mean={statistics.fmean(overlap):.6f} max={max(overlap):.6f}")
    groups = event_groups(events, tdate)
    if details:
        print_groups(groups, obs_edges, rotation_edges)
    if private_edges:
        # Private reproducibility aid only; event/cue row locators are not public output.
        payload = {"observed": {str(k): list(v) for k, v in obs_edges.items()},
                   "rotations": [{str(k): list(v) for k, v in es.items()}
                                 for es in rotation_edges],
                   "groups": groups}
        Path(private_edges).write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    return obs, rotated, events, obs_edges


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", help="directory containing S01 and S19A")
    ap.add_argument("--rotations", type=int, default=JC.ROTATIONS)
    ap.add_argument("--private-edges", help="write source-row edge graph privately for independent check")
    ap.add_argument("--details", action="store_true", help="print aggregate counts by date and tag")
    a = ap.parse_args()
    analyze(a.root, a.rotations, a.private_edges, details=a.details)


if __name__ == "__main__":
    main()
