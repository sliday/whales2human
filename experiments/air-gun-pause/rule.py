"""How often does the rule say yes or no? Studies with real whales of the development stations and the shots of other recordings.

  python3 rule.py many TABLES OUT STUDIES K N       many quick studies: reactions are planted in the click times that were found
  python3 rule.py count MANY                        how often the rule said what in them
  python3 rule.py full TABLES OUT K N               one study for each of three truths with the complete search, part K of N
  python3 rule.py judge FULL                        what the rule says in them

No whale here can have reacted to the shots it gets, because they come from another day. A reaction is planted or not.
"""

import collections
import concurrent.futures
import json
import sys

import numpy as np

import air_gun_pause as g

FOUND, KEPT = 0.3, 0.8  # share of planted pauses the complete search finds again, and what is left of a delay, see development.txt
EARS, DEAF = 5, 2  # how often a study uses each whale that was recorded with shots, and each one without: about the size of the test
# What the whales do: s by which the next click and all later ones are late, share of shots with a pause, share of the whales that react, and what else.
# "clock": they follow a clock of their own instead of the shots. It wanders by a tenth of its pace at every beat.
# "turns": every other minute another whale is followed, which the shots reach at another moment.
TRUTH = {
    "nothing": (0.0, 0.0, 1.0, ""),
    "4 ms later after every shot": (0.004, 0.0, 1.0, ""),
    "8 ms later": (0.008, 0.0, 1.0, ""),
    "16 ms later": (0.016, 0.0, 1.0, ""),
    "8 ms sooner": (-0.008, 0.0, 1.0, ""),
    "8 ms later, two whales take turns": (0.008, 0.0, 1.0, "turns"),
    "a pause after 1 shot in 40": (0.0, 0.025, 1.0, ""),
    "a pause after 1 shot in 20": (0.0, 0.05, 1.0, ""),
    "a pause after 1 shot in 10": (0.0, 0.1, 1.0, ""),
    "a pause after 1 shot in 20, two whales take turns": (0.0, 0.05, 1.0, "turns"),
    "one whale in ten pauses after 1 shot in 6": (0.0, 1 / 6, 0.1, ""),
    "a rhythm of their own every 8 to 14 s": (0.03, 0.1, 1.0, "clock 8 to 14 s"),
    "a rhythm of their own at the pace of the shots": (0.03, 0.1, 1.0, "clock like the shots"),
}


def with_shots_of(r, rng, *not_of):
    """The whale of this recording with the shots of another day, and the week of those shots."""
    while True:
        s = SHOTS[rng.integers(len(SHOTS))]
        if s["day"] not in (r["day"], *not_of):
            return r | {"shots": s["shots"], "numbers": s["numbers"], "leak": 0.0, "from": g.week(s)}


def quick(r, delay, share, rng, how=""):
    """A reaction in the click times that were found, as much of it as the complete search would find again."""
    shots, numbers = np.array(r["shots"]), np.array(r["numbers"])
    arrive = [g.arrivals(shots, numbers, rng) for _ in range(2 if how == "turns" else 1)]
    if how.startswith("clock"):
        pace = rng.uniform(0.97, 1.03) * np.median(np.diff(shots) / np.diff(numbers)) if how == "clock like the shots" else rng.uniform(8, 14)
        arrive = [np.cumsum(pace * np.maximum(1 + 0.1 * rng.standard_normal(120), 0.3)) - pace * rng.random()]
    seed, out = int(rng.integers(2**31)), []
    for i, p in enumerate(r["pieces"]):
        if p:
            tc, at = np.array(p["tc"]), arrive[i % len(arrive)]
            p = {"tc": g.late(tc, at, delay * KEPT)[~g.silent(tc, at, share * FOUND, seed)]}
        out.append(p)
    return r | {"pieces": out}


def study(job):
    name, seed = job
    delay, share, some, how = TRUTH[name]
    rng = np.random.default_rng([g.a.SEED, seed, g.number(name)])
    rows = []
    for whale in WHALES * EARS:
        r = with_shots_of(whale, rng)
        if rng.random() < some:
            r = quick(r, delay, share, rng, how)
        out = [[g.score(r)]] + [[g.score(quick(r, d, p, rng)) for _ in range(g.TIMES)] for d, p in g.REACTIONS[1:]]
        rows.append({"station": r["station"], "weeks": [g.week(r)], "scores": out})
    for whale in DONORS * DEAF:
        r = with_shots_of(whale, rng)
        out = [[g.score(quick(r, d, p, rng) if d or p else r)] for d, p in g.REACTIONS]
        rows.append({"station": r["station"], "weeks": [r["from"], g.week(r)], "scores": out})
    said = []
    return name, g.verdict(rows, said.append), said


def full(job):
    name, r = job
    delay, share, *_ = TRUTH[name]
    return {"truth": name} | g.heard(g.plant(r, delay, share, 99) if delay or share else r)


def load(folder, peaks=False):
    global WHALES, DONORS, SHOTS
    rows = [r if peaks else {k: v for k, v in r.items() if k != "peaks"} for r in g.lines(folder) if "short" not in r]
    SHOTS = [{k: r[k] for k in ("station", "day", "shots", "numbers")} for r in rows if g.has_shots(r)]
    WHALES = [r for r in rows if g.takes_part(r)]
    DONORS = [r for r in rows if g.is_donor(r)]
    return rows


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "many" and len(rest) == 5:
        load(rest[0])
        jobs = [(n, k) for n in TRUTH for k in range(int(rest[2]))][int(rest[3]) :: int(rest[4])]
        with open(rest[1], "a") as f, concurrent.futures.ProcessPoolExecutor(4, initializer=load, initargs=(rest[0],)) as pool:
            f.writelines(json.dumps({"does": name, "text": text} | v) + "\n" for name, v, text in pool.map(study, jobs))
    elif step == "count" and len(rest) == 1:
        said = collections.defaultdict(collections.Counter)
        for r in g.lines(rest[0]):
            for q in ("delay", "pause", "verdict") if "does" in r else ():
                said[r["does"]][q, r[q].split(",")[0]] += 1
        for name in filter(said.get, TRUTH):
            n = sum(said[name].values()) / 3
            print(f"{name} ({n:.0f} studies): " + ", ".join(f"{q} {v} {c / n:.1%}" for (q, v), c in sorted(said[name].items())))
    elif step == "full" and len(rest) == 4:
        rows, k, n = load(rest[0], True), int(rest[2]), int(rest[3])
        jobs = []
        for draw in range(2):  # every whale with two trains of shots
            for r in WHALES:
                r = with_shots_of(r | {"file": f"{r['file']} {draw}"}, np.random.default_rng([g.a.SEED, draw, g.number(r["file"])]))
                jobs += [(f"{name} {r['file']}", (name, r)) for name in ("nothing", "8 ms later", "a pause after 1 shot in 20")]
        g.each(full, jobs[k::n], rest[1])
        # every recording with shots and no whale three times, with other whales
        g.each(g.deaf, [(f"{draw} {s['file']}", (s, d, draw)) for draw in range(3) for s, d in g.pairs(rows, draw)][k::n], rest[1])
    elif step == "judge" and len(rest) == 1:
        rows = [r for r in g.lines(rest[0]) if "scores" in r]
        for name in dict.fromkeys(r["truth"] for r in rows if "truth" in r):
            print(f"\nWhat the whales do: {name}")
            g.verdict([r for r in rows if r.get("truth", name) == name and r["leak"] <= g.LEAK])
    else:
        sys.exit(__doc__)
