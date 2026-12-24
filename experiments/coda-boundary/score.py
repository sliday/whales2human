"""Type-change turn point. Method in plan.md. Python 3.11+, standard library only."""

import argparse
import csv
import random
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from math import log, log2, sqrt
from pathlib import Path
from statistics import mean

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = ("106a", "114b", "119a", "061b", "078a", "085a", "090a")
LATER = ("091a", "097a", "100b", "103a", "115b", "133a", "134a")
PANELS = (("development", DEV), ("later", LATER))
SAME = (("078a", "085a"), ("114b", "133a"), ("091a", "097a"))
RELEASE = dict(zip("061b 078a 085a 090b 106a 106b 114b 119a 119b".split(),
                   (26830, 35600, 34260, 32485, 30655, 32175, 23390, 33470, 31620)))
SEC = 1_000_000
TOL = 2000
EDGES = [x * 1000 for x in (50, 80, 110, 150, 200, 270, 370)]
FLAG_BITS = 2.0


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    start: int
    gaps: tuple
    clicks: int
    kind: str

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def marks(self):
        return tuple(accumulate(self.gaps, initial=self.start))

    @property
    def end(self):
        return self.start + sum(self.gaps)

    @property
    def released(self):
        return self.tag in RELEASE and self.end >= (RELEASE[self.tag] - 30) * SEC


def micros(text):
    return round(Decimal(text or "0") * SEC)


def read(path, verify=True):
    if verify and sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Input differs from the pinned S19A table")
    calls = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            role = int(r["Whale"])
            if r["Focal"] == "" and r["Tag"] == "sw133b" and role > 1 and r["IDN"] == "0":
                continue
            if float(r["Focal"]) != (role == 1):
                raise SystemExit(f"Role and Focal disagree at line {i}")
            gaps = []
            for j in range(1, int(r["nClicks"])):
                gap = micros(r.get(f"ICI{j}"))
                if gap <= 0:
                    break
                gaps.append(gap)
            calls.append(Call(i, r["REC"], role, micros(r["TsTo"]), tuple(gaps),
                              int(r["nClicks"]), r["guy_coda_type"]))
    return calls


def group(items, key):
    out = defaultdict(list)
    for x in items:
        out[key(x)].append(x)
    return out


def disputes(calls):
    flags = set()
    blocks = group((c for c in calls if c.role == 1 and c.gaps),
                   lambda c: (c.tag[:3], len(c.gaps)))
    for block in blocks.values():
        for a, b in combinations(block, 2):
            if a.tag != b.tag and all(abs(x - y) <= TOL for x, y in zip(a.gaps, b.gaps)):
                flags.update((a.row, b.row))
    return flags


def complete(c):
    return (len(c.gaps) == c.clicks - 1 and len(c.gaps) >= 3
            and all(15000 <= g <= 600000 for g in c.gaps))


def predecessor(seq, a):
    """Latest earlier start of the same role, if within 10 s."""
    same = [c for c in seq if c.role == a.role and c.start < a.start]
    if not same:
        return None
    p = max(same, key=lambda c: (c.start, c.row))
    return p if a.start - p.start <= 10 * SEC else None


@dataclass(frozen=True)
class Case:
    a: Call
    p: Call
    last: Call
    target: Call
    activity: tuple

    @property
    def tag(self):
        return self.a.tag

    @property
    def y(self):
        return int(self.target.role == 1)

    @property
    def lead(self):
        return (self.target.start - self.a.end) / SEC

    @property
    def block(self):
        return (self.a.rec, self.a.role)

    def base(self):
        a = self.a
        return (log((a.end - self.last.start) / SEC), *self.activity,
                log((a.start - self.p.start) / SEC), a.clicks, (a.end - a.start) / SEC)


