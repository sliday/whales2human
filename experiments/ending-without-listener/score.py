"""Does the W01 ending rule need a listener? See plan.md.

Every call of the launch comparison lends a template: its number of clicks n and its limit in units of its own pace, r = 100 ms / pace.
Each template is laid over the last n clicks of each buzz.

Usage: python3 -I experiments/ending-without-listener/score.py INPUTS calls | planted | dominica | norway | azores     (needs NumPy)
"""
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buzzes  # noqa: E402
import rule  # noqa: E402

D = Path(sys.argv[1])
CALLS = [(g, rule.pace(g)) for c in rule.dominica(D / "S01.csv").values() for g in c if rule.pace(g)]
TEMPLATES = [(len(g) + 1, .1 / p) for g, p in CALLS]
LENGTHS = [n for n, _ in TEMPLATES]
LONGEST = max(LENGTHS)
# Counting alone: the chance to end within two clicks when k clicks have been made, from the lengths of the calls.
COUNT = {k: sum(k <= n <= k + 2 for n in LENGTHS) / sum(n >= k for n in LENGTHS) for k in range(9, LONGEST + 1)}


def fire(g, r):
    """Clicks made when the rule fires in a piece with gaps g, or 0. The pace is the piece's own."""
    k = 1 if g[1] > g[0] else 0
    m = median(g[k + 1:k + 7])
    p = m if g[k] >= r * m else median(g[:6])
    return next((i + 2 for i in range(7, len(g)) if g[i] >= r * p - 1e-9), 0)


def lay(t, last):
    """All templates on the clicks up to index last.

    Rows: n, fires at | own numbers: qualifies, fires at | 100 ms after any opening up to 60 ms: qualifies, fires at. 0 means never.
    """
    g = np.diff(t[last - LONGEST + 1:last + 1]).tolist()
    out = []
    for n, r in TEMPLATES:
        s = g[-(n - 1):]
        ms = rule.trigger(s) or 0
        own, fast = rule.pace(s) is not None, median(s[:6]) <= .060
        out.append((n, fire(s, r), own, own * ms, fast, fast * ms))
    return out


def ratio(g, i):
    """ln of gap i over the median of the five before it."""
    return float(np.log(g[i] / np.median(g[i - 5:i])))


