"""Second count for the review of T-2637, written from plan.md only, before score.py, check.py or posthoc.py was opened.

python3 -I review_check.py TABLE [draws]     (NumPy; about a minute)
"""
import csv
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict

import numpy as np

MONTH = {"מרץ": "03", "מאי": "05"}
BIG = ("1+1+3", "10i", "4R2", "5R1", "5R2", "5R3", "6i", "8R")


def load(path):
    tags = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        d, m, y = r["Date"].split("-")
        n = int(float(r["nClicks"]))
        ici = [float(r["ICI%d" % i] or 0) for i in range(1, 41)]
        t = float(r["TsTo"])
        tags[r["Tag"]].append(dict(
            tag=r["Tag"], date="-".join((y, MONTH.get(m, m), d)), t=t,
            e=t + max(float(r["Duration"] or 0), sum(ici)), n=n, ici=ici[: max(n - 1, 0)],
            f=r["Focal"], typ=r["guy_coda_type"].strip()))
    return {k: sorted(v, key=lambda c: c["t"]) for k, v in tags.items()
            if any(c["f"] == "1.0" for c in v)}


def mark_two_wearers(tags):
    mine = defaultdict(list)
    for v in tags.values():
        for c in v:
            if c["f"] == "1.0":
                mine[c["date"]].append(c)
    for v in mine.values():
        for i, a in enumerate(v):
            for b in v[i + 1:]:
                if a["tag"] != b["tag"] and a["n"] == b["n"] and all(
                        abs(x - y) <= .002 for x, y in zip(a["ici"], b["ici"])):
                    a["two"] = b["two"] = True


def sessions(tags):
    out = []
    for v in tags.values():
        cur, end = [], None
        for c in v:
            if cur and c["t"] - end >= 60:
                out.append(cur)
                cur, end = [], None
            cur.append(c)
            end = c["e"] if end is None else max(end, c["e"])
        out.append(cur)
    return out


def count_between(starts, a, b):
    """Others' starts later than .15 s after a's start and earlier than .15 s before b's start."""
    return bisect_left(starts, b["t"] - .15) - bisect_right(starts, a["t"] + .15)


class Study:
    def __init__(self, sess, outcome="type"):
        self.s, self.pairs, self.drop = [], [], Counter()
        for g in sess:
            w = [c for c in g if c["f"] == "1.0"]
            o = [c for c in g if c["f"] == "0.0"]
            blank = [c["t"] for c in g if c["f"] not in ("1.0", "0.0")]
            if len(w) < 2:
                continue
            k = len(self.s)
            begin, stop = min(c["t"] for c in g), max(c["e"] for c in g)
            self.s.append((w, np.array([c["t"] for c in o]), np.array([c["e"] - c["t"] for c in o]), begin, stop))
            for i in range(len(w) - 1):
                a, b = w[i], w[i + 1]
                if a.get("two") or b.get("two"):
                    self.drop["two wearers"] += 1
                elif b["t"] - a["e"] > 30:
                    self.drop["more than 30 s"] += 1
                elif b["t"] - a["e"] < 0:
                    self.drop["overlap herself"] += 1
                elif not a["typ"] or not b["typ"]:
                    self.drop["no type"] += 1
                elif any(a["t"] < x < b["t"] for x in blank):
                    self.drop["row without flag between"] += 1
                else:
                    self.pairs.append((k, i))
        self.y = np.array([float(self.key(outcome, k, i) == self.key(outcome, k, i + 1)) for k, i in self.pairs])
        self.date = np.array([self.s[k][0][0]["date"] for k, _ in self.pairs])
        self.tag = np.array([self.s[k][0][0]["tag"] for k, _ in self.pairs])
        self.typ = np.array([self.s[k][0][i]["typ"] for k, i in self.pairs])
        self.fixed = self.static()

    def key(self, outcome, k, i):
        return self.s[k][0][i]["typ" if outcome == "type" else "n"]

    def static(self):
        rows = []
        for k, i in self.pairs:
            w, _, _, begin, _ = self.s[k]
            a, b = w[i], w[i + 1]
            gap = math.log(max(b["t"] - a["e"], .01))
            own = sum(a["t"] - 60 <= c["t"] < a["t"] for c in w[:i])
            before = i > 0 and a["t"] - w[i - 1]["e"] <= 30
            after = i + 2 < len(w) and w[i + 2]["t"] - b["e"] <= 30
            rows.append([gap, gap * gap, math.log1p(own), math.log1p(a["t"] - begin), float(not before),
                         float(not after), float(before and w[i - 1]["typ"] == a["typ"])]
                        + [float(a["typ"] == x) for x in BIG])
        dates = sorted(set(self.date))
        return np.hstack([np.array(rows), np.array([[float(d == x) for x in dates] for d in self.date])])

    def moving(self, rng=None):
        placed = []
        for w, t, dur, begin, stop in self.s:
            if rng is not None and len(t):
                L = stop - begin
                t = begin + (t - begin + rng.uniform(.05, .95) * L) % L
            q = np.argsort(t)
            placed.append((list(t[q]), t[q], t[q] + dur[q]))
        rows = []
        for k, i in self.pairs:
            w = self.s[k][0]
            st, t, e = placed[k]
            a, b = w[i], w[i + 1]
            pre = i > 0 and a["t"] - w[i - 1]["e"] <= 30
            post = i + 2 < len(w) and w[i + 2]["t"] - b["e"] <= 30
            rows.append([
                float(count_between(st, a, b) <= 0),
                float(pre and count_between(st, w[i - 1], a) <= 0),
                float(post and count_between(st, b, w[i + 2]) <= 0),
                float(np.any((t < a["e"]) & (e > a["t"]))), float(np.any((t < b["e"]) & (e > b["t"]))),
                math.log1p(bisect_left(st, a["t"]) - bisect_left(st, a["t"] - 60))])
        return np.array(rows)

    def fit(self, X, keep=None):
        keep = np.ones(len(self.y), bool) if keep is None else keep
        beta = np.linalg.lstsq(np.hstack([X, self.fixed])[keep], self.y[keep], rcond=None)[0]
        return beta[0], beta[1], beta[2], beta[0] - (beta[1] + beta[2]) / 2


