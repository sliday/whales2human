"""How often does the rule say yes, no or undecided? Whole made-up studies from click times alone, through the comparison itself.

  python3 rule.py STUDIES RECORDINGS WORKERS [CASE ...]
  python3 rule.py worth WHALES WORKERS     is a planted reaction worth as much as a real one, also on top of a real one?

Six recordings to a station day share one whale and one survey. Ten other whales instead of twenty, to save time.
Deaf whales are not laid into sound here; attacks.py does that.
"""

import collections
import concurrent.futures
import sys
import zlib

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else ".")
import air_gun_beat as a

ROUGH, STEADY = {"wobble": 0.055}, {"wobble": 0.02}  # natural change from one interval to the next
CASES = {  # whales that hear shots, whales that do not, how the shots come
    "nothing": ({}, {}, ""),
    "nothing, heard whales less steady than deaf ones": (ROUGH, STEADY, ""),
    "nothing, heard whales steadier than deaf ones": (STEADY, ROUGH, ""),
    "nothing, whales near ships swing their pace every 9 to 11 s": ({"swing": 0.04}, {}, ""),
    "nothing, 97% of recordings from surveys with one interval": ({}, {}, "one interval"),
    "nothing, whales hardly ever pause": ({"rests": 0.0005}, {"rests": 0.0005}, ""),
    "nothing, whales pause as rarely as on the development stations": ({"rests": 0.008}, {"rests": 0.008}, ""),
    "20 ms later": ({"delay": 0.02}, {}, ""),
    "20 ms later, heard whales less steady than deaf ones": ({"delay": 0.02, **ROUGH}, STEADY, ""),
    "20 ms later, 97% of recordings from surveys with one interval": ({"delay": 0.02}, {}, "one interval"),
    "50 ms later after the shots of a second ship that we do not follow": ({"delay": 0.05}, {}, "second ship"),
    "20 ms later, two surveys with unlike whales": ({"delay": 0.02}, {}, "unlike"),
    "20 ms later, but only at two of the four stations": ({"delay": 0.02}, {}, "half"),
    "40 ms later, but only at two of the four stations": ({"delay": 0.04}, {}, "half"),
    "a pause after one shot in ten": ({"pause": 0.1}, {}, ""),
    "a pause after one shot in ten, two surveys with unlike whales": ({"pause": 0.1}, {}, "unlike"),
    "a pause after one shot in ten, other pauses as on the development stations": ({"pause": 0.1, "rests": 0.008}, {"rests": 0.008}, ""),
}


def whale(rng, arrive, delay=0.0, pause=0.0, wobble=0.035, swing=0.0, rests=0.02):
    tc = a.made_whale(rng, arrive, delay, pause, wobble, rests=rests)
    if swing:
        tc = tc + swing * np.sin(2 * np.pi * tc / rng.uniform(9, 11) + rng.uniform(0, 6))
    return tc[(rng.random(len(tc)) > 0.03) & (tc > a.EDGE[0]) & (tc < 63.8)]


def records(rng, n, kind, ways, how):
    out = []
    while len(out) < n:
        k = len(out)
        if k % 6 == 0:
            survey = 12.0 if how == "one interval" and rng.random() < 0.97 else rng.uniform(7, 15)
            deaf_ear = {"delay": 0.0} if how == "half" and k // 6 % 2 else {}
            if how == "unlike":  # four in five recordings from restless whales under quick shots, the others from steady ones
                survey, unlike = (9.3, {"wobble": 0.055, "rests": 0.026}) if rng.random() < 0.8 else (12.6, {"wobble": 0.02, "rests": 0.003})
        times = np.arange(rng.uniform(0, survey), 64, survey) + 0.0
        if len(times) < 4:
            continue
        r = {"station": f"stn{13 + 2 * (k // 6 % 4)}", "day": f"{kind}{k // 6:04d}", "file": f"{kind}{k}", "clear": 0.85, "least": 0.8, "rise": 9.0}
        r.update(leak=0.2, loud=120.0, quiet=100.0, period=survey, shots=list(times + rng.normal(0, 0.02, len(times))))
        if kind != "stage":
            ship = rng.uniform(7, 15) if how == "second ship" else survey
            r["tc"] = whale(
                rng, np.arange(-3, 12) * ship + rng.uniform(0, ship) if kind == "heard" else [], **{**ways, **deaf_ear, **(unlike if how == "unlike" else {})}
            )
            if not a.good_train(r["tc"]):
                continue
        out.append(r)
    return out


