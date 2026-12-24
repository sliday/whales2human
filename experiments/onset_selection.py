from __future__ import annotations
import argparse, csv, io, itertools, json, math, random
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median

ACTIVE = {"SON 05", "MFAS", "LFAS", "LFAS-DS", "Killer whale sound PB"}
CONTROL = {"Control approach", "Noise control PB"}
BASE = "Baseline"
EXPECTED_SHA256 = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
GAPS = ("sw10_149a", "sw10_150a")


def valid_depth(x):
    try:
        v = float(x)
        return math.isfinite(v)
    except (TypeError, ValueError):
        return False


def feature(rows, i, expected_label=None):
    if i < 5 or abs(float(rows[i]["sfromtot"]) - float(rows[i-1]["sfromtot"]) - 60.0) > .001:
        return None
    w = rows[i-5:i]
    if len(w) != 5 or any(abs(float(w[k]["sfromtot"]) - float(w[k-1]["sfromtot"]) - 60.0) > .001 for k in range(1, 5)):
        return None
    if expected_label is not None and any(r["experiment"].strip() != expected_label for r in w):
        return None
    if not all(valid_depth(r["depth"]) for r in w):
        return None
    return (median(float(r["depth"]) for r in w), (float(w[-1]["depth"]) - float(w[0]["depth"])) / 4.0)


def read_rows(content):
    groups = defaultdict(list)
    with io.StringIO(content.decode("utf-8-sig"), newline="") as f:
        for r in csv.DictReader(f):
            groups[r["tagid"]].append(r)
    for tag in groups:
        groups[tag].sort(key=lambda r: float(r["sfromtot"]))
    return groups


def rank(x, pool):
    below = sum(y < x for y in pool)
    equal = sum(y == x for y in pool)
    return (below + .5 * equal) / len(pool)


def cluster(tag):
    return "sw05_199" if tag.startswith("sw05_199") else tag


def exact_sign_p(vals):
    n = len(vals)
    obs = abs(sum(vals) / n)
    means = [abs(sum(v * s for v, s in zip(vals, signs)) / n)
             for signs in itertools.product((-1, 1), repeat=n)]
    return sum(x >= obs - 1e-15 for x in means) / len(means)


def bootstrap_ci(vals, reps=10000, seed=83):
    rng = random.Random(seed)
    n = len(vals)
    draws = sorted(sum(rng.choice(vals) for _ in range(n)) / n for _ in range(reps))
    def q(p):
        x = p * (reps - 1)
        lo = int(x); hi = min(lo + 1, reps - 1)
        return draws[lo] + (draws[hi] - draws[lo]) * (x - lo)
    return [q(.025), q(.975)]


def holm(ps):
    order = sorted(range(len(ps)), key=ps.__getitem__)
    adj = [1.0] * len(ps)
    running = 0.0
    for j, idx in enumerate(order):
        running = max(running, (len(ps) - j) * ps[idx])
        adj[idx] = min(1.0, running)
    return adj


