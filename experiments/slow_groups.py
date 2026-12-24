"""Do slow clicks come in groups of one preferred size? Rule and score. Input: click times, no sound.

A voice is one direction in one file: click times in seconds.
beat    median of the gaps of 2.5-8 s that are under 1.5 times their lower quartile
train   clicks with gaps of at most 25 s
break   a gap over 1.2 beats; it ends a group
score   pairs of groups of equal size within a voice. Groups of one click are not counted.
null    in every train the same clicks and the same number of groups, dealt out at random, every way equally
        likely. This is a renewal process: gaps shuffled inside the train, with the number of lone clicks kept.
D       (seen - expected) / SD, summed over the voices of an encounter first. Above 0: more equal than chance.
Test: mean D over encounters against 9,999 draws from the null.
sure    the same score from pauses that a lost click of an even series cannot make, judged by the pace around the pause
Times are compared in whole ticks of 1/80,000 s, so a gap exactly on a limit never hangs on rounding.
Run without arguments for the self-tests."""
import math
import numpy as np

BREAK, LONGEST, LEAST, DRAWS, NEAR, FEW = 1.2, 25.0, 8, 9999, .2, 12
AROUND, WIDE = 6, 2.5   # sure test: one-beat gaps that give the local pace; width per beat of the pause, in usual deviations of the voice
TICK = 80000          # per second: whole for the samples of S09 (1/16,000 s) and the four decimals of the AEON list


def ticks(t): return np.rint(np.asarray(t, float) * TICK).astype(np.int64)
def percent(x): return round(100 * x)


def beat(t):
    g = np.diff(ticks(t)); g = g[(g > 2.5 * TICK) & (g < 8 * TICK)]          # quarters of a tick are exact in floats
    return float(np.median(g[g < 1.5 * np.quantile(g, .25)])) / TICK if len(g) >= 5 else None


def steady(t, m):
    """At least 40% of the gaps up to 25 s lie within a tenth of the beat."""
    g = np.diff(ticks(t)); g = g[g <= LONGEST * TICK]; twice = ticks(2 * m)
    return len(g) > 0 and 5 * (10 * abs(2 * g - twice) <= twice).sum() >= 2 * len(g)


