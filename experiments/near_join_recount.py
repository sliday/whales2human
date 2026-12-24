"""Independent recount of near-join-plan.md, written from the plan and the two call tables only.

Usage: python3 -I experiments/near_join_recount.py [--no-echo]
Prints calls after the echo rule, Test 1 (join/wait ratio C, jackknife over 5-minute blocks, far
control, quotient, C without each encounter), Test 2 (frozen forecast) and a permutation check that
moves direction tracks or single calls in time. Needs scipy.
"""
import csv
import math
import random
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from itertools import accumulate
from pathlib import Path
from scipy import stats

HERE = Path(__file__).parent


def load(name, far=False):
    """Calls (start, end, delay, click times) per encounter; the far table gets the plan's call rule here."""
    rows = list(csv.DictReader(open(HERE / name)))
    top, out = max(abs(float(r["delay_ms"])) for r in rows), defaultdict(list)
    for r in rows:
        d, s = float(r["delay_ms"]), float(r["start"])
        if far and not (r["kind"] in ("coda", "three") and int(r["stray"]) <= 8 and abs(d) < top - 0.4):
            continue
        clicks = list(accumulate([s] + [float(g) / 1000 for g in r["gaps_ms"].split()]))
        out["far" if far else r["encounter"]].append((s, float(r["end"]), d, clicks))
    return {k: sorted(v) for k, v in out.items()}


def matches(a, b, off):
    """Clicks of a and b (sorted) that agree within 1.5 ms when b is moved back by off."""
    m = i = j = 0
    while i < len(a) and j < len(b):
        g = b[j] - off - a[i]
        m, i, j = (m + 1, i + 1, j + 1) if abs(g) <= 0.0015 else (m, i, j + 1) if g < 0 else (m, i + 1, j)
    return m


def drop_echoes(calls):
    """Drop a call whose clicks repeat an earlier call up to 8 s before and at least 1 ms away in delay."""
    def is_echo(a, b):
        need = max(3, 0.75 * min(len(a[3]), len(b[3])))
        return abs(a[2] - b[2]) >= 1 and any(
            0 <= y - x <= 8 and matches(a[3], b[3], y - x) >= need for x in a[3] for y in b[3])
    return [b for j, b in enumerate(calls) if not any(b[0] - a[0] <= 8 and is_echo(a, b) for a in calls[:j])]


def pairs(t, d, sep, lo, hi):
    """Index of the earlier call of every pair with lag in [lo, hi) s and delays at least sep ms apart."""
    for i in range(len(t)):
        for j in range(bisect_left(t, t[i] + lo - 1e-4), len(t)):
            lag = round(t[j] - t[i], 4)
            if lag >= hi:
                break
            if lag >= lo and abs(d[j] - d[i]) >= sep:
                yield i


def jackknife(blocks, stat):
    """Delete-one-block jackknife of stat(column sums): (estimate, se, low, high, df), t interval."""
    tot = [sum(v[i] for v in blocks.values()) for i in range(len(next(iter(blocks.values()))))]
    leave = [stat([a - b for a, b in zip(tot, v)]) for v in blocks.values()]
    n, m = len(leave), sum(leave) / len(leave)
    se = math.sqrt((n - 1) / n * sum((x - m) ** 2 for x in leave))
    q = stats.t.ppf(0.975, n - 1)
    return stat(tot), se, stat(tot) - q * se, stat(tot) + q * se, n - 1


