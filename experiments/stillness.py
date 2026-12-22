"""Does a tag wearer rotate less 2 to 4 s after another whale's coda? Two matched contrasts.

Plan: stillness-plan.md. Same inputs as heard_call.py.
  stillness.py D --calibrate   planted stillness at moments without the cue
  stillness.py D --slide 1 24  false alarms with the call times slid against the movement
  stillness.py D               score the real calls
  stillness.py D --followup    attacks chosen after the scores, on the calls of predictions 1 and 3 together
"""
import argparse
import copy
import csv
from collections import Counter
from pathlib import Path

import numpy as np

import heard_call as h

MOST, APART, CLEAR = 8, 2, 2                      # matched moments, seconds between them, seconds free of other calls
RULES = {"fresh": (60, .3, 3), "voice": (300, .5, 1)}   # reach in s, log rotation, fewest
LEVEL = .05 / len(RULES)
RULES |= {"lead": RULES["fresh"], "own": RULES["fresh"]}   # no vote: the calls behind the lead, the wearer's own codas
RULES["rest"] = (300, .5, 2)                      # prediction 3, calls that prediction 1 left out
BINS = ("0-2 s", "2-4 s", "4-6 s", "6-8 s")
SAME, OTHER, RECENT = .05, .10, 15                # ms between pulse intervals, seconds since the previous coda


class Tag:
    """Coda times by voice and the movement needed for matching, for one tag."""
    silent = (0, 4)                               # no wearer coda may start here, in seconds from a call or moment
    burst = np.inf                                # largest difference in log rotation over the last second
    clear = CLEAR                                 # seconds free of other whales' codas after a moment
    spent = np.array([-np.inf])                   # moments that may not serve again

    def __init__(self, date, calls, x, pulse):
        self.date, self.x = date, x
        self.calls = [(s, e, v, row) for s, e, v, n, row, _ in calls if n >= 3]
        self.start = {v: np.array([c[0] for c in calls if c[2] == v]) for v in ("other", "wearer")}
        self.pulse = pulse
        self.measure()

    def measure(self):
        x = self.x
        self.two, self.one = self.rotation(2), self.rotation(1)
        self.five, speed = np.full(len(x), np.nan), np.full(len(x), np.nan)
        self.five[50:] = np.mean([self.one[50 - 10 * j:len(x) - 10 * j] for j in range(5)], 0)
        speed[50:] = (x[50:, 0] - x[:-50, 0]) / 5
        self.way = np.sign(speed) * (np.abs(speed) > .3)

    def rotation(self, seconds):
        """Log of 1° plus the rotation rate over the seconds ending at each 10 Hz sample."""
        n, out = 10 * seconds, np.full(len(self.x), np.nan)
        out[n:] = np.log(1 + h.turned(self.x[:-n], self.x[n:])[0] / seconds)
        return out

    def covered(self, t):
        k = int(10 * t)
        return 60 <= k <= len(self.x) - 81 and np.isfinite(self.five[k] + self.two[k] + self.two[k + 20:k + 81:20].sum())

    def calls_in(self, voice, a, b):
        c = self.start[voice]
        return ((c >= a) & (c <= b)).any()

    def talks(self, t, own=False):
        a, b = self.silent
        return self.calls_in("wearer", t + (max(a, .1) if own else a), t + b)      # its own coda is time zero

    def matched(self, s, moments, like):
        """Moments at which the wearer was as deep, moving the same way and rotating as much just before."""
        k, kept = int(10 * s), []
        for t in moments:
            q = int(10 * t)
            if self.covered(t) and self.way[q] == self.way[k] and \
                    abs(self.x[q, 0] - self.x[k, 0]) <= max(5, .25 * self.x[k, 0]) and \
                    abs(self.five[q] - self.five[k]) <= like and abs(self.two[q] - self.two[k]) <= like and \
                    abs(self.one[q] - self.one[k]) <= self.burst and not self.talks(t) and all(abs(q - m) >= 10 * APART for m in kept):
                kept.append(q)
                if len(kept) == MOST:
                    break
        return kept


