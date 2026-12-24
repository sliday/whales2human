"""Does the tempo closeness of two voices end near 15 s, or go on across the exchange?

Rules and constants are in plan.md, "Second question". Needs NumPy and score.py beside this file.

    python3 -I scale.py controls S19A.csv        # made worlds only, no real step
    python3 -I scale.py score S19A.csv S01.csv   # the real steps and the decision
    python3 -I scale.py posthoc S19A.csv         # readings chosen after the score
"""

from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(
    0, str(Path(__file__).parent)
)  # -I leaves the script folder off the path
from score import (
    DRAWS,
    SEED,
    TARGET,
    WORLD_DRAWS,
    WORLDS,
    Arm,
    Corpus,
    coefficients,
    read,
    test,
)

NEAR_S, MID_S = 15.0, 45.0
STEPS = ("short", "long")
LINE_MEAN_LONG = 0.0764  # mean long step of the LINE worlds, from scale-controls.txt
WORLD_TAU = {"SHORT": 10.0, "SLOW": 60.0}
# shared series sizes tried when setting the size of a world; LINE is a slope per second
SIZES = {
    "SHORT": (0, 0.05, 0.1, 0.15, 0.2, 0.3),
    "SLOW": (0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5),
    "LINE": (0, 0.001, 0.002, 0.004, 0.006, 0.01, 0.02),
}


def band_arms(
    corpus: Corpus, base: str, near_min: float = 0.0, same_type: bool = False
) -> list[Arm]:
    """The short and long step of one arm, on units that have a partner coda in every band."""
    parts = {s: ([], [], [], []) for s in (*STEPS, "near", "middle", "far")}
    for p in corpus.pairs:
        lag, mask = np.abs(p["dt"]), p[base]
        if same_type:
            kind = np.array([corpus.rows[i]["type"] for i in p["idx"]])
            mask = mask & (kind[:, None] == kind[None, :]) & (kind[:, None] != "")
        bands = [
            mask & (lag > near_min) & (lag <= NEAR_S),
            mask & (lag > NEAR_S) & (lag <= MID_S),
            mask & (lag > MID_S),
        ]
        for w in range(p["nlab"]):
            cols = p["lab"] == w
            ok = np.all([b[:, cols].any(1) for b in bands], axis=0)
            for b in bands:
                b[np.ix_(~ok, cols)] = False
        tables = {
            "short": coefficients(bands[0], bands[1], p["lab"]),
            "long": coefficients(bands[1], bands[2], p["lab"]),
            **{
                name: level(b, p["lab"])
                for name, b in zip(("near", "middle", "far"), bands, strict=True)
            },
        }
        for name, (c, ok, _n) in tables.items():
            i, j = np.nonzero(c)
            for store, part in zip(
                parts[name],
                (p["idx"][i], p["idx"][j], c[i, j], p["idx"][ok]),
                strict=True,
            ):
                store.append(part)
    return [
        Arm(corpus, name, *map(np.concatenate, parts[name]), 0)
        for name in (*STEPS, "near", "middle", "far")
    ]


def level(band: np.ndarray, lab: np.ndarray) -> tuple[np.ndarray, np.ndarray, int]:
    """Weights that give the mean distance to each voice's codas in one band."""
    n = len(lab)
    c, voices = np.zeros((n, n)), np.zeros(n)
    for w in range(int(lab.max()) + 1):
        cols = lab == w
        count = band[:, cols].sum(1)
        ok = count > 0
        if ok.any():
            pick = np.ix_(ok, cols)
            c[pick] += band[pick] / count[ok, None]
            voices += ok
    ok = voices > 0
    c[ok] /= voices[ok, None]
    return c, ok, 0


def type_z(corpus: Corpus) -> np.ndarray:
    """Tempo counted within the coda type listed in the table."""
    by_type = defaultdict(list)
    for r in corpus.rows:
        by_type[r["type"]].append(r["tempo"])
    return np.array([r["tempo"] - np.mean(by_type[r["type"]]) for r in corpus.rows])


