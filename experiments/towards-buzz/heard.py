"""The score of towards_buzz.py in minutes when sound is known to have passed between the two whales.

python -I heard.py D --plan   counts and power; true buzz times are never put beside the listener's movement
python -I heard.py D          the score and the planned checks
Rules: heard-plan.md
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "companion-stop")]
import companion_stop as cs  # noqa: E402
import other_dates as od  # noqa: E402

tb = od.tb
WRONG, NEAR = (61, -61, 307, -307, 911, -911), 300


def sound(clicks, group, a, b, wrong=0):
    """Usual clicks that both lists hold, on the common clock."""
    x, y = (cs.Whale(*clicks[k]).t + group[k] for k in (a, b))
    return np.sort(np.r_[cs.shared(x, y + wrong), cs.shared(y + wrong, x)])


def within(t, s, reach):
    e = np.r_[-np.inf, s, np.inf]
    k = np.searchsorted(s, t)
    return np.minimum(t - e[k], e[k + 1] - t) <= reach


class Part:
    """Some moments of a pair, joined end to end, with the buzzes that fall on them."""

    def __init__(self, pair, keep):
        self.date, self.name, self.s, self.early = pair.date, pair.name, pair.s[keep], pair.early[keep]
        self.g = pair.g[keep]
        self.at = (np.cumsum(keep) - 1)[pair.at[keep[pair.at]]]

    turned = tb.Pair.turned


def load(folder):
    clicks, base = tb.read(folder)
    more, minutes, dates, _ = od.load(folder)
    return [(clicks, base, {d: g}) for d, g in tb.NEAR.items()] + [(more, minutes, {d: g}) for d, g in dates.items()]


KEPT = {}


def links(clicks, group, a, b):
    """Shared clicks at the true clock and the most at a wrong one, worked out once per pair."""
    if (a, b) not in KEPT:
        KEPT[a, b] = sound(clicks, group, a, b), max(len(sound(clicks, group, a, b, w)) for w in WRONG)
    return KEPT[a, b]


def split(sets, reach=NEAR, show=False, **how):
    heard, rest = [], []
    for clicks, base, one in sets:
        (date, group), = one.items()
        for p in tb.group(clicks, base, one, **how):
            a, b = (next(k for k in group if k[2:] == word) for word in (p.name[:7], p.name.split(", ")[1][:7]))
            s, chance = links(clicks, group, *sorted((a, b)))
            if len(s) <= 10 * max(chance, 1):
                if show:
                    print(f"   {date:26s} {p.name:34s} {len(s):5d} clicks on both lists, {chance} at the worst wrong clock: left out")
                continue
            keep = within(p.g, s, reach)
            x, y = Part(p, keep), Part(p, ~keep)
            use = len(x.at) >= 10 and len(x.g) > 4 * tb.NEAREST
            if show:
                print(f"   {date:26s} {p.name:34s} {len(s):5d} clicks on both lists, {chance} at the worst wrong clock: {len(x.at)} buzzes within {reach // 60} min, {len(y.at)} not" + ("" if use else ", left out"))
            if use:
                heard.append(x)
                rest.append(y)
    return heard, rest


def main():
    sets, rng = load(Path(sys.argv[1])), np.random.default_rng(241140)
    heard, rest = split(sets, show=True)
    if "--plan" in sys.argv:
        null = np.array([tb.mean(heard, tb.deal(heard, rng)) for _ in range(4999)])
        gap = null - np.array([tb.mean(rest, tb.deal(rest, rng)) for _ in range(4999)])
        for name, x in (("heard", null), ("heard less the rest", gap)):
            print(f"   {name}: spread over random steps {x.std():.2f} m, a pull of {1.645 * x.std():.1f} m is found in half, {2.49 * x.std():.1f} m in 80% of worlds")
        return

    def both(name, heard, rest, turns=1999):
        r = tb.say(name, heard, rng, turns)
        q = tb.test(rest, rng, turns)
        d, luck = r["seen"] - q["seen"], r["luck_all"] - q["luck_all"]
        print(f"      the rest {q['seen'] - q['luck']:+.2f} m, p {q['p']:.3f}. Heard less the rest {d - luck.mean():+.2f} m (95% {d - np.quantile(luck, .975):+.2f} to {d - np.quantile(luck, .025):+.2f}), p {(1 + (luck >= d).sum()) / (1 + turns):.4f}", flush=True)

    plain = tb.test

    def test(pairs, rng, turns=tb.TURNS):                    # the same test, keeping the shuffled means
        state = rng.bit_generator.state
        r = plain(pairs, rng, turns)
        again = np.random.default_rng()
        again.bit_generator.state = state
        r["luck_all"] = np.array([tb.mean(pairs, d) for d in [tb.deal(pairs, again) for _ in range(turns)]])
        return r
    tb.test = test
    both("heard, the score", heard, rest, 4999)
    for d in sorted({p.date for p in heard}):
        both("only " + d, *([p for p in x if p.date == d] for x in (heard, rest)))
    for reach in (120, 600):
        both(f"within {reach // 60} min of such a click", *split(sets, reach))
    both("next 30 s", *split(sets, ahead=30))
    both("next 120 s", *split(sets, ahead=120))
    for p, q in zip(heard, rest):
        both(p.name, [p], [q])


if __name__ == "__main__":
    main()