def read(root):
    pulse, names, codas = {}, {}, {}
    with (root / "S19A/retag.csv").open(newline="") as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            v = [float(r[k]) for k in r if k.startswith("IPI") and r[k] not in ("", "nan", "NaN")]
            v = [i for i in v if i > 0]
            pulse[row] = np.median(v) if v else np.nan
            n = min(int(r["nClicks"]), 41)
            if n >= 3:
                codas.setdefault(r["Tag"][2:], []).append((float(r["TsTo"]), sum(float(r[f"ICI{k}"]) for k in range(1, n)), n, row, r["REC"]))
            if r["Focal"] == "1.0":
                names.setdefault(r["Tag"][2:], Counter())[r["Name"]] += 1
    tags = h.load(root)
    spent = {}
    for s in h.select(tags)[0]:
        spent.setdefault(s["tag"], []).append(s["s"])
    tags = {t: Tag(date, calls, x, pulse) for t, (date, calls, x) in tags.items() if len(x) > 200}
    for t, tag in tags.items():
        tag.whale = names[t].most_common(1)[0][0] if t in names else t
    return tags, spent, codas


def linked(tags):
    """One label for all dates that share a tagged whale, directly or through another date."""
    group = {tag.date: tag.date for tag in tags.values()}
    for _ in group:
        for w in {tag.whale for tag in tags.values()}:
            same = [group[tag.date] for tag in tags.values() if tag.whale == w]
            group = {d: min(same) if g in same else g for d, g in group.items()}
    return group


def moments(tag, name, spent, shift=0, done=()):
    """Yield each call of a contrast with the seconds that may serve as its comparison, nearest first."""
    reach = RULES[name][0]
    voice = "wearer" if name == "own" else "other"      # done: calls scored before, kept 4 s away
    same = tag.start[voice]
    calls = [c for c in tag.calls if c[2] == voice]
    if name != "voice":
        for s, _, _, row in calls:
            away = np.abs(spent - s).min() if len(spent) else np.inf
            if name == "own" or (away == 0 if name == "lead" else away >= 13) and (len(done) == 0 or np.abs(done - s).min() >= 4):
                z = s + shift
                yield z, row, (t for j in range(5, reach + 1) for t in (z - j, z + j) if np.abs(same - t).min() > CLEAR
                              and not ((same > t) & (same < t + tag.clear)).any() and np.abs(tag.spent - t).min() > 4)
    else:
        kinds = []
        for before, now in zip(calls, calls[1:]):
            gap = abs(tag.pulse[now[3]] - tag.pulse[before[3]])
            near = now[0] - before[1] <= RECENT and now[0] >= before[1]
            kinds.append((now[0], now[3], now[0] - before[1], None if not near or not (gap <= SAME or gap > OTHER) else bool(gap > OTHER)))
        for s, row, wait, new in kinds:
            if new:
                same = [t for t, _, w, k in kinds if k is False and abs(t - s) <= reach and abs(w - wait) <= 2]
                yield s, row, sorted(same, key=lambda t: abs(t - s))


def select(tags, spent, name, shift=0, done=None):
    """Sets of one call (member 0) and its matched moments. The shift moves time zero away from the call."""
    sets, tally = [], Counter()
    _, like, least = RULES[name]
    for label, tag in tags.items():
        last = -np.inf
        for s, row, options in moments(tag, name, np.array(spent.get(label, [])), shift, np.array((done or {}).get(label, []))):
            tally["calls"] += 1
            if tag.talks(s, name == "own"):
                tally["wearer calls within 4 s"] += 1
            elif s < last + 4:
                tally["overlaps previous"] += 1
            elif not tag.covered(s):
                tally["no movement record"] += 1
            else:
                kept = tag.matched(s, options, like)
                if len(kept) < least:
                    tally["too few matched moments"] += 1
                    continue
                last = s
                tally["kept"] += 1
                at = np.array([int(10 * s)] + kept)
                sets.append({"date": tag.date, "tag": label, "row": row, "s": s, "five": tag.five[at], "at": at,
                             "after": np.stack([tag.two[at + b] - tag.five[at] for b in (20, 40, 60, 80)], -1)})
    return sets, tally


