from __future__ import annotations
import argparse, bisect, csv, itertools, json, math, random, subprocess, sys
from collections import defaultdict
from statistics import median

ACTIVE = {"SON 05", "MFAS", "LFAS", "LFAS-DS", "Killer whale sound PB"}
CONTROL = {"Control approach", "Noise control PB"}
BASE = "Baseline"


def fnum(s):
    try:
        x = float(s)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def load(path):
    d = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            d[row["tagid"]].append(row)
    return {tag: sorted(rows, key=lambda r: float(r["sfromtot"])) for tag, rows in d.items()}


def preceding(rows, i, expected):
    if i < 5 or abs(float(rows[i]["sfromtot"]) - float(rows[i-1]["sfromtot"]) - 60) > .001:
        return None
    part = rows[i-5:i]
    if any(abs(float(part[j]["sfromtot"]) - float(part[j-1]["sfromtot"]) - 60) > .001 for j in range(1, 5)):
        return None
    if any(r["experiment"].strip() != expected for r in part):
        return None
    z = [fnum(r["depth"]) for r in part]
    if any(x is None for x in z):
        return None
    return (median(z), (z[-1] - z[0]) / 4)


def percentile(value, sorted_pool):
    return (bisect.bisect_left(sorted_pool, value) + bisect.bisect_right(sorted_pool, value)) / (2 * len(sorted_pool))


def flip(values):
    n = len(values)
    obs = abs(sum(values) / n)
    return sum(abs(sum(x*s for x, s in zip(values, signs))/n) >= obs - 1e-15
               for signs in itertools.product((-1, 1), repeat=n)) / (2 ** n)


def ci_boot(values):
    r = random.Random(83); n = len(values); q = []
    for _ in range(10000):
        q.append(sum(r.choice(values) for _ in range(n)) / n)
    q.sort()
    def at(p):
        x = p * 9999; lo = int(x); hi = min(lo+1, 9999)
        return q[lo] + (q[hi]-q[lo])*(x-lo)
    return [at(.025), at(.975)]


def derived(source):
    d = load(source)
    pools = {}; events = defaultdict(list); unobservable = defaultdict(int); totals = defaultdict(int)
    exposure_history = []
    for tag, rows in d.items():
        labels = [r["experiment"].strip() for r in rows]
        base = []
        for i in range(len(rows)):
            if labels[i] == BASE:
                z = preceding(rows, i, BASE)
                if z is not None: base.append(z)
            adjacent = i > 0 and abs(float(rows[i]["sfromtot"]) - float(rows[i-1]["sfromtot"]) - 60) <= .001
            if labels[i] in ACTIVE | CONTROL and (i == 0 or labels[i-1] != labels[i] or not adjacent):
                mode = "exposure" if labels[i] in ACTIVE else "control"
                totals[(mode, labels[i])]+=1
                if not adjacent: unobservable[(mode, labels[i])]+=1; continue
                z = preceding(rows, i, labels[i-1])
                if z is not None:
                    events[(mode, labels[i], tag)].append(z)
                    if mode == "exposure":
                        exposure_history.append((tag, labels[i-1], z[0]))
        pools[tag] = [[], []]
        for j in range(2): pools[tag][j] = sorted(z[j] for z in base)
    tag_effect = {"depth": {}, "phase": {}}
    controls = {"depth": {}, "phase": {}}
    protocol = defaultdict(lambda: {"starts":0,"eligible":0,"no_prior":0,"no_baseline_pool":0})
    for (mode, label, tag), obs in events.items():
        protocol[(mode,label)]["eligible"] += len(obs)
    for (mode, label), count in totals.items():
        protocol[(mode,label)]["starts"] = count
        protocol[(mode,label)]["no_prior"] = unobservable[(mode,label)]
    all_keys = {(mode, label, tag) for mode in ("exposure", "control") for label in (ACTIVE if mode=="exposure" else CONTROL) for tag in d}
    for mode, label, tag in all_keys:
        obs = events[(mode,label,tag)]
        if obs and not pools[tag][0]: protocol[(mode,label)]["no_baseline_pool"] += len(obs)
        if obs and pools[tag][0]:
            for j, name in enumerate(("depth","phase")):
                ranks = [percentile(z[j], pools[tag][j]) for z in obs]
                target = tag_effect if mode=="exposure" else controls
                target[name].setdefault(tag, []).extend(ranks)
    clusters = lambda t: "sw05_199" if t.startswith("sw05_199") else t
    result = {}
    for name in ("depth","phase"):
        tag = {t: median(v)-.5 for t,v in tag_effect[name].items()}
        bycluster = defaultdict(list)
        for t,v in tag.items(): bycluster[clusters(t)].append(v)
        vals = [sum(bycluster[k])/len(bycluster[k]) for k in sorted(bycluster)]
        result[name] = {"effects": tag, "n":len(vals), "mean":sum(vals)/len(vals) if vals else None,
                        "p":flip(vals) if vals else None,"ci":ci_boot(vals) if vals else [None,None],
                        "controls":{t:median(v)-.5 for t,v in controls[name].items()}}
    adj_raw = [result[x]["p"] if result[x]["p"] is not None else 1 for x in ("depth","phase")]
    order = sorted(range(2), key=lambda i: adj_raw[i]); adj=[1.0,1.0]; run=0
    for rank, ix in enumerate(order): run=max(run, (2-rank)*adj_raw[ix]); adj[ix]=min(run,1.0)
    for i,x in enumerate(("depth","phase")): result[x]["adj"] = adj[i]
    exposed = sum(v["starts"]-v["no_prior"] for (k,_),v in protocol.items() if k=="exposure")
    control = sum(v["starts"]-v["no_prior"] for (k,_),v in protocol.items() if k=="control")
    eligible = sum(v["eligible"] for (k,_),v in protocol.items() if k=="exposure")
    unmatched = sum(v["no_baseline_pool"] for (k,_),v in protocol.items() if k=="exposure")
    history = prior_depth_split(exposure_history, pools)
    return {"tags":len(d),"exposure_observable":exposed,"control_observable":control,
            "post_hoc_prior_label_depth_split": history,
            "exposure_unobservable_transition":sum(v["no_prior"] for (k,_),v in protocol.items() if k=="exposure"),
            "control_unobservable_transition":sum(v["no_prior"] for (k,_),v in protocol.items() if k=="control"),
            "eligible_exposure":eligible,"matched_exposure":eligible-unmatched,"unmatched_exposure":unmatched,
            "protocol":{f"{k}/{l}":v for (k,l),v in sorted(protocol.items())},"endpoints":result}