def jackknife(st, X, group, few=13):
    g = sorted(set(group))
    v = np.array([st.fit(X, group != x)[0] for x in g])
    return math.sqrt((len(g) - 1) / len(g) * ((v - v.mean()) ** 2).sum()), dict(zip(g, v))


def two_sided(real, null):
    m = np.median(null)
    return (1 + np.sum(np.abs(null - m) >= abs(real - m) - 1e-12)) / (len(null) + 1)


def main():
    draws = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
    tags = load(sys.argv[1])
    mark_two_wearers(tags)
    st = Study(sessions(tags))
    X = st.moving()
    un = X[:, 0] == 1
    print("pairs %d, tags %d, dates %d, sessions %d, unanswered %d, answered %d; left out %s" % (
        len(st.y), len(set(st.tag)), len(set(st.date)), len({k for k, _ in st.pairs}), un.sum(), (~un).sum(), dict(st.drop)))
    ov = X[:, 3:5].any(1)
    print("same type: unanswered %d/%d, answered %d/%d; answered with overlap %d, without %d" % (
        st.y[un].sum(), un.sum(), st.y[~un].sum(), (~un).sum(), (ov & ~un).sum(), (~ov & ~un).sum()))
    real = st.fit(X)
    rng = np.random.default_rng(2637)
    null = np.array([st.fit(st.moving(rng)) for _ in range(draws)])
    print("effect E %+.2f points, p %.3f; before %+.2f, after %+.2f; beyond neighbours Q %+.2f, p %.3f" % (
        100 * real[0], two_sided(real[0], null[:, 0]), 100 * real[1], 100 * real[2], 100 * real[3],
        two_sided(real[3], null[:, 3])))
    sd = null[:, 0].std()
    print("chance: median %+.2f, sd %.2f, 1.96 sd %.2f; rule |E| + 1.96 sd = %.2f points; %d draws" % (
        100 * np.median(null[:, 0]), 100 * sd, 196 * sd, 100 * (abs(real[0]) + 1.96 * sd), draws))
    se, left = jackknife(st, X, st.date)
    print("over dates: standard error %.2f; with 1.96: %+.1f to %+.1f; with Student t on 13 df (2.16): %+.1f to %+.1f" % (
        100 * se, 100 * (real[0] - 1.96 * se), 100 * (real[0] + 1.96 * se), 100 * (real[0] - 2.16 * se), 100 * (real[0] + 2.16 * se)))
    print("without one date: %+.2f to %+.2f; without 2015-03-02 %+.2f" % (
        100 * min(left.values()), 100 * max(left.values()), 100 * left["2015-03-02"]))
    print("over tags: standard error %.2f" % (100 * jackknife(st, X, st.tag)[0]))
    s2 = Study(sessions(tags), "clicks")
    print("same number of clicks instead of type: E %+.2f points" % (100 * s2.fit(s2.moving())[0]))


if __name__ == "__main__":
    main()
