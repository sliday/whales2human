"""Everything here was looked at after the score and has no vote. after.py GULF.zip

1. Labels change at midnight UTC.  2. The hours next to the episode.  3. What leaving out episodes with an edge at midnight does, and why it is no remedy.
4. One deployment, Green Canyon from 20 July 2016 to 17 May 2017, found by the recount.
"""
import importlib.util, sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("score", Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
sys.modules["score"] = s
spec.loader.exec_module(s)
DAY = 24 * s.HOUR


def near(sites, hours, bit=s.LARGE, margin=1, keep=lambda first, last: np.ones(len(first), bool)):
    """As score.cases, with windows of a few hours. The same episodes as in the vote, with a full day recorded on both sides."""
    out = []
    for k, q in enumerate(sites):
        e = q.episodes(bit)
        e = e[q.windows(e[:, 0], e[:, 1], s.SPAN)[0]]
        e = e[keep(e[:, 0], e[:, 1])]
        a, b, w, c = e[:, 0] - margin * s.HOUR, e[:, 1] + 1 + margin * s.HOUR, hours * s.HOUR, q.sum_heard
        out += zip(np.full(len(e), k), k * 10000 + e[:, 0] // s.WEEK, q.year[e[:, 0]], (c[a] - c[a - w]) / w, (c[b + w] - c[b]) / w)
    return np.array(out, float).reshape(-1, 5)


def inside(first, last):
    """The first flag is not in the first hour of a UTC day and the last one not in the last hour."""
    return (first % DAY >= s.HOUR) & (last % DAY < DAY - s.HOUR)


def main(path):
    sites = s.read(path)
    print("1. Labels and midnight UTC. Neighbouring slots that both have a label:")
    for bit, name in ((s.SMALL, "small"), (s.MIDDLE, "middle"), (s.LARGE, "large")):
        n = np.zeros((2, 2), int)
        for q in sites:
            both, flip = (q.code[1:] > 0) & (q.code[:-1] > 0), (q.code[1:] & bit > 0) != (q.code[:-1] & bit > 0)
            night = np.arange(1, q.n) % DAY == 0
            for i, m in enumerate((night, ~night)):
                n[i] += (flip & both & m).sum(), (both & m).sum()
        print(f"   {name:6s} flag changes across midnight in {n[0, 0]} of {n[0, 1]} ({n[0, 0] / n[0, 1]:.1%}), elsewhere in {n[1, 0]} of {n[1, 1]} ({n[1, 0] / n[1, 1]:.2%})")
    e = np.concatenate([q.episodes() for q in sites])
    print(f"   of {len(e)} large episodes {np.sum(e[:, 0] % DAY < s.HOUR)} begin in the first hour of a UTC day and {np.sum(e[:, 1] % DAY >= DAY - s.HOUR)} end in the last one, an even spread gives {len(e) / 24:.0f}")

    print("2. The hours next to the episode, 24 h is the vote")
    for margin in (1, 0):
        for hours in (3, 6, 12, 24):
            s.say(f"   {hours:2d} h, {margin} h left out", near(sites, hours, margin=margin))
    T = near(sites, 3)
    for k, name in enumerate(s.SITES):
        s.say(f"    3 h, {name}", T[T[:, 0] == k])
    s.say("    3 h, without GC in 2016 and MC in 2012", T[((T[:, 0] != 1) | (T[:, 2] != 2016)) & ((T[:, 0] != 2) | (T[:, 2] != 2012))])
    s.say("    3 h, the middle class in place of the large one", near(sites, 3, s.MIDDLE))

    print("3. Episodes by their edges. If a label is held to the end of the day, a large whale that follows a group begins at midnight, so the first line loses such cases")
    for text, keep in (("no edge at midnight", inside), ("an edge at midnight", lambda a, b: ~inside(a, b))):
        s.say(f"   24 h, {text}", near(sites, 24, keep=keep))
        s.say(f"    3 h, {text}", near(sites, 3, keep=keep))
    s.say("    3 h, no edge at midnight, middle class", near(sites, 3, s.MIDDLE, keep=inside))
    T = near(sites, 3, keep=inside)
    b, a = T[:, 3] > 0, T[:, 4] > 0
    print(f"    3 h, no edge at midnight: groups only after in {np.sum(a & ~b)} episodes, only before in {np.sum(b & ~a)}, both {np.sum(a & b)}, neither {np.sum(~a & ~b)}")

    print("4. The last deployment at GC, from 20 July 2016")
    start = (np.datetime64("2016-07-20") - np.datetime64("2010-01-01")).astype(int) * DAY
    for q, name in zip(sites, s.SITES):
        e = q.episodes()[:, 0]
        print(f"   {name}: {np.sum(e >= start)} of {len(e)} large episodes since then" + (f", {np.sum(e >= start) / (q.on[start:].sum() / DAY) * 100:.1f} in 100 recorded days, before {np.sum(e < start) / (q.on[:start].sum() / DAY) * 100:.1f}" if name == "GC" else ""))
    gc = sites[1]
    for text, want in (("only it", True), ("everything without it", False)):
        keep = lambda q, e, want=want: ((q is gc) & (e[:, 0] >= start)) == want
        s.say(f"   24 h, {text}", s.cases(sites, keep=keep))
        parts = []
        for k, q in enumerate(sites):                                          # near() knows no site inside its filter
            T = near([q], 3, keep=(lambda a, b: a >= start) if q is gc and want else (lambda a, b: a < start) if q is gc else (lambda a, b, want=want: np.full(len(a), not want)))
            T[:, 0], T[:, 1] = k, T[:, 1] + k * 10000
            parts.append(T)
        s.say(f"    3 h, {text}", np.vstack(parts))


if __name__ == "__main__":
    main(sys.argv[1])
