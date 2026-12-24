"""Does check_yes.py catch a yes that the recordings make alone, and leave a true one alone? python3 check_yes_trial.py TABLES, 4 GB, a quarter of an hour.

90 recordings of stations 14 and 16 with a whale, all with the shots of other days, in five worlds. What the shots do comes at the listed
times with an error as large as the real one: steps of 20.9 ms, rounded to 10 ms, and 4 ms more (timing.py).
hidden   no whale reacts, but after one shot in 6 the background rises by 15 dB for 1.5 to 5 s and hides whatever clicks there
pauses   nothing is hidden, but the whale itself falls silent after one shot in 6: its clicks and echoes are taken out of the sound
pulses   no whale reacts, but every shot puts eight pulses of 1 ms and 25 dB among the clicks within 3.5 s, and the search takes them for clicks
late     the whale's own clicks come 20 ms later after every shot: they are taken out of the sound and laid in again at their new times
nothing
And pulses once more without step 1 of the check, which is the check as it first was, in commit 7f406ea92.
"""

import concurrent.futures
import sys

import numpy as np

import air_gun_pause as g
import check_yes
import rule

SEED, SHARE = 5, 1 / 6
PULSES = np.array([0, 0.45, 0.95, 1.4, 1.95, 2.4, 2.95, 3.5])  # s after a shot


def listed_wrong(n, rng):
    """By how much the listed times of n shots are off, in s."""
    return rng.uniform(-0.01043, 0.01043, n) + rng.uniform(-0.005, 0.005, n) + rng.normal(0, 0.004, n)


def search(r, t, env):
    """The whale of the recording, searched in this sound, with its peaks."""
    new = r | {"pieces": [], "peaks": []}
    for i, w in enumerate(g.pieces(t)):
        times, q = g.a.clicks(t[w], env[w])
        times, q = np.round(times, 4), np.round(q, 1)
        found = g.whale(times, q, g.number(r["file"]) + i)
        new["pieces"].append(found and {"tc": found[0], "q": found[1]})
        new["peaks"].append((times, q) if found else None)
    return new


def hide(t, env, start, end, rng):
    """Noise 15 dB above the background from each start to its end."""
    noisy = np.zeros(len(t), bool)
    for a, b in zip(np.searchsorted(t, start), np.searchsorted(t, end)):
        noisy[a:b] = True
    noise = np.hypot(*rng.standard_normal((2, len(t)))) / np.sqrt(2) * g.a.height(t, env)[1] * 10 ** (15 / 20)
    return np.hypot(env, np.where(noisy, noise, 0.0))


def hush(r, t, env, start, end):
    """The whale's own clicks and their echoes are gone from each start to its end."""
    env = env.copy()
    for w, p, k in zip(g.pieces(t), r["pieces"], r["peaks"]):
        if p:
            tc, times = np.array(p["tc"]), np.array(k[0])
            own = np.isin(times, tc)
            of = np.searchsorted(tc, times)
            of[~own] = g.echoes(tc, times[~own])
            gone = times[np.r_[np.any((tc[:, None] >= start) & (tc[:, None] <= end), axis=1), False][of]]
            env[w] = check_yes.blank(t[w], env[w], gone)
    return env


def shift(r, t, env, arrive):
    """The whale's own clicks come 20 ms later after every shot."""
    env = env.copy()
    for w, p, k in zip(g.pieces(t), r["pieces"], r["peaks"]):
        if p:
            env[w] = g.a.lay(check_yes.blank(t[w], env[w], check_yes.of_whale(p, k)), t[w], g.late(np.array(p["tc"]), arrive, 0.020), np.array(p["q"]))
    return env


def one(job):
    r, donor, world = job
    if world == "pulses, without step 1":
        check_yes.PART = np.inf
    rng = np.random.default_rng([SEED, g.number(r["file"])])
    _, (t, env) = g.levels(*g.read(r["file"]))
    env = env.astype(float)
    arrive = g.arrivals(np.array(r["shots"]), np.array(r["numbers"]), rng)
    arrive += listed_wrong(len(arrive), np.random.default_rng([SEED, g.number(r["file"]), 1]))
    start = arrive[rng.random(len(arrive)) < SHARE]
    end = start + rng.uniform(1.5, 5, len(start))
    if world == "hidden":
        env = hide(t, env, start, end, rng)
    elif world == "pauses":
        env = hush(r, t, env, start, end)
    elif world.startswith("pulses"):
        env = g.a.lay(env, t, np.sort((arrive[:, None] + PULSES).ravel()), np.full(len(arrive) * len(PULSES), 25.0))
    elif world == "late":
        env = shift(r, t, env, arrive)
    r = search(r, t, env)
    if g.beats(r) is None:
        return None
    return {"weeks": [g.week(r)], "scores": [[g.score(r)]]}, check_yes.lay((r, donor), (None, (t, env)))


def tell(world, heard, lines):
    said = {}
    for name, col in (("delay", 0), ("pause", 2)):
        value, error = g.a.contrast((1, g.items(heard, col)))
        said[name] = "yes" if value > g.Z * error else "no yes"
        print(f"{world}, {len(heard)} recordings, {name}: whales over zero {value:+.3f} ± {error:.3f}, {value / error:+.1f} errors")
    check_yes.verdict(lines, said, lambda line: print("  " + line))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    rows, rng = rule.load(sys.argv[1], True), np.random.default_rng(SEED)
    whales = [r for r in rule.WHALES if len(g.trains(r)) >= 5]
    whales = [rule.with_shots_of(whales[k], rng) for k in rng.choice(len(whales), 90, replace=False)]
    donors = [rule.DONORS[k] for k in rng.choice(len(rule.DONORS), 90, replace=False)]
    for world in ("hidden", "pauses", "pulses", "late", "nothing", "pulses, without step 1"):
        with concurrent.futures.ProcessPoolExecutor(4) as pool:
            tell(world, *zip(*filter(None, pool.map(one, [(r, d, world) for r, d in zip(whales, donors)], chunksize=2))))