def worlds(corpus: Corpus, rng: np.random.Generator):
    """Return world(name, size): rotated tempos plus one shared series per exchange."""
    times = [np.array([corpus.rows[i]["t"] for i in idx]) for idx in corpus.ex]
    chol = {
        name: [
            np.linalg.cholesky(
                np.exp(-np.abs(t[:, None] - t[None, :]) / tau) + 1e-9 * np.eye(len(t))
            )
            for t in times
        ]
        for name, tau in WORLD_TAU.items()
    }

    def world(name: str, size: float) -> np.ndarray:
        z = corpus.rotate(rng)
        if name == "NONE" or not size:
            return z
        for k, (idx, t) in enumerate(zip(corpus.ex, times, strict=True)):
            if name == "LINE":
                z[idx] += size * rng.standard_normal() * (t - (t.min() + t.max()) / 2)
            else:
                z[idx] += size * (chol[name][k] @ rng.standard_normal(len(idx)))
        return z

    return world


def controls(s19a: str) -> None:
    corpus = Corpus(read(s19a, "S19A"))
    rng = np.random.default_rng(SEED)
    first = corpus.arm("ALL")
    every = band_arms(corpus, "OVERLAP")
    arms = every[:2]
    world = worlds(corpus, rng)
    # self-check on made data: the two steps must add up to D(far) - D(near)
    made = world("NONE", 0)
    short, long, near, _middle, far = (a.value(made) for a in every)
    assert abs(short + long - (far - near)) < 1e-9, "steps do not add up to the levels"
    print(
        f"S19A kept codas {len(corpus.rows)}. OVERLAP units with a partner in every band: "
        f"days that count {int(arms[0].counts.sum())}, codas {int(arms[0].codas[arms[0].counts].sum())}"
    )
    base = float(np.mean([first.value(world("NONE", 0)) for _ in range(30)]))
    rows = {}
    for name in ("SHORT", "SLOW", "LINE", "NONE"):
        size = 0.0
        if name != "NONE":
            rise = [
                float(np.mean([first.value(world(name, s)) for _ in range(30)])) - base
                if s
                else 0.0
                for s in SIZES[name]
            ]
            size = float(np.interp(TARGET, rise, SIZES[name]))
            print(
                f"\n{name}: size {size:.4f} raises the first part's ALL step by {TARGET} "
                f"(rise by size: {', '.join(f'{s}: {r:+.4f}' for s, r in zip(SIZES[name], rise, strict=True))})"
            )
        res = [
            test(corpus, arms, world(name, size), rng, WORLD_DRAWS)
            for _ in range(WORLDS)
        ]
        rows[name] = {
            s: (
                float(np.mean([r[s]["value"] for r in res])),
                100 * sum(r[s]["pass"] for r in res) / WORLDS,
            )
            for s in STEPS
        }
    print(f"\nMade worlds, {WORLDS} each, OVERLAP")
    print("   world   short step  passes   long step  passes")
    for name, r in rows.items():
        print(
            f"   {name:6s}   {r['short'][0]:+.4f}    {r['short'][1]:3.0f}%     "
            f"{r['long'][0]:+.4f}    {r['long'][1]:3.0f}%"
        )
    ok = rows["LINE"]["long"][1] >= 80 and rows["SHORT"]["long"][1] <= 10
    print(
        f"\nThe long step passes in {rows['LINE']['long'][1]:.0f}% of LINE worlds (needs at least 80) "
        f"and in {rows['SHORT']['long'][1]:.0f}% of SHORT worlds (needs at most 10)."
    )
    print(
        "THE TEST CAN BE READ"
        if ok
        else "THE TEST CANNOT BE READ: this table cannot separate the two readings"
    )
    print(f"Mean long step in LINE worlds: {rows['LINE']['long'][0]:+.4f}")