def select(seq, disputed, counts):
    """Rules 1-9 of the plan, in order. The target role is read only to build the case."""
    cases = []
    for a in seq:
        if a.role <= 1:
            continue
        t = a.end
        others = [c for c in seq if c.row != a.row]
        p = predecessor(seq, a)
        recent = [c for c in seq if a.start - 10 * SEC <= c.start < a.start]
        past = sorted((c for c in recent if c.role == 1), key=lambda c: c.start)
        future = sorted((c for c in others if c.start > t), key=lambda c: c.start)
        if not complete(a):
            reason = "1 incomplete or out of range"
        elif p is None:
            reason = "2 no predecessor"
        elif any(a.start <= m <= t for c in seq if c.role == 1 for m in c.marks):
            reason = "4 B active"
        elif any(a.start < c.start <= t for c in others):
            reason = "5 other start"
        elif not past or (len(past) > 1 and past[-1].start == past[-2].start):
            reason = "6 no unique recent B"
        elif not future or future[0].start > t + 5 * SEC:
            reason = "7 no target in 5 s"
        elif future[0].start <= t + SEC // 10:
            reason = "7 early"
        elif len(future) > 1 and future[0].start == future[1].start:
            reason = "7 tie"
        elif past[-1].row in disputed or future[0].row in disputed:
            reason = "8 disputed"
        elif a.released or past[-1].released or future[0].released:
            reason = "9 release"
        else:
            reason = "kept"
            cases.append(Case(a, p, past[-1], future[0],
                              (len(past), len(recent) - len(past))))
        counts[reason] += 1
    return cases


def between_table(calls, tags):
    pairs = Counter()
    for seq in group((c for c in calls if c.tag in tags), lambda c: c.rec).values():
        for a in seq:
            if a.role > 1 and not a.released:
                p = predecessor(seq, a)
                if p is not None:
                    pairs[p.kind, a.kind] += 1
    kinds = {k for pair in pairs for k in pair}
    totals = Counter()
    for (prev, _), n in pairs.items():
        totals[prev] += n
    k = len(kinds) + 1
    return lambda prev, cur: -log2((pairs[prev, cur] + 0.5) / (totals[prev] + 0.5 * k))


def bins(c):
    return tuple(bisect_right(EDGES, g) for g in c.gaps[:3])


def inside_table(calls, tags):
    counts, totals = Counter(), Counter()
    for c in calls:
        if c.tag in tags and c.role > 1 and complete(c) and not c.released:
            x, y, z = bins(c)
            counts.update([(x, y), (y, z)])
            totals.update([x, y])
    return lambda i, j: -log2((counts[i, j] + 0.5) / (totals[i] + 4))


def cues(calls, tags):
    between, inside = between_table(calls, tags), inside_table(calls, tags)

    def encode(case):
        _, y, z = bins(case.a)
        return between(case.p.kind, case.a.kind), inside(y, z)
    return encode


def solve(matrix, rhs):
    a = [row + [v] for row, v in zip(matrix, rhs)]
    for i in range(len(a)):
        k = max(range(i, len(a)), key=lambda j: abs(a[j][i]))
        a[k], a[i] = a[i], a[k]
        a[i] = [v / a[i][i] for v in a[i]]
        for j in range(len(a)):
            if j != i:
                a[j] = [v - a[j][i] * w for v, w in zip(a[j], a[i])]
    return [row[-1] for row in a]


def ridge(x, y):
    center = mean(y)
    cols = list(zip(*x))
    mu = [mean(c) for c in cols]
    sd = [sqrt(mean((v - m) ** 2 for v in c)) or 1.0 for c, m in zip(cols, mu)]
    z = [[(v - m) / s for v in c] for c, m, s in zip(cols, mu, sd)]
    gram = [[sum(p * q for p, q in zip(u, v)) + 10 * (i == j) for j, v in enumerate(z)]
            for i, u in enumerate(z)]
    rhs = [sum(p * (q - center) for p, q in zip(u, y)) for u in z]
    coef = [v / s for v, s in zip(solve(gram, rhs), sd)]

    def predict(row):
        value = center + sum((p - m) * w for p, m, w in zip(row, mu, coef, strict=True))
        return min(1.0, max(0.0, value))
    return predict, coef[-1]


def training(tag, tags=DEV):
    out = next((pair for pair in SAME if tag in pair), (tag,))
    return tuple(t for t in tags if t not in out)


