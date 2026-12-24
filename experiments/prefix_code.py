"""T-1815 prefix-free coda-type templates.

python3 -I experiments/prefix_code.py DATA_DIR --gate
python3 -I experiments/prefix_code.py DATA_DIR
"""
import csv
import hashlib
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

SEED = 20261224
REPS = 200
UNKNOWN = {"", "#N/A", "NA", "N/A", "?", "None", "none"}
SOURCES = {
    "S02": ("S02/pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S01": ("S01/DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
}


def load(root, archive, min_calls=5):
    name, digest = SOURCES[archive]
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected input: {name}")
    grouped = defaultdict(list)
    dates = defaultdict(set)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if archive == "S02":
                clan, typ, n, date = r["clan_name"], r["coda_type"], int(r["nclicks"]), r["date"]
            else:
                clan, typ, n, date = r["Clan"], r["CodaType"], int(r["nClicks"]), r["Date"]
            if (clan.strip() in UNKNOWN or typ.strip() in UNKNOWN
                    or typ.strip().endswith("-NOISE") or n < 2 or n > 31):
                continue
            try:
                gaps = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            except (ValueError, KeyError):
                continue
            if any(g <= 0 for g in gaps):
                continue
            key = (clan.strip(), typ.strip())
            grouped[key].append(gaps)
            dates[key].add(date.strip())
    templates = {}
    mixed = []
    for key, rows in grouped.items():
        if len({len(x) for x in rows}) != 1:
            mixed.append(key)
            continue
        if len(rows) >= min_calls and len(dates[key]) >= 2:
            templates[key] = tuple(statistics.median(x) for x in zip(*rows))
    if mixed:
        print(f"{archive}: excluded {len(mixed)} mixed-click-count groups: {mixed}")
    return templates


def pairs(templates, omit=None):
    out = []
    for (ca, ta), a in templates.items():
        if ca == omit:
            continue
        for (cb, tb), b in templates.items():
            if ca == cb and len(a) < len(b):
                out.append(((ca, ta), a, (cb, tb), b))
    return out


def collision(a, b, tolerance=.10):
    m = len(a)
    ratios = sorted(b[i] / a[i] for i in range(m))
    scale = ratios[m // 2]  # frozen upper median, including even m
    if not .5 <= scale <= 2:
        return None
    if all(abs(b[i] - scale * a[i]) <= tolerance * scale * a[i] + 1e-12 for i in range(m)):
        return scale
    return None


def count(templates, pairset, tolerance=.10):
    hits = []
    for ka, _, kb, _ in pairset:
        a, b = templates[ka], templates[kb]
        scale = collision(a, b, tolerance)
        if scale is not None:
            hits.append((ka, kb, len(a), len(b), scale))
    return hits


def decoys(templates, pairset, reps=REPS, tolerance=.10, seed=SEED):
    rng = random.Random(seed)
    keys = sorted(templates)
    values = []
    for _ in range(reps):
        shuffled = {}
        for key in keys:
            gaps = list(templates[key])
            rng.shuffle(gaps)
            shuffled[key] = tuple(gaps)
        values.append(len(count(shuffled, pairset, tolerance)) / len(pairset))
    return sorted(values)


def summarize(real, ds):
    med = statistics.median(ds)
    p5 = ds[max(0, int(.05 * len(ds)) - 1)]
    tail = sum(x <= real + 1e-15 for x in ds) / len(ds)
    reduction = (med - real) / med if med else None
    return dict(real=real, median=med, p5=p5, tail=tail, reduction=reduction)


def line(label, s):
    red = "--" if s["reduction"] is None else f"{s['reduction']:+.3%}"
    print(f"{label}: real {s['real']:.9f}; decoy median {s['median']:.9f}; "
          f"p5 {s['p5']:.9f}; reduction {red}; decoys <= real {s['tail']:.3f}")


def run(templates, label, details=False):
    ps = pairs(templates)
    real_hits = count(templates, ps)
    real = len(real_hits) / len(ps)
    ds = decoys(templates, ps)
    s = summarize(real, ds)
    print(f"\n{label}: templates {len(templates)}, clans {len({k[0] for k in templates})}, "
          f"pairs {len(ps)}, collisions {len(real_hits)}")
    line("primary", s)
    if details:
        for h in real_hits:
            print("  collision", h)
    clans = sorted({k[0] for k in templates})
    for clan in clans:
        sub = [(ka, a, kb, b) for ka, a, kb, b in ps if ka[0] == clan]
        if sub:
            print(f"  clan {clan}: pairs {len(sub)}, real collisions {len(count(templates, sub))}, "
                  f"rate {len(count(templates, sub)) / len(sub):.9f}")
    omission = []
    for clan in clans:
        subtemplates = {k: v for k, v in templates.items() if k[0] != clan}
        sub = pairs(subtemplates)
        if not sub:
            continue
        r = len(count(subtemplates, sub)) / len(sub)
        vals = decoys(subtemplates, sub)
        p5 = vals[max(0, int(.05 * len(vals)) - 1)]
        omission.append((clan, r, p5))
        print(f"  omit {clan}: pairs {len(sub)}, real {r:.9f}, decoy p5 {p5:.9f}")
    return s, omission, real_hits


def main(root, gate=False):
    loaded = {a: load(Path(root), a) for a in SOURCES}
    for a, t in loaded.items():
        ps = pairs(t)
        print(f"{a}: templates {len(t)}, clans {len({k[0] for k in t})}, pairs {len(ps)}")
    if gate:
        return
    results = {}
    for a, t in loaded.items():
        results[a] = run(t, a, True)
        for tol in (.05, .15):
            ps = pairs(t)
            real = len(count(t, ps, tol)) / len(ps)
            ds = decoys(t, ps, tolerance=tol)
            line(f"{a} sensitivity tolerance {tol}", summarize(real, ds))
        t10 = load(Path(root), a, 10)
        ps10 = pairs(t10)
        if ps10:
            real = len(count(t10, ps10)) / len(ps10)
            ds = decoys(t10, ps10)
            line(f"{a} sensitivity >=10 calls", summarize(real, ds))
    cov2 = len({k[0] for k in loaded["S02"]}) >= 5 and len(pairs(loaded["S02"])) >= 100
    cov1 = len({k[0] for k in loaded["S01"]}) >= 2 and len(pairs(loaded["S01"])) >= 20
    s2, om2, _ = results["S02"]
    s1 = results["S01"][0]
    g1 = cov2 and s2["reduction"] is not None and s2["real"] <= s2["p5"] and s2["reduction"] >= .5
    g2 = cov1 and s1["reduction"] is not None and s1["real"] <= s1["p5"] and s1["reduction"] >= .5
    g3 = cov2 and all(r <= p5 for _, r, p5 in om2)
    print(f"Gates: coverage S02 {cov2}, S01 {cov1}; G1 {g1}; G2 {g2}; G3 {g3}")
    if (cov2 and s2["real"] >= s2["median"]) or (cov1 and s1["real"] >= s1["median"]):
        verdict = "failed structurally"
    elif g1 and g2 and g3:
        verdict = "prefix-free structure supported (exploratory)"
    else:
        verdict = "inconclusive"
    print(f"VERDICT: {verdict}")


if __name__ == "__main__":
    main(sys.argv[1], "--gate" in sys.argv)