def report(
    corpus: Corpus,
    z: np.ndarray,
    rng: np.random.Generator,
    title: str,
    base: str,
    near_min: float = 0.0,
    same_type: bool = False,
) -> dict:
    arms = band_arms(corpus, base, near_min, same_type)
    res = test(corpus, arms, z, rng, DRAWS)
    a = arms[0]
    print(
        f"\n   {title}: days {int(a.counts.sum())}, codas {int(a.codas[a.counts].sum())}"
    )
    print(
        "      step     value    95% interval        p      rotated  days>0  one day out"
    )
    for arm in arms:
        o, v = res[arm.name], arm.by_day(z)[arm.counts]
        out = [(v.sum() - x) / (len(v) - 1) for x in v] if len(v) > 1 else [np.nan]
        if arm.name in STEPS:
            print(
                f"      {arm.name:6s}  {o['value']:+.4f}  [{o['lo']:+.4f}, {o['hi']:+.4f}]  {o['p']:.4f}  "
                f"{o['null']:+.4f}  {int((v > 0).sum()):2d}/{len(v):<2d}   [{min(out):+.4f}, {max(out):+.4f}]"
            )
        else:
            print(
                f"      D({arm.name}) {o['value']:.4f}, rotated {o['null']:.4f}", end=""
            )
    print()
    res["by_day"] = {
        corpus.days[k]: (
            *(float(arm.by_day(z)[k]) for arm in arms[:2]),
            int(a.codas[k]),
        )
        for k in np.nonzero(a.codas)[0]
    }
    return res


def decide(res: dict) -> str:
    short, long = res["short"], res["long"]
    if long["pass"]:
        return "BOTH SCALES" if short["pass"] else "DRIFT ACROSS THE EXCHANGE"
    if (
        short["pass"]
        and long["value"] <= LINE_MEAN_LONG / 3
        and long["hi"] < LINE_MEAN_LONG
    ):
        return "SHORT RANGE"
    return "UNDECIDED"


def score(s19a: str, s01: str) -> None:
    rng = np.random.default_rng(SEED)
    corpus = Corpus(read(s19a, "S19A"))
    print(
        f"S19A: kept codas {len(corpus.rows)}. Bands: near to {NEAR_S:g} s, middle to {MID_S:g} s, far beyond. "
        "short = D(middle) - D(near), long = D(far) - D(middle)"
    )
    main = report(
        corpus, corpus.z, rng, "OVERLAP, class of the plan (decides)", "OVERLAP"
    )
    print("\n   Steps by day (codas), short / long")
    for day, (s, lg, n) in main["by_day"].items():
        print(f"      {day}: {s:+.4f}  {lg:+.4f}  ({n:4d})")
    print(f"\nDECISION (S19A, OVERLAP): {decide(main)}")
    print("\nReported, not deciding:")
    report(corpus, corpus.z, rng, "ALL, class of the plan", "ALL")
    zt = type_z(corpus)
    report(corpus, zt, rng, "OVERLAP, tempo within the listed coda type", "OVERLAP")
    report(
        corpus,
        zt,
        rng,
        "OVERLAP, listed coda type, pairs of the same type only",
        "OVERLAP",
        same_type=True,
    )
    report(
        corpus,
        corpus.z,
        rng,
        "OVERLAP, class of the plan, without pairs under 1 s apart",
        "OVERLAP",
        near_min=1.0,
    )
    s1 = Corpus(read(s01, "S01"))
    report(s1, s1.z, rng, "S01 (same recordings, other table), OVERLAP", "OVERLAP")


WORLD_SIZE = {
    "SHORT": 0.2147,
    "SLOW": 0.2550,
    "LINE": 0.0047,
    "NONE": 0.0,
}  # from scale-controls.txt
BIG = ("sw061", "sw078", "sw085", "sw090")  # the four dates with the most scored codas


def readings(corpus: Corpus, arm: Arm, z: np.ndarray) -> dict[str, float]:
    """One step read four ways: dates equal, codas equal, the four big dates, the other dates."""
    d, n = arm.by_day(z), arm.codas * arm.counts
    big = np.array([day in BIG for day in corpus.days]) & arm.counts
    rest = ~big & arm.counts
    return {
        "dates equal": float(d[arm.counts].mean()),
        "codas equal": float((d * n).sum() / n.sum()),
        "four big dates": float((d * n)[big].sum() / n[big].sum()),
        "other dates": float((d * n)[rest].sum() / n[rest].sum()),
    }


