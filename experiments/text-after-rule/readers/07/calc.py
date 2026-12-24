"""Packet 07: tempo before onset. Usage: calc.py DATA_FOLDER"""
import csv, hashlib, json, math, random, re, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(sys.argv[1])
SRC = DATA / "S01" / "sperm-whale-dialogues.csv"
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
MAIN = "106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 115b 133b 134a".split()
SWAP = "106b 114a 119b 061b 078c 085a 090b 091a 097a 100a 115b 133a 134a".split()

assert hashlib.sha256(SRC.read_bytes()).hexdigest() == SHA
rows = []
for line, r in enumerate(csv.DictReader(open(SRC, newline="")), start=2):
    r = {k: v.strip() for k, v in r.items()}
    m = re.match(r"^(sw\d+)([a-z])", r["REC"])
    n = int(r["nClicks"])
    gaps = [float(r[f"ICI{k}"]) for k in range(1, 29)][: n - 1]
    rows.append(dict(line=line, rec=r["REC"], day=m[1], tag=(m[1] + m[2])[2:], n=n, g=gaps,
                     w=r["Whale"], t=float(r["TsTo"])))


# ---------------------------------------------------------------- accounting
def close(a, b):
    return all(abs(x - y) <= 0.002 for x, y in zip(a, b))


def retained(cross):
    usable = [r for r in rows if r["w"] not in ("", "NA", "#N/A") and math.isfinite(r["t"]) and r["n"] >= 3
              and all(math.isfinite(x) and x >= 0.015 for x in r["g"])]
    in_rec, in_day, keep = defaultdict(list), defaultdict(list), []
    for r in usable:
        if any(close(r["g"], g) for g in in_rec[r["rec"], r["n"]]):
            continue
        in_rec[r["rec"], r["n"]].append(r["g"])
        if cross:
            if any(tag != r["tag"] and close(r["g"], g) for tag, g in in_day[r["day"], r["n"]]):
                continue
            in_day[r["day"], r["n"]].append((r["tag"], r["g"]))
        keep.append(dict(r))
    kinds = defaultdict(list)
    for r in keep:
        med = statistics.median(r["g"])
        r["kind"] = (r["n"], tuple(x > 1.5 * med for x in r["g"]))
        r["logt"] = math.log(sum(r["g"]) / len(r["g"]))
        kinds[r["kind"]].append(r["logt"])
    mean = {k: sum(v) / len(v) for k, v in kinds.items()}
    for r in keep:
        r["z"] = r["logt"] - mean[r["kind"]]
        c, r["clicks"] = r["t"], [r["t"]]
        for x in r["g"]:
            c += x
            r["clicks"].append(c)
    return usable, keep


def account(cross):
    usable, keep = retained(cross)
    by_rec, recs = defaultdict(list), defaultdict(set)
    for r in keep:
        by_rec[r["rec"]].append(r)
        recs[r["day"]].add(r["rec"])
    targets = []
    for r in keep:
        other = [q for q in by_rec[r["rec"]] if q["w"] != r["w"]]
        near = [q for q in other if 0 < r["t"] - q["t"] <= 5]
        far = [q for q in other if abs(r["t"] - q["t"]) > 15]
        if near and far and len(recs[r["day"]]) > 1 and len(recs) > 1:
            targets.append((r, near, far))
    per_day = Counter(r["day"] for r, _, _ in targets)
    dist = lambda a, b: abs(a["z"] - b["z"])
    mean = lambda v: sum(v) / len(v)
    day_step = {d: mean([mean([dist(r, q) for q in far]) - mean([dist(r, q) for q in near])
                         for r, near, far in targets if r["day"] == d]) for d in sorted(per_day)}
    out = dict(usable=len(usable), kept=len(keep), eligible=len(targets),
               episodes=len({r["rec"] for r, _, _ in targets}), days=len(per_day),
               days_positive=sum(v > 0 for v in day_step.values()), contrast=mean(list(day_step.values())))
    for guard in (0.0, 0.25):
        part = defaultdict(lambda: [0, 0.0, 0.0])
        for r, near, far in targets:
            F = mean([dist(r, q) for q in far])
            for a in near:
                wt = 1 / (len(near) * per_day[r["day"]] * len(per_day))
                k = sum(r["t"] - c > guard for c in a["clicks"])
                b = "all" if k == a["n"] else ("two_plus" if k >= 2 else "under_two")
                fa = [dist(r, q) for q in far if q["w"] == a["w"]]
                D = dist(r, a)
                terms = [("F-S", F - mean(fa)), ("S-D", mean(fa) - D)] if fa else [("unmatched", F - D)]
                for name, v in terms:
                    p = part[f"{b}:{name}"]
                    p[0] += 1; p[1] += wt; p[2] += wt * v
        out[f"partition_guard_{guard}"] = {k: dict(pairs=v[0], weight=v[1], contribution=v[2])
                                           for k, v in sorted(part.items())}
        out[f"all_marks_S_minus_D_share_guard_{guard}"] = part["all:S-D"][2] / out["contrast"]
    return out