def fit(cases, calls, tags, outcome):
    encode = cues(calls, tags)
    rows = [c for c in cases if c.tag in tags]
    x = [c.base() for c in rows]
    extra = [encode(c) for c in rows]
    y = [outcome(c) for c in rows]
    models = (ridge(x, y), ridge([b + (e[0],) for b, e in zip(x, extra)], y),
              ridge([b + (e[1],) for b, e in zip(x, extra)], y))
    return encode, mean(y), models


def score(cases, calls, outcome=lambda c: c.y, dev=DEV):
    """One row per case: forecasts from fits that never saw its date or wearer."""
    out = []
    for tag in sorted({c.tag for c in cases}, key=(DEV + LATER).index):
        tags = training(tag, dev)
        encode, freq, (base, between, inside) = fit(cases, calls, tags, outcome)
        test = [c for c in cases if c.tag == tag]
        for block in group(test, lambda c: c.block).values():
            coded = [encode(c) for c in block]
            movable = len({e[0] for e in coded}) > 1
            for i, (c, (bits, dip)) in enumerate(zip(block, coded)):
                y, x = outcome(c), c.base()
                shift = None
                if movable:
                    shift = mean((between[0](x + (e[0],)) - y) ** 2
                                 for j, e in enumerate(coded) if j != i)
                out.append(dict(tag=tag, rec=c.a.rec, role=c.a.role, a=c.a.row, p=c.p.row,
                                b_last=c.last.row, target=c.target.row, lead=c.lead, y=y,
                                bits=bits, flag=int(bits >= FLAG_BITS), dip=dip,
                                freq=(freq - y) ** 2, base=(base[0](x) - y) ** 2,
                                between=(between[0](x + (bits,)) - y) ** 2,
                                inside=(inside[0](x + (dip,)) - y) ** 2, shift=shift))
    return out


def equal(rows, key):
    return mean(mean(r[key] for r in block) for block in group(rows, lambda r: r["tag"]).values())


def gain(rows, key="between"):
    base = equal(rows, "base")
    return 100 * (1 - equal(rows, key) / base) if base else 0.0


def supported(rows):
    return (len(rows) >= 30 and len({r["tag"] for r in rows}) >= 3
            and min(sum(r["y"] == v for r in rows) for v in (0, 1)) >= 5
            and sum(r["flag"] for r in rows) >= 5)


def slope(cases, calls, outcome=lambda c: c.y):
    return fit(cases, calls, DEV, outcome)[2][1][1]


def report(title, rows):
    if not rows:
        print(title, "no cases")
        return {}
    by = group(rows, lambda r: r["tag"])
    print(f"\n{title}: cases {len(rows)}, dates {len(by)}, recordings "
          f"{len({r['rec'] for r in rows})}, B next {sum(r['y'] for r in rows)}, "
          f"flagged {sum(r['flag'] for r in rows)}, supported {supported(rows)}")
    print("date  n  B_next  flagged  flagged&B  base  between  inside")
    per = []
    for tag, block in by.items():
        per.append(mean(r["base"] - r["between"] for r in block))
        print(tag, len(block), sum(r["y"] for r in block), sum(r["flag"] for r in block),
              sum(r["flag"] and r["y"] for r in block),
              *(f"{mean(r[k] for r in block):.5f}" for k in ("base", "between", "inside")))
    brier = {k: equal(rows, k) for k in ("freq", "base", "between", "inside")}
    print("equal-date Brier", " ".join(f"{k} {v:.6f}" for k, v in brier.items()))
    print(f"gain between {gain(rows):+.3f}%  inside {gain(rows, 'inside'):+.3f}%  "
          f"dates with positive gain {sum(v > 0 for v in per)}/{len(per)}")
    if len(per) > 1:
        drops = [(sum(per) - v) / (len(per) - 1) for v in per]
        print(f"mean date gain {mean(per):+.6f}, delete-one range "
              f"[{min(drops):+.6f}, {max(drops):+.6f}]")
    moved = [r for r in rows if r["shift"] is not None]
    if moved:
        print(f"shift control on {len(moved)} movable cases, "
              f"{len({r['tag'] for r in moved})} dates: actual "
              f"{equal(moved, 'between'):.6f} shifted {equal(moved, 'shift'):.6f}")
    late = [r for r in rows if r["lead"] > 0.6]
    if late:
        print(f"lead > 0.6 s: {len(late)} cases, gain between {gain(late):+.3f}%")
    table = Counter((r["flag"], r["y"]) for r in rows)
    print("flag x B next:", {f"flag{f} y{y}": table[f, y] for f in (0, 1) for y in (0, 1)})
    worst = max(rows, key=lambda r: r["between"] - r["base"])
    print("worst miss: source lines a/target", worst["a"], worst["target"],
          f"bits {worst['bits']:.2f} y {worst['y']}")
    return dict(gain=gain(rows), inside=gain(rows, "inside"), supported=supported(rows),
                positive=sum(v > 0 for v in per), dates=len(per),
                beats_shift=bool(moved) and equal(moved, "between") < equal(moved, "shift"))


