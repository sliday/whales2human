"""Reviewer's own recount and attack on called-over, written from plan.md as frozen in 3d862cb97.
Shares no code with score.py, posthoc.py or recount.py. Everything after part 1 was chosen after the score was known.
python -I experiments/called-over/check.py DIR          needs xlrd==2.0.2"""
import csv, math, os, random, re, statistics, sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
import xlrd

ROOT = sys.argv[1]
LONG = 15.0                                    # s, longer than any coda here; only limits searches


# ----- plan rule 1: click times. Each coda is (clicks, end known, label of the caller or None)
def build(start, gaps):
    out = [float(start)]
    for g in gaps:
        try:
            v = float(g)
        except ValueError:
            break
        if not (v > 0 and math.isfinite(v)):
            break
        out.append(out[-1] + v)
    return out


def sheet_rows(path, header, first_col):
    s = xlrd.open_workbook(path).sheet_by_index(0)
    for i in range(header, s.nrows):
        v = sorted(float(x) for x in s.row_values(i)[first_col:] if x not in ("", None))
        if v:
            yield v


def read():
    data = {c: {} for c in ("tags 2014-16", "tags May 2018", "remote 2022-23", "birth 2023")}
    tags = defaultdict(list)
    with open(ROOT + "/S19A/dswp-2014-2016-retagged-maor-2025.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            t = build(r["TsTo"], (r["ICI%d" % i] for i in range(1, 41)))
            tags[r["Tag"]].append((t, int(float(r["nClicks"])) == len(t), r["Whale"] or None, r["Date"]))
    dates = defaultdict(list)
    for t, rows in tags.items():
        dates[t[2:5]].append(t)
    for d, ts in dates.items():
        best = max(ts, key=lambda t: len(tags[t]))
        data["tags 2014-16"][best] = [[x[:3] for x in tags[best]]]
    for f in sorted(os.listdir(ROOT + "/S04")):
        if f.endswith(".xls") and f not in ("sw140b_Coda_19.xls", "sw140b_Coda_21.xls", "sw140b_Coda_26.xls"):
            data["tags May 2018"].setdefault(f[:5], []).append([(v, True, None) for v in sheet_rows(f"{ROOT}/S04/{f}", 1, 4)])
    nums = sorted({int(re.search(r"-(\d+)", f)[1]) for f in os.listdir(ROOT + "/Remote") if f.endswith(".xls")})
    group = {}                                 # the plan gives no list; files at most 5 numbers apart form one group
    for n in nums:
        prev = max((m for m in group if n - m <= 5), default=None)
        group[n] = group[prev] if prev is not None else n
    for f in sorted(os.listdir(ROOT + "/Remote")):
        if f.endswith(".xls"):
            n = int(re.search(r"-(\d+)", f)[1])
            data["remote 2022-23"].setdefault(str(group[n]), []).append([(v, True, None) for v in sheet_rows(f"{ROOT}/Remote/{f}", 0, 0)])
    with open(ROOT + "/S05/Haifa_annotations.csv", encoding="utf-8-sig") as f:
        for r in csv.reader(f):
            if r[0] != "Recording":
                data["birth 2023"].setdefault(r[0], [[]])[0].append((build(r[3], r[4:]), True, r[1]))
    return data


# ----- rule 2: the screen
def twin(p, q):
    for x in p:
        i = bisect_left(q, x - .001)
        if i < len(q) and q[i] <= x + .001:
            return True
    short, long_ = sorted((p, q), key=len)
    for anchor in short[:2]:                   # all but one must meet, so one of the first two does
        for y in long_:
            shift, met = y - anchor, 0
            for x in short:
                i = bisect_left(long_, x + shift - .003)
                met += i < len(long_) and long_[i] <= x + shift + .003
            if met >= 3 and met >= len(short) - 1:
                return True
    return False


class C:
    pass


def prepare(recs, tail=None):
    """rules 1 to 4 for one day. tail: optional function that changes the click list of an entered coda (planting)."""
    clear = []
    for ri, rec in enumerate(recs):
        kept = []
        for c in sorted((c for c in rec if len(c[0]) > 1), key=lambda c: c[0]):
            if not any(c[0][0] - k[0][0] <= 2 and twin(c[0], k[0]) for k in reversed(kept[-60:])):
                kept.append(c)
        starts = [c[0][0] for c in kept]
        for i, (t, whole, who) in enumerate(kept):
            near = range(bisect_left(starts, t[0] - LONG), bisect_right(starts, t[0] + LONG))
            if not whole or len(t) < 3:
                continue
            if any(j != i and kept[j][0][0] <= t[0] + .15 and kept[j][0][-1] >= t[0] - .15 for j in near):
                continue
            o = C()
            o.rec, o.at, o.who = ri, t[0], who
            later = [(kept[j][0][0] - t[0], kept[j][2]) for j in near if kept[j][0][0] > t[0]]
            rel = [x - t[0] for x in t]
            hit = min(later, default=(math.inf, None), key=lambda x: x[0])
            if tail and hit[0] <= rel[-1]:
                rel = tail(rel, hit[0])
                if len(rel) < 3:
                    continue
            o.rel, o.n, o.next = rel, len(rel), hit[0]       # next: first later start, inside the coda or after it
            o.by = hit[1]
            o.log = [math.log(b - a) for a, b in zip(rel, rel[1:])]
            clear.append(o)
    return clear


class Day:
    def __init__(self, clear):
        self.clear, self.seen = clear, {}

    def peers(self, a, k):                     # rule 6
        if (a, k) not in self.seen:
            got = [c for c in self.clear if c is not a and c.n >= k and c.next > c.rel[k - 1]
                   and all(abs(c.log[i] - a.log[i]) <= .15 for i in range(k - 1))]
            got.sort(key=lambda c: (c.rec != a.rec, abs(c.at - a.at)))
            self.seen[a, k] = got[:5]
        return self.seen[a, k]

    def outcome(self, a, k):                   # rule 7
        judged = False
        for j in range(k, a.n + 1):
            p = self.peers(a, j)
            if len(p) < 3:
                continue
            ends = sum(c.n == j for c in p)
            if 5 * ends >= 4 * len(p):
                return "end as foretold" if a.n == j else "ran on"
            if 5 * ends <= len(p):
                judged = True
                if a.n == j:
                    return "broke off"
        return "no foretold end met" if judged else None

    def judge(self, a):                        # rules 5 and 8
        k = next((j for j in range(3, a.n + 1) if a.rel[j - 1] >= a.next + .15), None)
        if k is None:
            return "late"
        p = self.peers(a, k)
        own = self.outcome(a, k) if len(p) >= 3 else None
        ref = [r for r in (self.outcome(c, k) for c in p) if r] if own else []
        if not ref:
            return "rare"
        return own, sum(r == "broke off" for r in ref) / len(ref), sum(r == "ran on" for r in ref) / len(ref)


def summarise(days):
    """per day: cases, broke off, expected, ran on, expected, late, rare, end as foretold, no foretold end met"""
    rows = []
    for d in days:
        s = [0] * 9
        for a in d.clear:
            if a.next <= a.rel[-1]:
                r = d.judge(a)
                if r == "late":
                    s[5] += 1
                elif r == "rare":
                    s[6] += 1
                else:
                    s = [s[0] + 1, s[1] + (r[0] == "broke off"), s[2] + r[1], s[3] + (r[0] == "ran on"), s[4] + r[2], s[5], s[6],
                         s[7] + (r[0] == "end as foretold"), s[8] + (r[0] == "no foretold end met")]
        rows.append(s)
    return rows


def resample(rows, f, level=.975, n=4000, seed=7):
    rng, v = random.Random(seed), []
    for _ in range(n):
        d = [sum(x) for x in zip(*(rng.choice(rows) for _ in rows))]
        v.append(f(d))
    v = sorted(x for x in v if x == x)
    return v[int(len(v) * (1 - level) / 2)], v[int(len(v) * (1 + level) / 2)]


off = lambda s: 100 * (s[1] - s[2]) / s[0] if s[0] else float("nan")
on = lambda s: 100 * (s[3] - s[4]) / s[0] if s[0] else float("nan")


def show(name, rows):
    s = [sum(x) for x in zip(*rows)]
    a, b = resample(rows, off), resample(rows, on)
    print(f"{name:26s} called over {s[0] + s[5] + s[6]:4d} | no click left {s[5]:3d}, too rare {s[6]:3d}, judged {s[0]:3d} | broke off {s[1]:2d}, expected {s[2]:4.1f}:"
          f" {off(s):+.1f} ({a[0]:+.1f} to {a[1]:+.1f}) | ran on {s[3]:2d}, expected {s[4]:4.1f}: {on(s):+.1f} ({b[0]:+.1f} to {b[1]:+.1f})"
          f" | ended at the foretold click {s[7]}, no foretold end met {s[8]}")
    return a, b


data = read()
MAIN = ("tags 2014-16", "tags May 2018", "remote 2022-23")
days = {c: {g: Day(prepare(r)) for g, r in gs.items()} for c, gs in data.items()}
rows = {c: summarise(ds.values()) for c, ds in days.items()}
three = [r for c in MAIN for r in rows[c]]
print("1. THE PLANNED TEST AGAIN (ranges 97.5%, days redrawn)")
for c in rows:
    print(f"{c:26s} days or parts {len(rows[c])}, codas {sum(len(r) for g in data[c].values() for r in g)}, begun in the clear {sum(len(d.clear) for d in days[c].values())}")
for c in rows:
    show(c, rows[c])
show("three together", three)
worst = [[max(resample([r for i, r in enumerate(three) if i != j], f)[1] for j in range(len(three)) if three[j][0])] for f in (off, on)]
print("leaving out any one day, the highest upper end: broke off %+.1f, ran on %+.1f" % (worst[0][0], worst[1][0]))

print("\n2. WHO CALLS OVER WHOM, by the labels the study does not use")
for c in ("tags 2014-16", "birth 2023"):
    e = [a for d in days[c].values() for a in d.clear if a.next <= a.rel[-1] and not isinstance(d.judge(a), str)]
    print(f"{c}: judged codas {len(e)}, both codas have a label in {sum(a.who is not None and a.by is not None for a in e)}, second coda carries the same whale label {sum(a.who == a.by and a.who is not None for a in e)}")

print("\n3. A WHALE THAT STOPS AT ONCE. Planted: the coda called over loses every click after the entry")
for q in (0, .1, .3, .6):
    rng = random.Random(5)
    def cut(rel, e):
        return [x for x in rel if x <= e] if rng.random() < q else rel
    r = [s for c in MAIN for s in summarise([Day(prepare(x, cut)) for x in data[c].values()])]
    a, b = show(f"{100 * q:.0f}% stop at once", r)
    print("      planned answer:", "no" if a[1] < 5 and b[1] < 5 else "not no")

print("\n4. DOES A WHALE STOP AT ONCE? The step the plan leaves out")
print("Click k (third or later), not called over yet, going on foretold (at most 20% of matched codas end there). The next click is due after")
print("the median next gap of the matched codas that went on. Exposed: another coda starts after click k and 0.15 s or more before the due time.")


def steps(day):
    """[exposed, stopped, expected, not exposed, stopped, expected]"""
    s = [0, 0, 0.0, 0, 0, 0.0]
    for a in day.clear:
        for k in range(3, a.n + 1):
            if a.next <= a.rel[k - 1]:
                break
            p = day.peers(a, k)
            ends = sum(c.n == k for c in p)
            if len(p) < 3 or 5 * ends > len(p):
                continue
            due = statistics.median(c.rel[k] - c.rel[k - 1] for c in p if c.n > k)
            j = 0 if a.next <= a.rel[k - 1] + due - .15 else 3
            s[j] += 1
            s[j + 1] += a.n == k
            s[j + 2] += ends / len(p)
    return s


ex = lambda s: 100 * (s[1] - s[2]) / s[0] if s[0] else float("nan")
st = {c: [steps(d) for d in ds.values()] for c, ds in days.items()}
for name, r in [(c, st[c]) for c in st] + [("three together", [x for c in MAIN for x in st[c]])]:
    s = [sum(x) for x in zip(*r)]
    print(f"{name:16s} exposed clicks {s[0]:4d}, stopped {s[1]:3d}, expected {s[2]:5.1f}: {ex(s):+.1f} points"
          f" | not exposed {s[3]:5d}, stopped {s[4]:3d}, expected {s[5]:5.1f}")

two = {c: sum(len(k[0]) == 2 for r in gs.values() for x in r for k in x) for c, gs in data.items()}
print("codas of two clicks in the lists:", ", ".join(f"{c} {n}" for c, n in two.items()), "- so a stop after the second click can never be seen")

print("\n5. WHERE THE JUDGED CODAS WERE ENTERED: before the third click, or later")
for name, cs in (("three together", MAIN), ("birth 2023", ("birth 2023",))):
    e = [a for c in cs for d in days[c].values() for a in d.clear if a.next <= a.rel[-1] and not isinstance(d.judge(a), str)]
    e3 = sum(a.next < a.rel[2] for a in e)
    print(f"{name}: before {e3}, later {len(e) - e3}, of {len(e)}")

print("\n6. HOW MANY CALLERS (added on 24 December 2026, after the review)")
e = [(g, a.who) for g, d in days["tags 2014-16"].items() for a in d.clear if a.next <= a.rel[-1] and not isinstance(d.judge(a), str)]
top = sorted((e.count(x) for x in set(e)), reverse=True)
print(f"tags 2014-16: {len(e)} judged codas from {len(set(e))} labels on {len({g for g, _ in e})} tags, the two busiest labels give {sum(top[:2])}. A whale may carry another label on another tag.")
print("days or groups with judged codas:", ", ".join(f"{c} {sum(r[0] > 0 for r in rows[c])}" for c in rows))
print("Part 2 says nothing for the birth: its SegmentWhale is a running number inside each stretch of overlapping codas, not a whale.")