def quick_deaf(job):
    _, r, d, seed = job
    times, period, out = np.array(r["shots"]), r["period"], []
    for reaction in a.REACTIONS:
        tc = a.plant(d["tc"], *reaction, times, period, np.random.default_rng([a.SEED, seed]))
        out.append(a.react(tc[tc < 63.8], times, period))
    return (r["station"] + r["day"], d["station"] + d["day"]), out


def study(job):
    case, seed, n = job
    a.deaf, a.SEED, a.OTHERS = quick_deaf, 1000 + seed, 10
    rng = np.random.default_rng([seed, zlib.crc32(case.encode())])
    near, far, how = CASES[case]
    rows, donors, stages = (records(rng, n, kind, ways, how) for kind, ways in (("heard", near), ("calm", far), ("stage", {})))
    got = a.compare(rows, [(None, r) for r in stages], donors, workers=1, say=lambda text: None)
    return got["verdict"], got["delay"]["says"][:3], got["pause"]["says"][:3]


def worth(seed):
    """Delay score of one whale that does not react, that does, and of both with a planted reaction on top."""
    rng = np.random.default_rng([77, seed])
    guns, period = a.made_shots(rng)
    arrive, dice = np.r_[guns[0] - 2 * period, guns[0] - period, guns] + rng.uniform(0, 8), rng.integers(1 << 30)
    out = []
    for delay in (0.0, a.REACTIONS[1][0]):
        tc = a.made_whale(np.random.default_rng(dice), arrive, delay)
        for tcs in ([tc], [a.plant(tc, *a.REACTIONS[1], guns, period, rng) for _ in range(6)]):
            got = [a.react(v[(v > a.EDGE[0]) & (v < 63.8)], guns, period) for v in tcs]
            out.append(np.mean([g[0] for g in got]) if all(got) else np.nan)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "worth":
        with concurrent.futures.ProcessPoolExecutor(int(sys.argv[3])) as pool:
            got = np.array(list(pool.map(worth, range(int(sys.argv[2])), chunksize=50)))
        got = got[np.isfinite(got).all(axis=1)]
        for name, v in zip(("no reaction", "planted 20 ms", "real 20 ms", "planted on top of real"), got.T):
            print(f"{name}: {v.mean():+.4f} ± {v.std() / len(v) ** 0.5:.4f}")
        sys.exit()
    studies, n, workers = map(int, sys.argv[1:4])
    print(f"{studies} studies of each kind, {n} recordings with shots and a whale. Share of studies in %\n")
    print("| What happens | Verdict yes | no | undecided | Delay yes | no | Pause yes | no |\n| --- |" + " ---: |" * 7)
    with concurrent.futures.ProcessPoolExecutor(workers) as pool:
        for case in sys.argv[4:] or CASES:
            got = list(pool.map(study, [(case, i, n) for i in range(studies)]))
            verdict, delay, pause = (collections.Counter(g[k] for g in got) for k in range(3))
            share = [verdict["yes"], verdict["no"], studies - verdict["yes"] - verdict["no"], delay["yes"], delay["no"], pause["yes"], pause["no"]]
            print(f"| {case[0].upper()}{case[1:]} | " + " | ".join(f"{100 * v / studies:.0f}" for v in share) + " |", flush=True)