def local(t, m, nearby=True):
    """For the sure test, at every gap: twice the local beat, in ticks, and four times the usual deviation there, in ticks.
    None if the voice has under seven one-beat gaps.
    one-beat gap   0.7 to 1.2 beats of the file, limits included
    local beat     median of the six one-beat gaps nearest in time, never the gap itself; on a tie the earlier one
    deviation      of a one-beat gap from its local beat; the usual one is their median over the voice, or the median over the
                   same six nearest gaps if that is larger. nearby=False: always over the voice, the rule before 24 December 2026"""
    t, twice = ticks(t), int(ticks(2 * m)); d, mid = np.diff(t), t[1:] + t[:-1]
    one = np.flatnonzero((20 * d >= 7 * twice) & (200 * d <= percent(BREAK) * twice))
    if len(one) <= AROUND: return None
    middle = lambda x: (x := np.sort(x, axis=-1))[..., (x.shape[-1] - 1) // 2] + x[..., x.shape[-1] // 2]          # twice the median
    six = np.array([(o := one[one != i])[np.argsort(abs(mid[o] - mid[i]), kind="stable")[:AROUND]] for i in range(len(d))])
    pace = middle(d[six]); off = abs(2 * d - pace); usual = middle(off[one])
    return pace, np.maximum(usual, middle(off[six])) if nearby else np.full(len(d), usual)


def groups(t, m, end, cut=BREAK, sure=False):
    """Group sizes per train. A group that the start or end of the file may have cut is left out.
    sure: a pause of up to 25 s that is k = 1, 2, 3, ... local beats long, give or take 0.2 local beats or 2.5 k usual deviations
    if that is more, may be a slow gap or hide missed clicks of an even series. It then ends the train and the groups on both
    sides are left out. k is the nearest whole number.
    Only for comparison: sure="voice", one usual deviation for the whole voice, the sure test before 24 December 2026, and
    sure="file", before 23 December 2026, a fifth of a beat around 2, 3, ... beats of the whole file."""
    if sure and sure != "file" and (near := local(t, m, sure != "voice")) is None: return []
    t, twice = ticks(t), int(ticks(2 * m)); limit = percent(cut) * twice          # limit: 200 times the longest gap inside a group
    pace, usual = near if sure and sure != "file" else (np.full(len(t), twice), np.zeros(len(t), int))
    out, n, torn = [[]], 1, 200 * t[0] < limit
    for d, q, w in zip(np.diff(t), pace, usual):
        if 200 * d <= limit: n += 1; continue
        k = (4 * d + q) // (2 * q)                          # the nearest whole number of beats
        hides = sure and d <= LONGEST * TICK and (k > 1 or sure != "file") and 200 * abs(2 * d - k * q) <= max(2 * percent(NEAR) * q, percent(WIDE) * k * w)
        if not torn and not hides: out[-1].append(n)
        n, torn = 1, hides
        if hides or d > LONGEST * TICK: out.append([])
    if not torn and 200 * (ticks(end) - t[-1]) >= limit: out[-1].append(n)
    return [g for g in out if g]


def voice(t, end, cut=BREAK, sure=False):
    """Trains that can vary (two or more groups of two or more clicks, not all pairs), or [] if the voice does not qualify."""
    t = np.asarray(t, float)
    m = beat(t) if len(t) >= LEAST else None
    if m is None or not steady(t, m): return []
    g = [[n for n in x if n > 1] for x in groups(t, m, end, cut, sure)]
    return [x for x in g if len(x) > 1 and sum(x) > 2 * len(x)]


def deal(sizes, n, rng):
    """n random ways to share the clicks of a train among its groups, two or more to each."""
    k, m = len(sizes), sum(sizes) - len(sizes) - 1       # k - 1 bars among m places
    bars = np.sort(np.argsort(rng.random((n, m)), 1)[:, :k - 1], 1)
    return np.diff(np.c_[np.full(n, -1), bars, np.full(n, m)], axis=1) + 1


def same(a):
    """Pairs of equal size in every row."""
    return sum((c := (a == s).sum(1)) * (c - 1) / 2 for s in range(2, a.max() + 1))


def threes(a): return (a == 3).sum(1) * 1.


def encounter(voices, rng, draws=DRAWS, score=same):
    """D of an encounter and its draws under the null. None if nothing can vary."""
    seen, z = 0., np.zeros(draws)
    for v in voices:
        seen += float(score(np.array([sum(v, [])]))[0]); z += score(np.concatenate([deal(x, draws, rng) for x in v], 1))
    return ((seen - z.mean()) / z.std(), (z - z.mean()) / z.std()) if len(voices) and z.std() > 0 else None


def test(encounters, seed=20261222, draws=DRAWS, score=same):
    rng = np.random.default_rng(seed); E = [r for e in encounters if (r := encounter([v for v in e if v], rng, draws, score))]
    if not E: return dict(n=0, p=1., d=np.zeros(0))
    d = np.array([a for a, _ in E]); z = np.mean([b for _, b in E], 0)
    return dict(n=len(d), mean=float(d.mean()), p=float((1 + (z >= d.mean() - 1e-9).sum()) / (draws + 1)), positive=int((d > 0).sum()),
                without_best=float(np.sort(d)[:-1].mean()) if len(d) > 1 else math.nan, d=d)


def main(a):
    """The rule over dates: enough dates, p, 60% of dates above 0, and a mean above 0 without the best date."""
    return a["n"] >= FEW and a["p"] <= .05 and 5 * a["positive"] >= 3 * a["n"] and a["without_best"] > 0


def verdict(a, b):
    """a: all breaks. b: only breaks that no missed click of an even series can make (sure). Both must meet the same rule over dates."""
    if a["n"] < FEW: return "too few cases"
    if not main(a): return "not shown"
    return "one preferred size" if main(b) else "equal sizes, but fading or a few dates may make them"


if __name__ == "__main__":
    rng = np.random.default_rng(1)
    t = np.cumsum([20, 4.5, 4.5, 7, 4.5, 4.5, 9, 4.5, 4.5, 40, 4.5, 6, 4.5, 4.5])
    assert abs(beat(t) - 4.5) < 1e-9 and groups(t, 4.5, 600) == [[3, 3, 3], [2, 3]] == voice(t, 600)
    assert groups(t, 4.5, t[-1] + 1)[-1] == [2] and groups(t - 19, 4.5, 600)[0] == [3, 3]
    q = np.cumsum([20, 5, 5, 7, 5, 5, 10, 5, 5, 7, 5, 5, 8, 5])         # the gap of 10 may hide a click
    assert groups(q, 5., 600) == [[3, 3, 3, 3, 2]] and groups(q, 5., 600, sure=True) == [[3], [3, 2]]
    # a value exactly on a limit is decided by the rule, wherever in the file it lies
    for first in rng.integers(6 * 16000, 300 * 16000, 300) / 16000:
        at = lambda *gaps: np.round(np.cumsum([first, *gaps]) * 16000) / 16000
        assert groups(at(5, 6, 5, 25, 5), 5., 600) == [[4, 2]]                     # 1.2 beats stays inside, 25 s does not end a train
        for gap, whole in ((9, 0), (11, 0), (14, 0), (16, 0), (8.9999375, 1), (11.0000625, 1)):      # 1.8, 2.2, 2.8 and 3.2 beats are not sure
            assert groups(at(5, 5, 5, 5, gap, 5, 5, 5), 5., 600, sure=True) == ([[5, 4]] if whole else [])
            assert groups(at(5, gap, 5), 5., 600, sure="file") == ([[2, 2]] if whole else []) and groups(at(5, gap, 5), 5., 600, sure=True) == []       # under seven one-beat gaps
        # seven uneven one-beat gaps: around the pause 5.1 s is the median of the nearest six; deviations .1 .5 .2 .4 .3 .5 .1 s, usual .3,
        # of the nearest six .35. Width at 1, 2, 3 beats: 1.02 s (0.2 beats), 1.75 s, 2.625 s. At 12.75 s, 2.5 beats, k is 3
        # with one usual deviation for the voice, as before 24 December 2026: 1.02 s, 1.5 s, 2.25 s
        uneven = lambda gap, sure=True: groups(at(5, 4.6, 5.2, gap, 5.4, 4.8, 5.5, 5), 5., 600, sure=sure)
        for gap in (6.12, 8.45, 11.95, 12.75): assert uneven(gap) == []
        for gap in (6.1200625, 8.4499375, 11.9500625, 12.7499375): assert uneven(gap) == [[4, 5]]
        for gap in (6.12, 8.7, 11.7, 13.05, 17.55): assert uneven(gap, "voice") == []
        for gap in (6.1200625, 8.6999375, 11.7000625, 13.0499375, 17.5500625): assert uneven(gap, "voice") == [[4, 5]]
        # the larger of the two deviations counts: a pause of 8.5 s is sure among even gaps of an even voice, not in its loose part, though
        # the whole voice has a usual deviation of 0; and not among even gaps of a voice that is loose elsewhere
        even, loose = [5] * 6, [4.6, 5.4, 4.6, 5.4]
        parts = lambda n, sure: groups(at(*even, 8.5, *even, 26, *loose * n, 8.5, *loose * n), 5., 600, sure=sure)
        assert parts(1, True) == [[7, 7]] and parts(1, "voice") == [[7, 7], [5, 5]] and parts(3, True) == parts(3, "voice") == []
        assert steady(at(5.5, 4.5, 7, 7, 7), 5.) and not steady(at(5.5, 4.4999375, 7, 7, 7), 5.)      # a tenth, 40%
        assert beat(at(2.5, 8, 5, 5, 5, 5, 5)) == 5 and beat(at(2.5, 8, 5, 5, 5, 5)) is None           # 2.5 and 8 s are out
    # every fourth click lost while the pace slows by a third: every pause is two beats of its surroundings, but not of the whole file
    slow = np.round(np.cumsum(np.r_[20, 4 * 1.004 ** np.arange(71)]) * 16000) / 16000; slow = slow[np.arange(72) % 4 < 3]
    assert voice(slow, 600, sure="file") == [[3, 3], [3, 3, 3]] and voice(slow, 600, sure=True) == []
    a = deal([3, 3, 2], 30000, rng); assert (a.sum(1) == 8).all() and a.min() == 2
    u, n = np.unique(a, axis=0, return_counts=True); assert len(u) == 6 and n.min() > 4700     # 6 ways, equally likely
    # gaps shuffled inside a train, kept when no click is alone, give the same chances
    s = [tuple(q) for q in (np.diff(np.r_[0, np.sort(rng.choice(np.arange(1, 8), 2, replace=False)), 8]) for _ in range(30000)) if min(q) > 1]
    assert abs(np.mean([len(set(q)) == 1 for q in s]) - np.mean(same(a) == 3)) < .02
    assert same(np.array([[3, 3, 3, 2, 2, 5]]))[0] == 4 and threes(np.array([[3, 3, 2]]))[0] == 2
    # one date alone never earns the strongest reading, though it can carry p; the same groups on most dates do
    rng = np.random.default_rng(0); chance = [[[deal([3, 3, 4, 5], 1, rng)[0].tolist()] for _ in range(4)] for _ in range(20)]; strong = [[[3, 3, 3, 3, 3, 2, 5]]] * 24
    one, most = test([strong] + chance[1:], draws=999), test([strong] * 14 + chance[14:], draws=999)
    assert one["p"] <= .05 and one["n"] == 20 and verdict(most, one) != "one preferred size" == verdict(most, most)
    assert verdict(most, test([strong] * 11, draws=999)) != "one preferred size"          # agreeing, but under 12 dates
    print("self-tests pass")
