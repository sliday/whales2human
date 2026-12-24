"""The W01 rule, written from the text of discoveries/closing.md, and the calls it was launched with. Seconds. Standard library."""
import csv
from collections import defaultdict
from statistics import mean, median

EPS = 1e-9
DATES = {"sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
         "sw119b": "2014-04-29", "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
         "sw085a": "2015-03-26", "sw090a": "2015-03-31", "sw090b": "2015-03-31"}


def pace(g):
    """Pace of the opening from the first eight gaps, or None if the call does not qualify."""
    q = g[:8]
    if len(q) < 8 or min(q) < .015 - EPS or max(q[:2]) > .23 + EPS:
        return None
    k = 1 if q[1] > q[0] else 0  # the larger of the first two, a tie goes to the first
    p = median(q[k + 1:k + 7] if q[k] >= .1 - EPS else q[:6])
    return p if .030 - EPS <= p <= .060 + EPS else None


def trigger(g):
    """Clicks made when the first gap of 100 ms from click nine on has ended, or None."""
    return next((i + 2 for i in range(7, len(g)) if g[i] >= .1 - EPS), None)


def dominica(path):
    """S01 on the launch dates. A call heard on two tags of one date counts once."""
    out, seen = defaultdict(list), defaultdict(list)
    for r in csv.DictReader(open(path)):
        tag, n = r["REC"][:6], int(r["nClicks"])
        if tag not in DATES or n < 9:
            continue
        g, day = [float(r[f"ICI{i}"]) for i in range(1, n)], DATES[tag]
        if any(t != tag and len(h) == len(g) and max(abs(a - b) for a, b in zip(g, h)) < .002 for t, h in seen[day]):
            continue
        seen[day].append((tag, g))
        out[day].append(g)
    return out


def pacific(path):
    out = defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        g = [float(v or 0) for k, v in r.items() if k.startswith("ICI")]
        while g and g[-1] == 0:
            g.pop()
        if len(g) >= 8:
            out[r["date"]].append(g)
    return out


def published(name, groups):
    """The counts on the W01 page, with its same-day peers."""
    eligible = fired = right = 0
    seen, hope = [], []
    for calls in groups.values():
        ok = [(g, pace(g)) for g in calls if pace(g)]
        eligible += len(ok)
        for g, p in ok:
            k = trigger(g)
            if k is None:
                continue
            fired, hit = fired + 1, len(g) + 1 - k <= 2
            right += hit
            near = []
            for h, r in ok:
                if len(h) >= k - 1 and max(h[7:k - 1]) < .1 - EPS:
                    dt, dp = abs(sum(h[:k - 1]) - sum(g[:k - 1])), abs(r - p)
                    if dt <= .1 and dp <= .010:
                        near.append((dt + 4 * dp, len(h) + 1 - k))
            if near:
                seen.append(hit)
                hope.append(mean(x[1] <= 2 for x in sorted(near, key=lambda x: x[0])[:3]))
    print(f"{name}: eligible {eligible}, forecasts {fired}, right {right}, matched {sum(seen)}/{len(seen)} against {sum(hope):.2f}")