def times(tags, spent):
    """When the calls of prediction 1 arrived, by tag."""
    done = {}
    for s in select(tags, spent, "fresh")[0]:
        done.setdefault(s["tag"], []).append(s["s"])
    return done


def share(own, others):
    """Share of the others that a value outranks. 50% is chance."""
    return ((own > others) + .5 * (own == others)).mean(0)


def p_lower(u, dates, runs=9999, seed=11):
    """One-sided p that the score is below 50%, when all calls of one date flip together."""
    sums = np.array([(u[dates == d] - .5).sum() for d in np.unique(dates)])
    null = np.random.default_rng(seed).choice([-1, 1], (runs, len(sums))) @ sums
    return (1 + (null <= sums.sum() + 1e-9).sum()) / (runs + 1)


def score(sets, group):
    """The planned score at 2 to 4 s, then results that have no vote."""
    dates = np.array([s["date"] for s in sets])
    u = np.array([share(s["after"][0], s["after"][1:]) for s in sets])
    most = Counter(dates).most_common(1)[0][0]
    rest, one = dates != most, u[:, 1]
    print(f"  outranked at 2-4 s {one.mean():.4f} p={p_lower(one, dates):.4f}, without {most} {one[rest].mean():.4f} "
          f"p={p_lower(one[rest], dates[rest]):.4f}, linked dates p={p_lower(one, np.array([group[d] for d in dates])):.4f}")
    print("  no vote:", ", ".join(f"{b} {m:.4f} p={p_lower(u[:, i], dates):.4f}" for i, (b, m) in enumerate(zip(BINS, u.mean(0)))))
    dip = np.array([share(v[0], v[1:]) for v in (s["after"][:, 1] - s["after"][:, [0, 2, 3]].mean(1) for s in sets)])
    print(f"  no vote: 2-4 s against the other bins {dip.mean():.4f} p={p_lower(dip, dates):.4f}")
    print("  by date:", ", ".join(f"{d} {one[dates == d].mean():.3f}" for d in sorted(set(dates))))


def calibrate(sets, group, runs=400):
    """Swap the real call for a matched moment, and slow the rotation of that moment at 2 to 4 s."""
    dates, rng = np.array([s["date"] for s in sets]), np.random.default_rng(21)
    links, rest = np.array([group[d] for d in dates]), dates != Counter(dates).most_common(1)[0][0]
    # A set with one matched moment has no spare, so compare that moment with another set's from the same date.
    pools = {d: np.concatenate([s["after"][1:, 1] for s in sets if s["date"] == d]) for d in set(dates)}
    base = {d: np.concatenate([s["five"][1:] for s in sets if s["date"] == d]) for d in set(dates)}
    for keep in (1, .7, .5, .8):
        for part in ((0,) if keep == 1 else (.5, 1)):
            found, mean = [], []
            for _ in range(5 * runs if keep == 1 else runs):
                u = np.empty(len(sets))
                for i, s in enumerate(sets):
                    f, b, n = s["after"][1:, 1], s["five"][1:], len(s["after"]) - 1
                    if n == 1:
                        j = rng.integers(len(pools[s["date"]]))
                        f, b = np.append(f, pools[s["date"]][j]), np.append(b, base[s["date"]][j])
                    m = rng.integers(len(f))
                    own = np.log(1 + keep * (np.exp(f[m] + b[m]) - 1)) - b[m] if rng.random() < part else f[m]
                    u[i] = share(own, np.delete(f, m))
                mean.append(u.mean())
                p = p_lower(u, dates, 999), p_lower(u[rest], dates[rest], 999), p_lower(u, links, 999)
                found.append((p[0] <= LEVEL, p[1] <= LEVEL, p[2] <= .05, p[0] <= LEVEL and p[1] <= LEVEL and p[2] <= .05))
            print(f"  rotation × {keep} in {part:.0%} of calls: by date, without the largest date, by linked dates, all three",
                  np.mean(found, 0).round(3), f"mean share {np.mean(mean):.3f}")