def prior_depth_split(exposure_history, pools):
    """Describe matched depth ranks by the prior window's label."""
    depth_by_prior = defaultdict(list)
    after_post_by_tag = defaultdict(list)
    post_exposure = {f"post {label}".casefold() for label in ACTIVE}
    post_control = {f"post {label}".casefold() for label in CONTROL}
    for tag, label, depth in exposure_history:
        if not pools[tag][0]:
            continue
        depth_rank = percentile(depth, pools[tag][0])
        depth_by_prior[label].append(depth_rank)
        if label.casefold() in post_exposure | post_control:
            after_post_by_tag[tag].append(depth_rank)
    tag_effects = [median(ranks) - .5 for ranks in after_post_by_tag.values()]
    return {
        "baseline_prior_depth_ranks": sorted(depth_by_prior[BASE], reverse=True),
        "post_exposure_prior_count": sum(len(ranks) for label, ranks in depth_by_prior.items()
                                         if label.casefold() in post_exposure),
        "post_control_prior_count": sum(len(ranks) for label, ranks in depth_by_prior.items()
                                        if label.casefold() in post_control),
        "other_prior_count": sum(len(ranks) for label, ranks in depth_by_prior.items()
                                 if label != BASE and label.casefold() not in post_exposure | post_control),
        "post_prior_tag_count": len(tag_effects),
        "post_prior_equal_tag_depth_shift": sum(tag_effects) / len(tag_effects) if tag_effects else None,
    }


def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--input",required=True); ap.add_argument("--score",required=True)
    a=ap.parse_args(); independent=derived(a.input)
    scored=json.load(open(a.score,encoding="utf-8"))
    assert independent["tags"]==scored["input"]["tags"]
    assert independent["exposure_observable"]==scored["observable_starts"]["exposure"]
    assert independent["control_observable"]==scored["observable_starts"]["control"]
    assert independent["exposure_unobservable_transition"]==scored["observable_starts"]["unobservable_transition_exposure"]
    assert independent["control_unobservable_transition"]==scored["observable_starts"]["unobservable_transition_control"]
    assert independent["eligible_exposure"]==scored["eligible_pre_onset_exposure_starts"]
    assert independent["matched_exposure"]==scored["matched_exposure_starts"]
    assert independent["unmatched_exposure"]==scored["unmatched_observable_exposures"]
    for key, v in independent["protocol"].items(): assert v==scored["protocol_counts"][key], key
    for name,v in independent["endpoints"].items():
        s=scored["endpoints"][name]
        assert v["effects"]==s["tag_effects"]
        assert v["controls"]==s["control_tag_effects_descriptive"]
        assert abs(v["mean"]-s["effect_mean_rank_minus_0_5"])<1e-12
        assert v["p"]==s["exact_two_sided_sign_flip_p"]
        assert all(abs(x-y)<1e-12 for x,y in zip(v["ci"],s["bootstrap95"]))
        assert v["adj"]==s["holm_adjusted_p"]
    print(json.dumps({"independent_check":"PASS", "exposure_observable":independent["exposure_observable"],
                      "eligible_exposure":independent["eligible_exposure"], "matched_exposure":independent["matched_exposure"],
                      "unmatched_exposure":independent["unmatched_exposure"], "endpoints":independent["endpoints"],
                      "post_hoc_prior_label_depth_split":independent["post_hoc_prior_label_depth_split"]}, indent=2,sort_keys=True))

if __name__=="__main__": main()
