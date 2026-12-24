#!/usr/bin/env python3
"""Independent recount of T-296 unique-start and crop-occurrence recall."""
import hashlib
import json
import re
import statistics
from pathlib import Path

D = Path(__file__).parent / "phasehunter-coda"
FILES = {
    "v3": ("seed137_per_window_disjoint_sw143a.json", "bb2698721e3af5fe7b25a5b64c2acdf8cb73839872645abdea2f66538970811e"),
    "v4": ("v4_seed137_per_window_disjoint_sw143a.json", "d5779855db72e222c2da071fe54394932f867eed9330492f36a61bce47c72506"),
}


def recount(name, spec):
    fn, sha = spec
    path = D / fn
    assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
    rows = json.loads(path.read_text(encoding="utf-8"))
    clocks, anchors = {}, {}
    for w in rows:
        s = w["stem"]
        clocks.setdefault(s, []).extend(w["t0_s"] + t for t in w["truth_starts_s"])
        m = re.search(r"_c(\d{3})_", w["win_id"])
        anchors.setdefault(s, set()).add(int(m.group(1)))
    event_time = {}
    for s, values in clocks.items():
        ordered = sorted(values)
        sets = []
        for t in ordered:
            if len(sets) == 0 or t - sets[-1][-1] > 0.001:
                sets.append([t])
            else:
                sets[-1].append(t)
        event_time[s] = [statistics.median(g) for g in sets]
        assert anchors[s] == set(range(len(sets)))

    usable = {}
    for s, times in event_time.items():
        usable[s] = set()
        for i, a in enumerate(times):
            close = False
            for j, b in enumerate(times):
                if i != j and abs(a - b) < 0.090:
                    close = True
                    break
            if not close:
                usable[s].add(i)

    hit_by_event = {s: set() for s in event_time}
    event_n = {s: {} for s in event_time}
    event_k = {s: {} for s in event_time}
    hit_count = total_count = 0
    for w in rows:
        s = w["stem"]
        true_abs = [w["t0_s"] + t for t in w["truth_starts_s"]]
        pred_abs = sorted(w["t0_s"] + t for t in w["pred_starts_s"])
        unclaimed = set(range(len(true_abs)))
        hit_indices = set()
        for pred in pred_abs:
            options = [(abs(pred - true_abs[j]), j) for j in unclaimed
                       if abs(pred - true_abs[j]) <= .045]
            if options:
                _, j = min(options)
                hit_indices.add(j)
                unclaimed.remove(j)
        for k, t in enumerate(true_abs):
            ix = min(range(len(event_time[s])), key=lambda j: abs(t - event_time[s][j]))
            assert abs(t - event_time[s][ix]) <= .001
            if ix in usable[s]:
                total_count += 1
                event_n[s][ix] = event_n[s].get(ix, 0) + 1
                if k in hit_indices:
                    hit_count += 1
                    hit_by_event[s].add(ix)
                    event_k[s][ix] = event_k[s].get(ix, 0) + 1
    units = sum(map(len, usable.values()))
    hits = sum(len(usable[s] & hit_by_event[s]) for s in usable)
    fractions = [event_k[s].get(i, 0) / event_n[s][i] for s in usable for i in usable[s]]
    equal_mean = sum(fractions) / units
    all_hit = sum(event_k[s].get(i, 0) == event_n[s][i] for s in usable for i in usable[s])
    mixed = sum(0 < event_k[s].get(i, 0) < event_n[s][i] for s in usable for i in usable[s])
    return {"units": units, "event_hits": hits, "occurrences": total_count,
            "occurrence_hits": hit_count, "event_recall": hits / units,
            "occurrence_recall": hit_count / total_count,
            "equal_start_mean_fraction_hit": equal_mean,
            "all_occurrences_hit_starts": all_hit, "mixed_hit_miss_starts": mixed,
            "all_occurrences_missed_starts": units - all_hit - mixed,
            "reweighting_pp": 100 * (equal_mean - hit_count / total_count),
            "any_hit_pp": 100 * (hits / units - equal_mean),
            "difference_pp": 100 * (hits / units - hit_count / total_count)}


for version, spec in FILES.items():
    print(version, json.dumps(recount(version, spec), sort_keys=True))