# ---------------------------------------------------------------- forecast
def predict(target, rec_rows, guard=0.0):
    """Fate and three log predictions from the rows of one REC. The target's own gaps are never read."""
    t, b = target["t"], target["w"]
    others = [r for r in rec_rows if r is not target]
    tied = lambda r: any(q is not r and q["t"] == r["t"] for q in rec_rows)
    if tied(target):
        return "1a tie at target", None
    cand = [r for r in others if r["w"] != b and 0 < t - r["t"] <= 5]
    if not cand:
        return "1b no other role in 5 s", None
    N = max(cand, key=lambda r: r["t"])
    if tied(N):
        return "1c tie at N", None
    cand = [r for r in others if r["w"] == N["w"] and r["t"] < N["t"] and t - r["t"] <= 15]
    if not cand:
        return "2a no older start of A", None
    O = max(cand, key=lambda r: r["t"])
    if tied(O):
        return "2b tie at O", None
    cand = [r for r in others if r["w"] == b and 0 < t - r["t"] <= 15]
    if not cand:
        return "2c no prior B", None
    P = max(cand, key=lambda r: r["t"])
    if tied(P):
        return "2d tie at P", None
    trio = (N, O, P)
    if any(not r["g"] or not r["t"] + r["g"][0] < t for r in trio):
        return "3a second mark not before B", None
    if any(not math.isfinite(r["g"][0]) or r["g"][0] < 0.015 for r in trio):
        return "3b first gap under 0.015", None
    times = [t] + [x for r in trio for x in (r["t"], r["t"] + r["g"][0])]
    if any(abs(times[i] - times[j]) <= 0.002 for i in range(7) for j in range(i)):
        return "3c clicks within 2 ms", None
    if guard and any(not t - (r["t"] + r["g"][0]) > guard for r in trio):
        return "3d second mark inside guard", None
    n, o, p = (math.log(r["g"][0]) for r in trio)
    fresh, old = 0.75 * p + 0.25 * n, 0.75 * p + 0.25 * o
    return "forecast", dict(fresh=fresh, old=old, mid=(fresh + old) / 2, p=p, lines=(N["line"], O["line"], P["line"]),
                            p_before_o=P["t"] + P["g"][0] < O["t"])


def truncate(target, rec_rows):
    """Only marks that exist at the target's first click (plus a possible tie at it)."""
    cut = []
    for r in rec_rows:
        if r is target:
            cut.append(dict(r, g=[]))
        elif r["t"] <= target["t"]:
            c, g = r["t"], []
            for x in r["g"]:
                c += x
                if not c < target["t"]:
                    break
                g.append(x)
            cut.append(dict(r, g=g))
    return cut


def run(tags, guard=0.0, drop=(), only=None, check=False):
    by_rec = defaultdict(list)
    for r in rows:
        if r["tag"] in tags and r["day"] not in drop:
            by_rec[r["rec"]].append(r)
    fate, scored, changed = Counter(), defaultdict(list), 0
    for rec_rows in by_rec.values():
        for r in rec_rows:
            f, pr = predict(r, rec_rows, guard)
            if check:
                cut = truncate(r, rec_rows)
                same = predict(next(q for q in cut if q["line"] == r["line"]), cut, guard)
                changed += same != (f, pr)
            if pr is None:
                fate[f] += 1
            elif only and not only(pr):
                fate["outside subset"] += 1
            elif not r["g"]:
                fate["4a outcome missing"] += 1
            elif not 0.015 <= r["g"][0] <= 1:
                fate["4b outcome outside range"] += 1
            else:
                fate["scored"] += 1
                y = math.log(r["g"][0])
                scored[r["day"]].append({k: abs(pr[k] - y) for k in ("mid", "fresh", "old", "p")})
    days = sorted(scored)
    err = {k: {d: sum(e[k] for e in scored[d]) / len(scored[d]) for d in days} for k in ("mid", "fresh", "old", "p")}
    mean = lambda v: sum(v) / len(v)
    gain = {d: err["mid"][d] - err["fresh"][d] for d in days}
    out = dict(targets=sum(fate.values()), fate=dict(sorted(fate.items())), scored=fate["scored"], dates=len(days),
               per_date={d: len(scored[d]) for d in days}, gain_by_date=gain,
               error={k: mean(list(v.values())) for k, v in err.items()})
    out["gain"] = out["error"]["mid"] - out["error"]["fresh"]
    everything = [e for d in days for e in scored[d]]
    out["pooled_error"] = {k: mean([e[k] for e in everything]) for k in err}
    lodo = [mean([gain[e] for e in days if e != d]) for d in days]
    out["lodo"] = [min(lodo), max(lodo)]
    out["dates_positive"] = sum(v > 0 for v in gain.values())
    if check:
        out["changed_without_later_marks"] = changed
        rng = random.Random(1866)
        boot = sorted(mean([gain[d] for d in rng.choices(days, k=len(days))]) for _ in range(10000))
        out["bootstrap"] = [boot[249], boot[9749]]
    out["rule"] = dict(size=out["scored"] >= 100 and len(days) >= 6, gain=out["gain"] >= 0.01, lodo=min(lodo) > 0,
                       beats_old=out["error"]["fresh"] < out["error"]["old"], beats_p=out["error"]["fresh"] < out["error"]["p"])
    r = out["rule"]
    out["verdict"] = "inconclusive" if not r["size"] else ("retain the update" if all(r.values()) else "retire this specific rule")
    return out


raw = Counter(r["tag"] for r in rows)
res = dict(raw_rows_by_tag=dict(sorted(raw.items())),
           accounting=dict(within_rec=account(False), cross_tag=account(True)),
           primary=run(MAIN, check=True), guard_025=run(MAIN, guard=0.25), swap_tags=run(SWAP),
           omit_090_091=run(MAIN, drop=("sw090", "sw091")), p_before_o=run(MAIN, only=lambda p: p["p_before_o"]))
print(json.dumps(res, indent=1))