def tell(name, sets, group, u=None):
    dates = np.array([s["date"] for s in sets])
    u = np.array([share(s["after"][0], s["after"][1:]) for s in sets]) if u is None else u
    rest = dates != Counter(dates).most_common(1)[0][0]
    p = p_lower(u[:, 1], dates), p_lower(u[rest, 1], dates[rest]), p_lower(u[:, 1], np.array([group[d] for d in dates]))
    print(f"  {name:58} n={len(u):4} " + " ".join(f"{m:.3f}" for m in u.mean(0)) + "  p={:.4f} {:.4f} {:.4f}".format(*p), flush=True)


def followup(tags, spent, codas):
    """Attacks chosen after the scores. None has a vote."""
    group = linked(tags)

    def both(tags, shift=0, done=None):
        return select(tags, spent, "fresh", shift)[0], select(tags, spent, "rest", shift, done or times(tags, spent))[0]

    def changed(silent=None, compass=True, leave=(), burst=np.inf):
        out = {}
        for label, tag in tags.items():
            if label not in leave:
                out[label] = new = copy.copy(tag)
                new.silent, new.burst = silent or tag.silent, burst
                if not compass:
                    new.x = tag.x.copy()
                    new.x[:, 3] = 0
                    new.measure()
        return out
    print("share outranked at 0-2, 2-4, 4-6, 6-8 s, then p at 2-4 s by date, without the largest date, by linked dates")
    first, second = both(tags)
    sets = first + second
    tell("predictions 1 and 3 together", sets, group)
    rate = [np.exp(s["after"][:, 1] + s["five"]) - 1 for s in sets]
    print(f"  median rotation at 2-4 s: calls {np.median([v[0] for v in rate]):.2f}, "
          f"matched moments {np.median([np.median(v[1:]) for v in rate]):.2f} degrees per second")

    def since(s, a, b):
        return tags[s["tag"]].calls_in("wearer", s["s"] + a, s["s"] + b)
    print("the comparison moments")
    used = {}
    for s in first:
        used.setdefault(s["tag"], []).extend(s["at"][1:] / 10)
    near = [min(np.abs(np.array(used.get(s["tag"], [np.inf])) - t)) <= 1 for s in second for t in s["at"][1:] / 10]
    print(f"  prediction 3, moments within 1 s of one used in prediction 1: {np.mean(near):.0%}")
    marked = {}                                   # first start and last end of the codas in each excerpt
    for label, heard in codas.items():
        for start, length, _, _, rec in heard:
            lo, hi = marked.get((label, rec), (start, start + length))
            marked[label, rec] = min(lo, start), max(hi, start + length)
    for name, k in (("prediction 1", first), ("prediction 3", second)):
        inside = [any(a <= t <= b for (tag, _), (a, b) in marked.items() if tag == s["tag"]) for s in k for t in s["at"][1:] / 10]
        print(f"  {name}: {sum(inside)} of {len(inside)} matched moments inside a marked excerpt")
    fresh = changed()
    for label, tag in fresh.items():
        tag.spent = np.array(used.get(label, [-np.inf]))
    tell("prediction 3 without moments within 4 s of those", select(fresh, spent, "rest", 0, times(tags, spent))[0], group)
    bare = changed()
    for tag in bare.values():
        tag.clear = 4
    one, two = both(bare)
    tell("no other whale's coda in the 4 s after a moment", one + two, group)
    tell("  prediction 1 alone", one, group)
    tell("  prediction 3 alone", two, group)
    print("the wearer's own codas")
    for label, silent in (("no rule about wearer codas, calls and moments", (1, 0)), ("no wearer coda from 8 s before to 4 s after, both", (-8, 4))):
        one, two = both(changed(silent))
        tell(label, one + two, group)
        tell("  prediction 1 alone", one, group)
        tell("  prediction 3 alone", two, group)
        if silent == (1, 0):
            tell("  answered within 4 s", [s for s in one + two if since(s, 0, 4)], group)
            tell("  not answered within 4 s", [s for s in one + two if not since(s, 0, 4)], group)
    tell("as scored, wearer coda in the 8 s before", [s for s in sets if since(s, -8, 0)], group)
    tell("as scored, none in the 8 s before", [s for s in sets if not since(s, -8, 0)], group)
    playing = [[any(s <= t <= e for s, e, v, _ in tags[k["tag"]].calls if v == "wearer") for t in k["at"] / 10] for k in sets]
    print(f"  the wearer is in the middle of its own coda: calls {np.mean([v[0] for v in playing]):.1%}, "
          f"matched moments {np.mean(sum((v[1:] for v in playing), [])):.1%}")
    later = [[tags[k["tag"]].calls_in("other", t + 2, t + 4) for t in k["at"] / 10] for k in sets]
    print(f"  another whale's coda starts 2 to 4 s later: calls {np.mean([v[0] for v in later]):.1%}, "
          f"matched moments {np.mean(sum((v[1:] for v in later), [])):.1%}")
    print("the burst of rotation around the call")
    calm = sum(both(changed(burst=.3)), [])
    tell("last second matched too, within .3", calm, group)
    print("leaving out one whale")
    whales = {t.whale for t in tags.values()}
    left = {w: [s for s in sets if tags[s["tag"]].whale != w] for w in whales}
    worst = max(whales, key=lambda w: np.mean([share(s["after"][0, 1], s["after"][1:, 1]) for s in left[w]]))
    tell(f"highest score, without {worst.title()}", left[worst], group)
    print("the compass")
    tell("without the four tags with an unstable compass", sum(both(changed(leave=h.COMPASS)), []), group)
    tell("rotation from pitch and roll only", sum(both(changed(compass=False)), []), group)
    print("codas marked on a partner tag and not on the wearer's")
    for name in ("fresh", "rest"):
        out = []
        for a, tag in tags.items():
            for b in codas:
                if a == b or a[:3] != b[:3]:
                    continue
                d = np.array([y[0] - x[0] for x in codas[a] for y in codas[b] if x[2] == y[2] and abs(x[1] - y[1]) < .004])
                near = (np.abs(d[:, None] - d) < .3).sum(1) if len(d) else np.zeros(1)
                if near.max() < 5:
                    continue
                clock = np.median(d[np.abs(d - d[near.argmax()]) < .3])
                mine = np.array([c[0] for c in codas[a]])
                far = [(c[0] - clock, c[0] - clock + c[1], "other", c[3]) for c in codas[b]
                       if np.abs(mine - c[0] + clock).min() > 1 and 0 < c[0] - clock < len(tag.x) / 10]
                new = copy.copy(tag)
                new.calls = sorted(far)
                new.start = dict(tag.start, other=np.sort(np.append(tag.start["other"], [c[0] for c in far])))
                out += select({a: new}, {}, name)[0]
        tell(f"matched as in prediction {1 if name == 'fresh' else 3}", out, group)
    pairs = {s["tag"] for s in out}
    tell("heard calls on the same tags, 1 and 3", [s for s in sets if s["tag"] in pairs], group)
    print("plain rotation in two seconds, without subtracting the movement before")

    def plain(k, end):
        """Share outranked on rotation over the two seconds ending there, seconds after time zero."""
        out = []
        for s in k:
            two = tags[s["tag"]].two
            at = s["at"] + 10 * end
            v = np.where((at >= 20) & (at < len(two)), two[np.clip(at, 0, len(two) - 1)], np.nan)
            v = np.r_[v[0], v[1:][np.isfinite(v[1:])]]
            out.append(share(v[0], v[1:]) if np.isfinite(v[0]) and len(v) > 1 else .5)
        return np.array(out)
    alone = [s for s in sets if not tags[s["tag"]].calls_in("other", s["s"] - 8, s["s"] - .01)]
    for label, k in (("prediction 1", first), ("prediction 3", second), ("both together", sets),
                     ("no other whale's coda in the 8 s before", alone)):
        dates, before, after = np.array([s["date"] for s in k]), plain(k, -2), plain(k, 4)
        print(f"  {label:40} n={len(k):4} 4 to 2 s before {before.mean():.3f} p={p_lower(before, dates):.4f}, 2 to 4 s after "
              f"{after.mean():.3f} p={p_lower(after, dates):.4f}, deeper after p={p_lower(.5 + after - before, dates):.4f}")
    print("second by second, calls against their matched moments, as scored and with the last second matched too")
    for end in range(-4, 11):
        means = []
        for k in (sets, calm):
            out = []
            for s in k:
                one = tags[s["tag"]].one
                at = s["at"] + 10 * end
                v = np.where((at >= 0) & (at < len(one)), one[np.clip(at, 0, len(one) - 1)], np.nan)
                v = np.r_[v[0], v[1:][np.isfinite(v[1:])]]
                out.append(share(v[0], v[1:]) if np.isfinite(v[0]) and len(v) > 1 else np.nan)
            means.append(np.nanmean(out))
        print(f"  {end - 1:+} to {end:+} s {means[0]:.3f} {means[1]:.3f}")
    print("time zero moved, share at 2-4 s and p by date for predictions 1 and 3")
    for shift in range(-20, 21):
        row = []
        for k in both(tags, shift, times(tags, spent)):
            u = np.array([share(s["after"][0, 1], s["after"][1:, 1]) for s in k])
            row.append(f"{u.mean():.4f} p={p_lower(u, np.array([s['date'] for s in k])):.4f}")
        print(f"  {shift:+} s", *row, flush=True)