def blocks(data, sep):
    """Counts of join, wait and 3-10 s pairs per (encounter, 5-minute block of the earlier call)."""
    out = defaultdict(lambda: [0, 0, 0])
    for enc, calls in data.items():
        t, d = [c[0] for c in calls], [c[2] for c in calls]
        for k, (lo, hi) in enumerate([(.15, 1), (1, 3), (3, 10)]):
            for i in pairs(t, d, sep, lo, hi):
                out[enc, int(t[i] // 300)][k] += 1
    return out


def test1(near, far):
    log_c = lambda t: math.log((t[0] + .5) / .85 / ((t[1] + .5) / 2))  # join 0.85 s wide, wait 2 s
    tot = lambda b, skip=None: [sum(v[i] for k, v in b.items() if k[0] != skip) for i in range(3)]
    ci = lambda r: f"{math.exp(r[0]):.2f} ({math.exp(r[2]):.2f} to {math.exp(r[3]):.2f})"
    nb, fb = blocks(near, 1), blocks(far, 2.5)
    n, f = jackknife(nb, log_c), jackknife(fb, log_c)
    q, se, quo = stats.t.ppf(.975, min(n[4], f[4])), math.hypot(n[1], f[1]), n[0] - f[0]
    drop = {e: math.exp(log_c(tot(nb, e))) for e in near}
    print(f"pairs join, wait, 3-10 s: near {tot(nb)} in {len(nb)} blocks, far {tot(fb)} in {len(fb)} blocks")
    print(f"C near {ci(n)}, C far {ci(f)}, near / far {ci((quo, 0, quo - q * se, quo + q * se))}")
    print("C without each encounter:", {e: round(c, 2) for e, c in drop.items()})
    ok = math.exp(n[2]) > 1 and quo - q * se > 0 and min(drop.values()) > 1
    print("reading 1:", "transfers" if ok else "does not transfer" if math.exp(n[3]) < 1.88 else "undetermined")


def score(calls, starts, t, ref):
    """(own clock, with the other's call) scores at time t of a silence whose call had delay ref; None if it abstains."""
    j = w = far = own = 0
    for c in calls[bisect_left(starts, t - 60):bisect_right(starts, t)]:
        lag = round(t - c[0], 4)
        if abs(c[2] - ref) < 1:
            own += 0 < lag < 60  # the starting event itself (lag 0) is not an own call
        elif lag < .15:
            return None
        else:
            j, w, far = j + (lag < 1), w + (1 <= lag < 3), far + (3 <= lag < 60)
    L = math.log1p
    return (.174 * L(far) - .135 * L(own), 1.003 * (j > 0) - .373 * (w > 0) + .120 * L(far) - .162 * L(own))


def forecast(calls):
    """(5-minute block of the call that starts the silence, gain in nats) for each scored start."""
    starts, last, sil = [c[0] for c in calls], calls[-1][0], []
    for i, a in enumerate(calls):
        nxt = next((c[0] for c in calls[i + 1:] if abs(c[2] - a[2]) < 1), None)
        ended = nxt is not None and nxt - a[1] <= 60
        u = nxt - a[1] if ended else min(60, last - a[1])
        if u > 0:
            sil.append((i, u, ended))
    out = []
    for i, u, ended in sil:
        mine = score(calls, starts, calls[i][1] + u, calls[i][2]) if ended else None
        if mine is None:
            continue
        others = (score(calls, starts, calls[k][1] + u, calls[k][2]) for k, uk, _ in sil if k != i and uk >= u)
        rows = [mine] + [r for r in others if r]
        if len(rows) > 1:
            lse = [math.log(sum(math.exp(r[m]) for r in rows)) for m in (0, 1)]
            out.append((int(calls[i][0] // 300), (mine[1] - lse[1]) - (mine[0] - lse[0])))
    return out


def test2(near):
    per, blk = {e: forecast(c) for e, c in near.items()}, defaultdict(lambda: [0, 0])
    for e, v in per.items():
        for b, g in v:
            blk[e, b][0] += g
            blk[e, b][1] += 1
    r = jackknife(blk, lambda t: t[0] / t[1])
    gain = {e: round(sum(g for _, g in v) / len(v), 4) for e, v in per.items()}
    print("scored starts:", {e: len(v) for e, v in per.items()}, "total", sum(map(len, per.values())))
    print(f"mean gain {r[0]:.4f} nats per start ({r[2]:.4f} to {r[3]:.4f}), {len(blk)} blocks; per encounter {gain}")
    print("reading 2:", "holds" if r[2] > 0 and sum(g > 0 for g in gain.values()) >= 3 else "fails" if r[0] <= 0 else "undetermined")


def tracks(calls):
    """Direction tracks: a call joins the nearest track whose last call is under 1 ms away and under 120 s back; cut per 5 minutes."""
    last, out = [], defaultdict(list)
    for n, c in enumerate(calls):
        near = [(abs(x[0] - c[2]), k) for k, x in enumerate(last) if abs(x[0] - c[2]) < 1 and c[0] - x[1] <= 120]
        k = min(near)[1] if near else len(last)
        last[k:k + 1] = [[c[2], c[0]]]
        out[k, int(c[0] // 300)].append(n)
    return list(out.values())


def permute(near, lo, hi, by_track, sets=1000, seed=7):
    """Join pairs against sets where each track (or call) moves by one random shift of lo to hi s, either way."""
    rng, obs, null, stuck, moves = random.Random(seed), {}, {}, 0, 0
    for e, calls in near.items():
        t, d = [c[0] for c in calls], [c[2] for c in calls]
        count = lambda times: sum(1 for _ in pairs(*zip(*sorted(zip(times, d))), 1, .15, 1))
        cells, groups = {int(x // 60) for x in t}, tracks(calls) if by_track else [[n] for n in range(len(calls))]
        obs[e], null[e] = count(t), []
        for _ in range(sets):
            new = list(t)
            for g in groups:
                moves += 1
                for _ in range(100):  # shifted calls must land in a minute where this encounter has calls
                    s = rng.choice((-1, 1)) * rng.uniform(lo, hi)
                    if all(int((t[n] + s) // 60) in cells for n in g):
                        break
                else:
                    s, stuck = 0, stuck + 1
                for n in g:
                    new[n] = t[n] + s
            null[e].append(count(new))
    row = lambda o, v: (f"{o} vs {sum(v) / len(v):.1f} ({sorted(v)[len(v) // 40]}-{sorted(v)[-len(v) // 40]}), "
                        f"p {(1 + sum(x >= o for x in v)) / (1 + len(v)):.3f}")
    print(f"{'tracks' if by_track else 'calls'} moved {lo}-{hi} s ({stuck / moves:.1%} kept in place), observed vs moved:")
    print("  pooled", row(sum(obs.values()), [sum(x) for x in zip(*null.values())]))
    print("  " + "; ".join(f"{e[5:]} {row(obs[e], v)}" for e, v in null.items()))


if __name__ == "__main__":
    near, far = load("near-join-calls.csv"), load("far-groups-codas.csv", far=True)
    n_far = len(far["far"])
    if "--no-echo" not in sys.argv:
        near, far = ({e: drop_echoes(c) for e, c in x.items()} for x in (near, far))
    print("calls per encounter:", {e: len(c) for e, c in near.items()}, "total", sum(map(len, near.values())))
    print(f"far control: {n_far} calls by the call rule, {len(far['far'])} after the echo rule\n\nTest 1")
    test1(near, far)
    print("\nTest 2")
    test2(near)
    print("\nPermutation check (join pairs, 0.15-1 s, 1000 sets per encounter)")
    for lo, hi, by_track in [(10, 30, True), (30, 120, True), (10, 30, False)]:
        permute(near, lo, hi, by_track)