def posthoc(s19a: str) -> None:
    """Chosen after the score: does the verdict depend on how dates are weighted?"""
    rng = np.random.default_rng(SEED)
    corpus = Corpus(read(s19a, "S19A"))
    zt = type_z(corpus)
    print(
        "After the score. S19A, OVERLAP. p from 1,999 rotations, one-sided; range from 1,999 draws of whole dates."
    )
    for title, z in (("class of the plan", corpus.z), ("listed coda type", zt)):
        short, long = band_arms(corpus, "OVERLAP")[:2]
        real = {a.name: readings(corpus, a, z) for a in (short, long)}
        ge = {a.name: dict.fromkeys(real[a.name], 0) for a in (short, long)}
        for _ in range(DRAWS):
            zr = corpus.rotate(rng, z)
            for a in (short, long):
                for k, v in readings(corpus, a, zr).items():
                    ge[a.name][k] += v >= real[a.name][k] - 1e-12
        days = np.nonzero(short.counts)[0]
        ds, dl, n = short.by_day(z), long.by_day(z), short.codas
        pick = days[rng.integers(0, len(days), (DRAWS, len(days)))]
        ws, wl = (
            (ds * n)[pick].sum(1) / n[pick].sum(1),
            (dl * n)[pick].sum(1) / n[pick].sum(1),
        )
        ratio = dl[pick].mean(1) / ds[pick].mean(1)
        print(f"\n   Tempo within the {title}")
        print(
            "      reading          codas   short step   p        long step    p        long / short"
        )
        big = np.array([day in BIG for day in corpus.days]) & short.counts
        count = {
            "dates equal": int(n[short.counts].sum()),
            "codas equal": int(n[short.counts].sum()),
            "four big dates": int(n[big].sum()),
            "other dates": int(n[~big & short.counts].sum()),
        }
        for k in real["short"]:
            s_, l_ = real["short"][k], real["long"][k]
            print(
                f"      {k:15s} {count[k]:6d}   {s_:+.4f}     {(1 + ge['short'][k]) / (DRAWS + 1):.4f}   "
                f"{l_:+.4f}     {(1 + ge['long'][k]) / (DRAWS + 1):.4f}   {l_ / s_:5.2f}"
            )
        print(
            f"      codas equal, 95% range: short [{np.quantile(ws, 0.025):+.4f}, {np.quantile(ws, 0.975):+.4f}], "
            f"long [{np.quantile(wl, 0.025):+.4f}, {np.quantile(wl, 0.975):+.4f}]"
        )
        print(
            f"      dates equal, long / short, 95% range: [{np.quantile(ratio, 0.025):.2f}, {np.quantile(ratio, 0.975):.2f}]"
        )
    world = worlds(corpus, rng)
    short, long = band_arms(corpus, "OVERLAP")[:2]
    print(
        f"\n   The same readings in the made worlds of the plan (class of the plan, mean of {WORLDS} worlds)"
    )
    print("      world   reading          short step   long step   long / short")
    for name, size in WORLD_SIZE.items():
        total = {a.name: defaultdict(float) for a in (short, long)}
        for _ in range(WORLDS):
            zw = world(name, size)
            for a in (short, long):
                for k, v in readings(corpus, a, zw).items():
                    total[a.name][k] += v / WORLDS
        for k in total["short"]:
            s_, l_ = total["short"][k], total["long"][k]
            ratio_text = f"{l_ / s_:5.2f}" if name != "NONE" else "    -"
            print(
                f"      {name:6s}  {k:15s}  {s_:+.4f}      {l_:+.4f}     {ratio_text}"
            )


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "controls":
        controls(sys.argv[2])
    elif len(sys.argv) == 4 and sys.argv[1] == "score":
        score(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 3 and sys.argv[1] == "posthoc":
        posthoc(sys.argv[2])
    else:
        sys.exit(__doc__)