def slide(tags, spent, seed, runs):
    """Score whole call sequences slid by a random time within each record: real bunching, no meaning."""
    rng = np.random.default_rng(seed)
    for _ in range(runs):
        moved, lead = {}, {}
        for label, tag in tags.items():
            ok = np.flatnonzero(np.isfinite(tag.five))
            low, span = ok[0] / 10 + 10, (ok[-1] - ok[0]) / 10 - 20
            by = rng.uniform(120, span - 120)

            def to(t):
                return low + (t - low + by) % span
            moved[label] = new = copy.copy(tag)
            new.calls = sorted((to(s), to(s) + e - s, v, row) for s, e, v, row in tag.calls)
            new.start = {v: np.sort(to(t)) for v, t in tag.start.items()}
            lead[label] = to(np.array(spent.get(label, [])))
        done = times(moved, lead)
        for name in ("fresh", "voice", "rest"):
            sets = select(moved, lead, name, done=done if name == "rest" else None)[0]
            u = np.array([share(s["after"][0, 1], s["after"][1:, 1]) for s in sets])
            print(f"{name} {u.mean():.4f} p={p_lower(u, np.array([s['date'] for s in sets]), 1999):.4f} n={len(u)}", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--calibrate", action="store_true")
    parser.add_argument("--slide", type=int, nargs=2, metavar=("SEED", "RUNS"))
    parser.add_argument("--followup", action="store_true")
    parser.add_argument("--only", nargs="+", choices=RULES)
    args = parser.parse_args()
    tags, spent, codas = read(args.root)
    if args.followup:
        return followup(tags, spent, codas)
    if args.slide:
        return slide(tags, spent, *args.slide)
    group = linked(tags)
    print(len(set(group.values())), "groups of linked dates", group)
    done = times(tags, spent)
    for name in args.only or RULES:
        sets, tally = select(tags, spent, name, done=done if name == "rest" else None)
        prior = np.mean([share(s["five"][0], s["five"][1:]) for s in sets])
        print(f"{name}: {dict(tally)} tags {len({s['tag'] for s in sets})} matched moments "
              f"{sum(len(s['after']) - 1 for s in sets)}, outranked before the call {prior:.3f}")
        print("  by date", dict(Counter(s["date"] for s in sets)))
        if args.calibrate and name in ("fresh", "voice", "rest"):
            calibrate(sets, group)
        if not args.calibrate:
            score(sets, group)
            if name == "fresh":
                for shift in (-12, -8, -4, 4, 8, 12):
                    print(f"  time zero moved by {shift:+} s")
                    score(select(tags, spent, name, shift)[0], group)


if __name__ == "__main__":
    main()