def collect(buzzes, seed=1):
    rng = np.random.default_rng(seed)
    end, mid, late = defaultdict(list), defaultdict(list), defaultdict(list)
    for whale, t in buzzes:
        end[whale].append(lay(t, len(t) - 1))
        lo, hi = max(LONGEST, len(t) // 3), 2 * len(t) // 3
        mid[whale].append(lay(t, int(rng.integers(min(lo, hi - 1), hi))))
        g = np.diff(t)
        late[whale].append((ratio(g, len(g) - 1), ratio(g, len(g) - 12)))
    return end, mid, late


def table(d, fires, base):
    """Per whale: share of pieces where the rule fires, share right among them, share expected from counting alone."""
    out = {}
    for w, buzz in d.items():
        a = np.array([row for b in buzz for row in b], float)
        a = a[base(a)]
        f = a[a[:, fires] > 0]
        if len(f) < 20:
            continue
        k, n = f[:, fires], f[:, 0]
        out[w] = len(f) / len(a), float(np.mean(n - k <= 2)), float(np.mean([COUNT[int(x)] for x in k]))
    return out


def skill(v):
    m = np.mean(v, 0)
    return m[0], m[1], m[2], (m[1] - m[2]) / (1 - m[2])


def show(name, tab, draws=4000, seed=2):
    v = np.array(list(tab.values()))
    if len(v) < 3:
        print(f"{name}: only {len(v)} whales with 20 forecasts")
        return None
    rng = np.random.default_rng(seed)
    b = np.array([skill(v[rng.integers(len(v), size=len(v))]) for _ in range(draws)])
    lo, hi = np.quantile(b, [.025, .975], axis=0)
    f, right, count, s = skill(v)
    print(f"{name}: {len(v)} whales | fires in {f:.1%} ({lo[0]:.1%} to {hi[0]:.1%}) | right {right:.1%} ({lo[1]:.1%} to {hi[1]:.1%}), "
          f"counting alone {count:.1%} | skill {s:.3f} ({lo[3]:.3f} to {hi[3]:.3f})")
    return f, s, lo, hi


def verdict(end, mid, ms, f_calls=.643, s_calls=.892):
    """Fixed before any buzz was scored. Limits are half and a quarter of what the rule reaches on the calls themselves."""
    if end is None or end[3][0] <= f_calls / 4:
        return "the rule belongs to calls: at the end of a buzz it hardly fires"
    f, s, lo, hi = end
    if mid and mid[0] > f / 2:
        return "no verdict: the rule fires too often in the middle of a buzz"
    if lo[3] >= s_calls / 2 and f >= f_calls / 2:
        return "the rule works without a listener"
    if ms and ms[2][3] >= s_calls / 2 and ms[0] >= f_calls / 2:
        return "in between: it works without a listener in milliseconds, not in clicks"
    if hi[3] <= s_calls / 4:
        return "the rule belongs to calls"
    return "in between"


def run(name, buzzes):
    buzzes = list(buzzes)
    print(f"== {name}: {len(buzzes)} buzzes of {len({w for w, _ in buzzes})} whales")
    end, mid, late = collect(buzzes)
    everything = lambda a: a[:, 0] > 0
    e = show("end of the buzz", table(end, 1, everything))
    m = show("middle of the buzz", table(mid, 1, everything))
    ms = show("end, 100 ms after any fast opening", table(end, 5, lambda a: a[:, 4] > 0))
    print("VERDICT:", verdict(e, m, ms))
    show("end, rule with its own numbers, 30 to 60 ms and 100 ms", table(end, 3, lambda a: a[:, 2] > 0))
    left = np.array([row[0] - row[1] for w in end.values() for b in w for row in b if row[1]])
    print("clicks left when it fires 0/1/2/3 to 5/6+:", [round(float(x), 3) for x in (np.mean(left == 0), np.mean(left == 1), np.mean(left == 2), np.mean((left > 2) & (left < 6)), np.mean(left > 5))])
    w = np.array([[np.median([x[j] for x in v]) for j in (0, 1)] for v in late.values() if len(v) >= 5])
    rng = np.random.default_rng(3)
    for label, x in (("last gap over the five before it", w[:, 0]), ("the same in the buzz, 12th from the end", w[:, 1]), ("difference", w[:, 0] - w[:, 1])):
        b = np.quantile([x[rng.integers(len(x), size=len(x))].mean() for _ in range(4000)], [.025, .975])
        print(f"{label}: {np.expm1(x.mean()):+.1%} ({np.expm1(b[0]):+.1%} to {np.expm1(b[1]):+.1%}), {len(x)} whales")
    return end


def planted():
    """What the test says about made-up buzzes with a known ending. No real buzz is read."""
    rng = np.random.default_rng(7)
    shapes = [np.array(g[-8:]) / p for g, p in CALLS if len(g) >= 16]

    def world(kind, whales=20, per=60):
        for w in range(whales):
            base = rng.uniform(.016, .026)
            for _ in range(per):
                g = base * np.exp(np.cumsum(rng.normal(0, .02, 150)) * .5 + rng.normal(0, .08, 150))
                if kind == "like calls":
                    g = np.r_[g, g[-6:].mean() * shapes[rng.integers(len(shapes))]]
                elif kind.startswith("spread"):
                    m = int(kind.split()[1])
                    g = np.r_[g, g[-6:].mean() * np.geomspace(1, 8, m) * np.exp(rng.normal(0, .08, m))]
                lost = rng.random(len(g)) < .02  # a lost click joins two gaps
                out, add = [], 0.
                for x, l in zip(g, lost):
                    add += x
                    if not l:
                        out.append(add)
                        add = 0.
                yield w, np.r_[0, np.cumsum(out)]
    for kind in ("abrupt", "like calls", "spread 10", "spread 20", "spread 40"):
        run("made up, " + kind, world(kind))


if __name__ == "__main__":
    what = sys.argv[2]
    if what == "calls":
        rule.published("Dominica", rule.dominica(D / "S01.csv"))
        rule.published("Pacific", rule.pacific(D / "S02.csv"))
        f = [(fire(g, .1 / p), len(g) + 1) for g, p in CALLS]  # in units of the pace the rule must repeat its forecasts
        f = [(k, n) for k, n in f if k]
        right, count = np.mean([n - k <= 2 for k, n in f]), np.mean([COUNT[k] for k, _ in f])
        print(f"in units of the pace: fires {len(f)}/{len(CALLS)}, right {right:.1%}, counting alone {count:.1%}, skill {(right - count) / (1 - count):.3f}")
        print("clicks left 0/1/2/3+:", [sum(n - k == i for k, n in f) for i in range(3)] + [sum(n - k > 2 for k, n in f)])
        x = np.array([ratio(g, len(g) - 1) for g, _ in CALLS])
        print(f"last gap over the five before it, median call: {np.expm1(np.median(x)):+.1%}")
    elif what == "planted":
        planted()
    elif what == "dominica":
        run("Dominica", buzzes.dominica(D))
    elif what == "norway":
        run("Norway", buzzes.norway(D / "ds1.zip", [D / "ds2.zip", D / "ds3.zip"]))
    elif what == "azores":
        run("Azores", buzzes.azores(D / "sw17_196a_data.mat"))