def summarize(path):
    content = Path(path).read_bytes()
    digest = sha256(content).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"S23 SHA-256 mismatch: expected {EXPECTED_SHA256}, got {digest}")
    groups = read_rows(content)
    pools, onsets, starts, base_counts = {}, defaultdict(list), defaultdict(int), {}
    missing_start = defaultdict(int)
    for tag, rows in groups.items():
        vals = [None] * len(rows)
        labels = [r["experiment"].strip() for r in rows]
        for i, lab in enumerate(labels):
            if lab in ACTIVE | CONTROL:
                adjacent = i > 0 and abs(float(rows[i]["sfromtot"]) - float(rows[i-1]["sfromtot"]) - 60.0) <= .001
                if i == 0 or labels[i-1] != lab or not adjacent:
                    kind = "exposure" if lab in ACTIVE else "control"
                    starts[(kind, lab, tag)] += 1
                    if i == 0:
                        missing_start[(kind, lab, tag)] += 1
                    else:
                        f = feature(rows, i, labels[i-1])
                        if f is not None:
                            onsets[(kind, lab, tag)].append(f)
            if lab == BASE:
                f = feature(rows, i, BASE)
                if f is not None and all(labels[j] == BASE for j in range(i-5, i)):
                    vals[i] = f
        pool = [vals[i] for i in range(len(vals)) if vals[i] is not None]
        pools[tag] = pool
        base_counts[tag] = len(pool)

    tag_scores = {"depth": {"exposure": {}, "control": {}}, "phase": {"exposure": {}, "control": {}}}
    tag_protocol_counts = {}
    protocol_counts = defaultdict(lambda: {"starts": 0, "eligible": 0, "no_prior": 0, "no_baseline_pool": 0})
    onset_count = 0
    for (kind, lab, tag), n in starts.items():
        key = (kind, lab)
        protocol_counts[key]["starts"] += n
        protocol_counts[key]["eligible"] += len(onsets[(kind, lab, tag)])
        protocol_counts[key]["no_prior"] += missing_start[(kind, lab, tag)]
        tag_protocol_counts[f"{tag}/{kind}/{lab}"] = {
            "observable_starts": n,
            "eligible_pre_onset_windows": len(onsets[(kind, lab, tag)]),
            "unobservable_transition": missing_start[(kind, lab, tag)],
            "has_same_tag_baseline_pseudo_starts": bool(pools[tag]),
        }
        if kind == "exposure":
            onset_count += len(onsets[(kind, lab, tag)])
        if not pools[tag] and onsets[(kind, lab, tag)]:
            protocol_counts[key]["no_baseline_pool"] += len(onsets[(kind, lab, tag)])
        if pools[tag]:
            for feat_i, feat_name in ((0, "depth"), (1, "phase")):
                rs = [rank(f[feat_i], [p[feat_i] for p in pools[tag]]) for f in onsets[(kind, lab, tag)]]
                if rs:
                    tag_scores[feat_name][kind].setdefault(tag, []).extend(rs)

    endpoints = {}
    for feat_name in ("depth", "phase"):
        per_cluster = defaultdict(list)
        by_tag = {}
        for tag, rs in tag_scores[feat_name]["exposure"].items():
            if rs:
                by_tag[tag] = median(rs) - .5
                per_cluster[cluster(tag)].append(by_tag[tag])
        vals = [sum(per_cluster[key]) / len(per_cluster[key]) for key in sorted(per_cluster)]
        ci = bootstrap_ci(vals) if vals else [None, None]
        endpoints[feat_name] = {
            "n_clusters": len(vals), "n_tags": len(by_tag),
            "effect_mean_rank_minus_0_5": sum(vals) / len(vals) if vals else None,
            "exact_two_sided_sign_flip_p": exact_sign_p(vals) if vals else None,
            "bootstrap95": ci, "tag_effects": by_tag,
            "leave_one_cluster_out": [sum(vals[:i] + vals[i+1:]) / (len(vals)-1) for i in range(len(vals))] if len(vals) > 1 else []
        }
        control_by_tag = {tag: median(rs) - .5 for tag, rs in tag_scores[feat_name]["control"].items() if rs}
        endpoints[feat_name]["control_tag_effects_descriptive"] = control_by_tag
    raw = [endpoints[x]["exact_two_sided_sign_flip_p"] if endpoints[x]["exact_two_sided_sign_flip_p"] is not None else 1.0 for x in ("depth", "phase")]
    adj = holm(raw)
    for i, name in enumerate(("depth", "phase")):
        endpoints[name]["holm_adjusted_p"] = adj[i]
        ci = endpoints[name]["bootstrap95"]
        endpoints[name]["equivalent_within_0_10"] = bool(ci[0] is not None and ci[0] > -.10 and ci[1] < .10 and endpoints[name]["n_clusters"] >= 5)
    exposed_clusters = min(endpoints["depth"]["n_clusters"], endpoints["phase"]["n_clusters"])
    signal = any(endpoints[n]["holm_adjusted_p"] < .05 and endpoints[n]["n_clusters"] >= 5 and all((x >= 0) == (endpoints[n]["effect_mean_rank_minus_0_5"] >= 0) for x in endpoints[n]["leave_one_cluster_out"]) for n in ("depth", "phase"))
    strong_null = exposed_clusters >= 5 and all(endpoints[n]["equivalent_within_0_10"] for n in ("depth", "phase"))
    verdict = "selection signal" if signal else "strong null" if strong_null else "inconclusive"
    return {
        "input": {"sha256": digest, "tags": len(groups)},
        "observable_starts": {
            "exposure": sum(v["starts"] - v["no_prior"] for (k, _), v in protocol_counts.items() if k == "exposure"),
            "control": sum(v["starts"] - v["no_prior"] for (k, _), v in protocol_counts.items() if k == "control"),
            "unobservable_transition_exposure": sum(v["no_prior"] for (k, _), v in protocol_counts.items() if k == "exposure"),
            "unobservable_transition_control": sum(v["no_prior"] for (k, _), v in protocol_counts.items() if k == "control"),
        },
        "protocol_counts": {f"{k}/{lab}": v for (k, lab), v in sorted(protocol_counts.items())},
        "tag_protocol_counts": tag_protocol_counts,
        "eligible_baseline_pseudo_starts": sum(base_counts.values()),
        "eligible_pre_onset_exposure_starts": onset_count,
        "matched_exposure_starts": onset_count - sum(v["no_baseline_pool"] for (k, _), v in protocol_counts.items() if k == "exposure"),
        "unmatched_observable_exposures": sum(v["no_baseline_pool"] for (k, _), v in protocol_counts.items() if k == "exposure"),
        "endpoints": endpoints, "verdict": verdict,
        "known_gap_tags": list(GAPS)
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--details", action="store_true")
    a = p.parse_args()
    print(json.dumps(summarize(a.input), indent=2, sort_keys=True))

if __name__ == "__main__": main()
