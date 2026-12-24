"""The unchanged score of towards_buzz.py on three dates whose clocks are recovered here.

python -I other_dates.py D --plan     clocks, counts and power; true buzz times are never put beside the listener's movement
python -I other_dates.py D            the score
python -I other_dates.py D --checks   planned checks
Rules: other-dates-plan.md
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import towards_buzz as tb  # noqa: E402

DATES = {"2005-07-18 Norway": ("old", ["sw05_199a", "sw05_199b", "sw05_199c"]),
         "2019-09-12 Norway": ("new", ["sw19_255b", "sw19_255c"]),
         "2019-09-16 Norway": ("new", ["sw19_259a", "sw19_259b"])}
plain = tb.buzzes


def buzzes(t, z):
    """The rule of towards_buzz.py. A list that holds none gets one far in the future, which gives no case."""
    return plain(t, z) if (np.convolve(np.diff(t) < .1, np.ones(10), "valid") == 10).any() else np.full((1, 3), 1e12)


tb.buzzes = buzzes
KNOWN = {"sw19_241a": 1567067565.2, "sw19_241b": 1567071795.2}


def read(folder):
    """Clicks of the new tags, and for each tag its minutes: UTC second, depth at that second, baseline or not."""
    import rdata
    want = {k: "new" for k in KNOWN} | {k: kind for kind, tags in DATES.values() for k in tags}
    rows = {k: [] for k in want}
    with open(folder / "clall.txt") as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            if tag[1:-1] in want:
                rows[tag[1:-1]].append((float(t), float(z)))
    old = rdata.read_rda(folder / "Manuscript_mtab_etab.Rd")["mtab"]
    new = rdata.read_rda(folder / "Supplementary_data.Rdata")
    mask, new = np.asarray(new["fitBool_baseline"], bool), new["mtab"]
    minute = {}
    for k, kind in want.items():
        i = ((old["Tag_ID"] if kind == "old" else new["ind"]).astype(str) == k).to_numpy()
        table, when = (old, "Start_UTC") if kind == "old" else (new, "datetime")
        good = (old["Session"].astype(str) == "Baseline").to_numpy() if kind == "old" else mask
        minute[k] = table[when].to_numpy(float)[i], abs(table["depth_first"].to_numpy(float)[i]), good[i]
    return {k: np.array(sorted(v)).T for k, v in rows.items()}, minute


def origin(click, minute):
    """UTC second of 0 on the tag's clock: where the depths at clicks fit the depths of the minutes best.

    Median absolute difference over minutes with a click within 5 s; steps of 5 s within 2.5 hours of the first minute, then of 0.1 s. At least 50 such minutes."""
    (t, z), (when, depth, _) = click, minute

    def miss(o, step=1):
        w = when[::step] - o
        i = np.clip(np.searchsorted(t, w), 1, len(t) - 1)
        near = np.minimum(abs(w - t[i - 1]), abs(t[i] - w)) <= 5
        return (np.median(abs(np.interp(w[near], t, z) - depth[::step][near])), near.sum()) if near.sum() >= 50 / step else (np.inf, 0)
    best = min(np.arange(when[0] - 9000, when[0] + 9000, 5.), key=lambda o: miss(o, 3)[0])            # every third minute
    best = min(best + np.arange(-80, 81) / 10, key=lambda o: miss(o)[0])
    return best, *miss(best)


def load(folder):
    tb.read(folder)                                          # verifies the checksums
    clicks, minute = read(folder)
    found = {k: origin(clicks[k], minute[k]) for k in clicks}
    dates = {d: {k: found[k][0] for k in tags} for d, (_, tags) in DATES.items()}
    base = {k: (m[0], m[2]) for k, m in minute.items()}
    return clicks, base, dates, found


def main():
    clicks, base, dates, found = load(Path(sys.argv[1]))
    rng = np.random.default_rng(20050718)
    pairs = tb.group(clicks, base, dates)
    if "--plan" in sys.argv:
        for k, (o, miss, n) in found.items():
            print(f"   {k}: 0 s is {o:.1f}, depths differ by {miss:.2f} m at the median of {n} minutes" + (f", known {KNOWN[k]:.1f}" if k in KNOWN else ""))
        for p in pairs:
            print(f"   {p.date:20s} {p.name:34s} {len(p.g) * tb.GRID / 3600:5.1f} h both hunting deep, {len(p.at):4d} buzzes, spread of a score {p.s.std():.1f} m")
        print(f"   {sum(len(p.at) for p in pairs)} buzzes")
        null = np.array([tb.mean(pairs, tb.deal(pairs, rng)) for _ in range(4999)])
        print(f"   spread of the mean score over random steps {null.std():.2f} m: a pull of {1.645 * null.std():.1f} m is found in half, {2.49 * null.std():.1f} m in 80% of worlds")
        return
    if "--checks" in sys.argv:
        for d in dates:
            tb.say("only " + d, [p for p in pairs if p.date == d], rng, 1999)
        for d in dates:
            tb.say("without " + d, [p for p in pairs if p.date != d], rng, 1999)
        for name, k in (("next 30 s", dict(ahead=30)), ("next 120 s", dict(ahead=120)), ("starting 15 s after the buzz", dict(travel=15)),
                        ("30 to 150 m apart in depth", dict(near=(30, 150))), ("150 m or more apart", dict(near=(150, np.inf))),
                        ("listener not buzzing itself", dict(idle=True))):
            tb.say(name, tb.group(clicks, base, dates, **k), rng, 1999)
        known, minutes = tb.read(Path(sys.argv[1]))
        tb.say("all seven dates together", tb.group(known, minutes, tb.NEAR) + pairs, rng)
        for p in pairs:
            tb.say(p.date[:10] + " " + p.name, [p], rng, 999)
        return
    tb.say("three other dates, the score", pairs, rng)


if __name__ == "__main__":
    main()