def gather(calls):
    disputed = disputes(calls)
    cases = []
    for title, tags in PANELS:
        counts = Counter()
        part = [c for c in calls if c.tag in tags]
        for seq in group(part, lambda c: c.rec).values():
            cases.extend(select(seq, disputed, counts))
        assert sum(counts.values()) == sum(c.role > 1 for c in part)
        print(title, "non-wearer calls", sum(counts.values()), dict(sorted(counts.items())))
    assert len({c.target.row for c in cases}) <= len(cases)
    return cases


def power(cases, calls, tries=200, seed=20261223):
    """Planted effect on invented outcomes. Reads no real outcome."""
    rng = random.Random(seed)
    encode = cues(calls, DEV)
    flagged = {c.a.row: encode(c)[0] >= FLAG_BITS for c in cases}
    dev = [c for c in cases if c.tag in DEV]
    print("flagged on development with the all-development table:",
          sum(flagged[c.a.row] for c in dev), "of", len(dev))
    for lift in (0.0, 0.2, 0.4):
        hits = 0
        for _ in range(tries):
            fake = {c.a.row: int(rng.random() < 0.35 + lift * flagged[c.a.row]) for c in dev}
            rows = score(dev, calls, outcome=lambda c: fake[c.a.row])
            hits += gain(rows) >= 2 and slope(dev, calls, lambda c: fake[c.a.row]) > 0
        print(f"planted lift {lift:.1f}: reached 2% gain with positive slope in "
              f"{hits}/{tries} tries")


def verdict(dev, later, dev_slope, refit):
    if (dev["supported"] and (dev["gain"] <= 0 or dev_slope <= 0)) or (
            later.get("supported") and later["gain"] <= 0):
        return "FAIL"
    ok = all(p.get("supported") and p["gain"] >= 2 and 2 * p["positive"] > p["dates"]
             and p["beats_shift"] and p["gain"] > p["inside"] for p in (dev, later))
    return "PASS" if ok and dev_slope > 0 and refit > 0 else "INCONCLUSIVE"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--power", action="store_true")
    parser.add_argument("--rows", type=Path, help="private per-case output")
    args = parser.parse_args()
    calls = read(args.table)
    cases = gather(calls)
    if args.power:
        return power(cases, calls)
    rows = score(cases, calls)
    dev = report("development", [r for r in rows if r["tag"] in DEV])
    later = report("later", [r for r in rows if r["tag"] in LATER])
    dev_slope = slope(cases, calls)
    largest = Counter(c.tag for c in cases if c.tag in DEV).most_common(1)[0][0]
    reduced = tuple(t for t in DEV if t != largest)
    again = score([c for c in cases if c.tag != largest], calls, dev=reduced)
    refit = gain([r for r in again if r["tag"] in DEV])
    refit_later = [r for r in again if r["tag"] in LATER]
    print(f"\nslope of the between-call cue on all development rows {dev_slope:+.6f} per bit")
    print(f"refit without {largest}: development gain {refit:+.3f}%, later gain "
          f"{gain(refit_later):+.3f}%")
    print("VERDICT", verdict(dev, later, dev_slope, refit))
    if args.rows:
        with args.rows.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
