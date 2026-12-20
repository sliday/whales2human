"""T02. At half a second before a projected start, predict a late return."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

S = 1_000_000_000
TABLE = "dswp-2014-2016-retagged-maor-2025.csv"
DEV = ("106a", "114b", "119b", "061b", "078a", "085a", "090a")
LATER = ("091a", "097a", "100b", "103a", "115b", "133a", "134a")
RELEASE = {"106a": 30655, "114b": 23390, "119b": 31620,
           "061b": 26830, "078a": 35600, "085a": 34260}


def checked(root, name):
    for manifest in ("inputs.sha256", "paired-opening.sha256", "late-return.sha256"):
        for line in Path(__file__).with_name(manifest).read_text().splitlines():
            digest, file = line.split()
            if file == name:
                with (root / name).open("rb") as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                        raise ValueError(f"Wrong release: {name}")
                return root / name
    raise ValueError(f"Missing checksum: {name}")


@dataclass(frozen=True)
class Call:
    row: int
    tag: str
    start: int
    role: str
    gaps: tuple
    pulse: float | None


def pulse(r, n):
    values = [float(r[f"IPI{i}"] or 0) for i in range(1, min(n, 5) + 1)]
    usable = [x for x in values if 0 < x < 65535]
    if len(usable) >= 3:
        m = median(usable)
        if sum(abs(x - m) <= .1 + 1e-10 for x in usable) >= 3:
            return m


def read_calls(root):
    records, focal = defaultdict(list), defaultdict(list)
    with checked(root, TABLE).open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"][2:]
            role = {("1.0", True): "B", ("0.0", False): "A"}.get(
                (r["Focal"], r["Whale"] == "1"), "?")
            n = int(r["nClicks"])
            gaps = tuple(round(float(r[f"ICI{k}"]) * S) for k in range(1, n)) if n <= 41 else ()
            c = Call(i, tag, round(float(r["TsTo"]) * S), role, gaps, pulse(r, n))
            if role == "B" and gaps:
                focal[tag[:3], n].append(c)
            records[tag, r["REC"]].append(c)
    disputed = set()
    for calls in focal.values():
        for i, a in enumerate(calls):
            for b in calls[:i]:
                if a.tag != b.tag and all(abs(x-y) <= 2_000_000 for x, y in zip(a.gaps, b.gaps)):
                    disputed.update((a.row, b.row))
    return records, disputed


def align(primary, companion, start, end):
    bins = defaultdict(list)
    for b in primary:
        if not start <= b.start <= end:
            for c in companion:
                bins[round((c.start-b.start)/S)].append((b, c))
    best, offset = 4, None
    for pairs in bins.values():
        if len(pairs) < best:
            continue
        count = Counter(c.row for pair in pairs for c in pair)
        gaps = [c.start-b.start for b, c in pairs if count[b.row] == count[c.row] == 1]
        if len(gaps) > best:
            best, offset = len(gaps), median(gaps)
        elif len(gaps) == best:
            offset = None
    return best, offset


def check_pulse(c, records, disputed):
    refs = [other.pulse for (tag, _), calls in records.items() if tag == c.tag and c not in calls
            for other in calls if other.role == "B" and other.row not in disputed and other.pulse is not None]
    reference = median(refs) if len(refs) >= 5 else None
    status = "unknown"
    if reference is not None and c.pulse is not None:
        status = "flag" if abs(c.pulse-reference) > .1 + 1e-10 else "consistent"
    print("pulse", c.tag, c.row, c.pulse, len(refs), reference, status)


def audit(records, disputed, trials, details):
    tags = defaultdict(list)
    rows = {}
    for (tag, _), calls in records.items():
        tags[tag].extend(calls)
        rows.update((c.row, c) for c in calls)
    counts = Counter()
    for r in trials:
        if not r.cue:
            continue
        calls = [rows[i] for i in (r.previous, r.current, r.cue, r.target)]
        cue, reply = calls[2:]
        if details:
            decision = reply.start - r.offset - S//2
            print("timing", r.cue, r.target, "start to return", (reply.start-cue.start)/S,
                  "end to return", (reply.start-cue.start-sum(cue.gaps))/S if cue.gaps else None,
                  "unfinished at decision", cue.start + sum(cue.gaps) > decision if cue.gaps else None)
        primary = tags[r.tag]
        level = 0
        for tag, other in sorted(tags.items()):
            if tag == r.tag or tag[:3] != r.tag[:3]:
                continue
            n, offset = align(primary, other, calls[0].start, calls[-1].start)
            level = max(level, 1)
            if offset is None:
                if details:
                    print("clock", r.current, tag, "unresolved")
                continue
            level = max(level, 2)
            links = []
            for b in calls:
                hits = [c for c in other if abs(c.start-b.start-offset) <= S//5]
                if len(hits) == 1 and sum(abs(hits[0].start-c.start-offset) <= S//5 for c in primary) == 1:
                    links.append(hits[0])
                else:
                    links.append(None)
            roles = "".join(c.role if c else "-" for c in links)
            if details:
                print("clock", r.current, tag, n, offset/S, roles, *(c.row if c else 0 for c in links))
            if "-" not in roles[1:]:
                level = max(level, 3)
            if roles[2] == "B":
                print("matched cue", r.cue, "primary pulse", cue.pulse,
                      "click counts", len(cue.gaps)+1, len(links[2].gaps)+1)
                check_pulse(links[2], records, disputed)
            if roles[1:] == "ABA":
                level = max(level, 4)
                for b in (calls[1], calls[-1]):
                    check_pulse(b, records, disputed)
                pairs = list(zip(calls[1:], links[1:]))
                strict = all(b.gaps and len(b.gaps) == len(c.gaps)
                             and max(abs(x-y) for x, y in zip(b.gaps, c.gaps)) <= 2_000_000
                             for b, c in pairs)
                d, a, t = [c.start-b.start for b, c in pairs]
                print("reciprocal", r.tag, r.current, r.cue, r.target, tag,
                      "prior", roles[0], "gaps", strict, "B-A ms", (d-a)/1e6, (t-a)/1e6)
        counts[("no companion", "no clock", "partial", "role conflict", "reciprocal")[level]] += 1
    print("companions", dict(counts))


def sensors(root, tag):
    year = 14 if tag in DEV[:3] else 15 if tag in DEV + LATER[:3] else 16
    suffix = 13 if tag == "134a" else 10
    f = checked(root, f"S06/sw{year}_{tag}prh{suffix}.mat")
    d = loadmat(f, variable_names=["p", "pitch", "fs"], squeeze_me=True)
    fs = float(d["fs"])
    x = np.column_stack((d["p"], d["pitch"]))
    if tag in RELEASE:
        x = x[:int(fs * (RELEASE[tag] - 30))]
    return x, fs


@dataclass(frozen=True)
class Trial:
    tag: str
    rec: str
    previous: int
    current: int
    cue: int
    target: int
    offset: int | None
    distinct: bool
    features: tuple


def select(root, records, disputed, tags):
    trials, unknown = [], []
    for tag in tags:
        x, fs = sensors(root, tag)
        counts = Counter()
        for (t, rec), calls in sorted(records.items()):
            if t != tag:
                continue
            calls.sort(key=lambda c: (c.start, c.row))
            times = Counter(c.start for c in calls)
            b = [c for c in calls if c.role == "B"]
            counts.update(records=1, marks=len(calls), wearers=len(b), first=int(bool(b)))
            for i, cur in enumerate(b[1:], 1):
                prev = b[i-1]
                period = cur.start - prev.start
                beat = cur.start + period
                now, boundary = beat - S//2, beat - 2*S
                nxt = b[i+1] if i+1 < len(b) else None
                if any(c.row in disputed or not c.gaps or min(c.gaps) <= 0 for c in (prev, cur)):
                    counts["bad_history"] += 1
                elif not 2*S <= period <= 8*S:
                    counts["period"] += 1
                elif any(c.start + sum(c.gaps) >= now for c in (prev, cur)):
                    counts["unfinished"] += 1
                elif any(c.role == "?" or times[c.start] > 1 for c in calls if prev.start <= c.start <= now):
                    counts["ambiguous"] += 1
                elif nxt and nxt.start <= now:
                    counts["underway"] += 1
                else:
                    k = int(boundary * fs // S)
                    j = k - round(2*fs)
                    if j < 0 or k >= len(x) or not np.isfinite(x[j:k+1]).all():
                        counts["sensor"] += 1
                        continue
                    others = [c for c in calls if c.role == "A" and boundary < c.start <= now]
                    a = others[-1] if others else None
                    history = [c for c in calls if boundary - 10*S < c.start <= boundary]
                    ages = [(boundary - c.start)/S for c in history if c.role == "A"]
                    p = period/S
                    features = (p, p*p, sum(cur.gaps)/S, len(cur.gaps)+1, sum(prev.gaps)/S,
                                sum(c.role == "B" for c in history), len(ages), min(ages, default=10),
                                *x[k], *(x[k] - x[j]))
                    key = (tag, rec, prev.row, cur.row, a.row if a else 0)
                    if not nxt or nxt.start > now + 8*S:
                        counts["missing_cue" if a else "missing_other"] += 1
                        unknown.append(Trial(*key, 0, None, False, features))
                        continue
                    if nxt.row in disputed or times[nxt.start] > 1:
                        counts["bad_target_cue" if a else "bad_target_other"] += 1
                        unknown.append(Trial(*key, nxt.row, None, False, features))
                        continue
                    distinct = (a is not None and None not in (a.pulse, cur.pulse, nxt.pulse)
                                and abs(a.pulse - cur.pulse) > .2 + 1e-10
                                and abs(nxt.pulse - cur.pulse) <= .1 + 1e-10)
                    trials.append(Trial(*key, nxt.row, nxt.start - beat, distinct, features))
                    counts["scored"] += 1
        print("selection", tag, dict(counts))
    if len({r.target for r in trials}) != len(trials):
        raise ValueError("Repeated target")
    return trials, unknown


def predict(train, test):
    data = np.array([r.features for r in train + test])
    ref = data[:len(train)]
    sd = ref.std(axis=0)
    z = (data - ref.mean(axis=0)) / np.where(sd > 0, sd, 1)
    x = np.column_stack((np.ones(len(z)), z))
    fit = x[:len(train)]
    y = np.array([r.offset >= S//2 for r in train], float)
    beta = np.zeros(x.shape[1])
    penalty = np.diag([0] + [5] * (len(beta)-1))
    for _ in range(60):
        p = expit(fit @ beta)
        grad = fit.T @ (p-y) + penalty @ beta
        delta = np.linalg.solve((fit.T * (p*(1-p))) @ fit + penalty, grad)
        beta -= delta
        if np.max(abs(delta)) < 1e-10:
            return y.mean(), expit(x[len(train):] @ beta)
    raise RuntimeError("The baseline fit did not converge")


def diagnose(rows, unknown, y, cue, prior, base, gain, missing_base):
    terms = []
    for p in (base, prior):
        terms.extend((2*np.mean(cue*(y-p)*(1-p)), np.mean(cue*(1-p)**2)))
    exposed = missing_base[[bool(r.cue) for r in unknown]]
    for late in (0, 1):
        extra = (exposed-late)**2 - (2*exposed/(1+exposed)-late)**2
        terms.append((gain[cue].sum() + extra.sum()) / (len(rows)+len(unknown)))
    return terms


def evaluate(name, train, test, unknown, tags, details):
    scores = []
    checks = []
    for tag in tags:
        rows = [r for r in test if r.tag == tag]
        if not rows:
            print(name, tag, "no scored cases")
            continue
        missing = [r for r in unknown if r.tag == tag]
        prior, probs = predict([r for r in train if r.tag != tag], rows + missing)
        base = probs[:len(rows)]
        cue = np.array([bool(r.cue) for r in rows])
        distinct = np.array([r.distinct for r in rows])
        y = np.array([r.offset >= S//2 for r in rows], float)
        raised = 2*base / (1 + base)
        update = np.where(cue, raised, base)
        gain = (base-y)**2 - (raised-y)**2
        checks.append(diagnose(rows, missing, y, cue, prior, base, gain, probs[len(rows):]))
        if details:
            for r, p in zip(missing, probs[len(rows):]):
                print("unknown", name, tag, r.previous, r.current, r.cue, r.target, f"{p:.12f}")
        groups = defaultdict(list)
        for i, r in enumerate(rows):
            groups[r.rec].append(i)
            if details:
                print("case", name, tag, r.previous, r.current, r.cue, r.target,
                      r.offset/S, int(y[i]), int(distinct[i]), f"{base[i]:.12f}", f"{update[i]:.12f}")
        # Each position receives the cue on exactly this fraction of cyclic offsets.
        rotated = sum(gain[g].sum() * cue[g].mean() for g in groups.values()) / len(rows)
        metric = np.array([np.mean((p-y)**2) for p in (prior, base, update)]
                          + [np.mean(gain*cue), rotated, np.mean(gain*distinct)])
        print(name, tag, "n", len(rows), "records", len(groups),
              "late/cue", int(y[cue].sum()), int(cue.sum()),
              "late/other", int(y[~cue].sum()), int((~cue).sum()),
              "late/distinct", int(y[distinct].sum()), int(distinct.sum()),
              "scores", *[f"{v:.8f}" for v in metric])
        scores.append(metric)
    savings = np.array(scores)[:, 3]
    tail = np.mean([np.dot(sign, savings) >= savings.sum() - 1e-12
                    for sign in product((-1, 1), repeat=len(savings))])
    omit = (savings.sum() - savings) / (len(savings)-1)
    print(name, "mean", *[f"{v:.8f}" for v in np.mean(scores, axis=0)],
          "sign", tail, "omit", omit.min(), omit.max())
    print(name, "linear and quadratic terms (baseline, fraction), missing bounds",
          *[f"{v:.8f}" for v in np.mean(checks, axis=0)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--later", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    records, disputed = read_calls(args.root)
    dev, missed = select(args.root, records, disputed, DEV)
    print("Scores: training fraction, baseline, update, saving, rotation, pulse-screen saving")
    evaluate("development", dev, dev, missed, DEV, args.details)
    audit(records, disputed, dev, args.details)
    busiest = Counter(r.tag for r in dev).most_common(1)[0][0]
    reduced = [r for r in dev if r.tag != busiest]
    evaluate("omit-"+busiest, reduced, reduced, missed, [t for t in DEV if t != busiest], False)
    if args.later:
        later, unknown = select(args.root, records, disputed, LATER)
        evaluate("later", dev, later, unknown, LATER, args.details)
        audit(records, disputed, later, args.details)


if __name__ == "__main__":
    main()
