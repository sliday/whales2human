"""Checks chosen AFTER the score of plan.md was known.

    python3 -I experiments/voice-or-mover/posthoc.py DIR
"""
import concurrent.futures
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).resolve().parent / "score.py")
S = importlib.util.module_from_spec(spec)
sys.modules["score"] = S
spec.loader.exec_module(S)
PICK = S.pick


def soon(T, first, recent, steps):
    """Does the caller give a move call within the next steps after this moment?"""
    i, t = T["i"], T["t"]
    out = np.zeros(len(t), bool)
    for k in range(1, steps + 1):
        e = np.minimum(t + k, T["m"] - 1)
        out |= recent[i, e] & ~recent[i, t]
    return out


def strict(T, first, recent, mirror):
    case, ctrl = PICK(T, first, recent, mirror)
    return case, ctrl if mirror else ctrl & ~soon(T, first, recent, S.W)


def run(data, voice, rng, pick=PICK, **kw):
    S.pick = pick
    fw, mi = S.compare(data, voice, **kw)[0], S.compare(data, voice, mirror=True, **kw)[0]
    S.pick = PICK
    return fw, mi, S.verdict(fw, mi, data, rng)


def line(name, r):
    print(f"{name:64s} {r['ratio']:5.2f} ({r['span'][0]:.2f} to {r['span'][1]:.2f}) p {r['p']:.3f} | mirror {r['mirror']:.2f} "
          f"p diff {r['p_diff']:.3f} | rest {r['ratio_rest']:.2f} p {r['p_rest']:.3f} | {r['says']}", flush=True)


def low(args):
    return study(args, True)


def study(args, only=False):
    """Every made-up call works from its own moment on, so silent moments just before a call are touched too."""
    data, rate, plant, during, tight, seed = args
    rng = np.random.default_rng(seed)
    voice = [S.invent(T, rate, "own", rng) for T in data]
    act = []
    for T, (first, recent) in zip(data, voice):
        y = (T["best"] >= S.COME).astype(float)
        base = y.mean()
        works = 2 * rng.integers(2, size=first.shape)
        luck = rng.random((T["n"], T["n"], T["m"]))        # one draw for each companion and call
        i, j, t = T["i"], T["j"], T["t"]
        for k in range(S.W):
            e = np.minimum(t + k, T["m"] - 1)
            hit = first[i, e] & (t + k < T["m"])
            p = (plant - 1) * base * works[i, e] * (1 - k / S.W) / (1 - base)
            y[hit & (luck[i, j, e] < p)] = 1
        act.append(y)
    S.pick = strict if tight else PICK
    if only:
        fw = S.compare(data, voice, during=during, act=act)[0]
        S.pick = PICK
        return S.ratio(fw)
    fw, mi = S.compare(data, voice, during=during, act=act)[0], S.compare(data, voice, mirror=True, during=during, act=act)[0]
    S.pick = PICK
    return S.verdict(fw, mi, data, rng)


def main():
    days = S.reader().load(sys.argv[1])
    data = [S.triples(d) for d in days]
    kinds = lambda k: [S.voices([(s, i) for s, i, ty in d["C"] if k & ty], T["n"], T["m"]) for d, T in zip(days, data)]
    voice = kinds({"mo"})
    rng = np.random.default_rng(7)

    print("1. Are the ten 'silent' moments really silent afterwards?")
    n = np.zeros(3)
    for T, (first, recent) in zip(data, voice):
        T["later"] = soon(T, first, recent, S.W).astype(float)
        T["later60"] = soon(T, first, recent, 6).astype(float)
    # the share is read off by using "calls later" as the act: with K nearest and no forecast, expected = share
    keep_curve = S.curve
    S.curve = lambda z: np.zeros((len(z), 1))
    for key, nm in (("later60", "60 s"), ("later", "120 s")):
        fw = S.compare(data, voice, act=[T[key] for T in data])[0]
        pa = S.compare(data, voice, during=False, act=[T[key] for T in data])[0]
        print(f"   share with a move call of the caller in the next {nm}: {fw[:, 3].mean():.1%}, "
              f"matched on movement before only: {pa[:, 3].mean():.1%}")
    S.curve = keep_curve

    print("\n2. The planned rule under other choices (move calls)")
    line("as planned", run(data, voice, rng)[2])
    line("silent for the whole window too", run(data, voice, rng, pick=strict)[2])
    line("movement before the call only", run(data, voice, rng, during=False)[2])
    line("movement before only, silent for the whole window", run(data, voice, rng, pick=strict, during=False)[2])
    for k in (3, 30):
        S.K = k
        line(f"{k} silent moments for each call", run(data, voice, rng)[2])
    S.K = 10
    for c in (5.0, 15.0, 20.0):
        S.COME = c
        line(f"{c:.0f} m towards the caller", run(data, voice, rng)[2])
    S.COME = 10.0
    w = S.WEIGHT.copy()
    S.WEIGHT = np.where(w > 1, 1.0, w)
    line("caller's movement counts once", run(data, voice, rng)[2])
    S.WEIGHT = np.where(w > 1, 4.0, w)
    line("caller's movement counts four times", run(data, voice, rng)[2])
    S.WEIGHT = w
    line("move or lead calls", run(data, kinds({"mo", "ld"}), rng)[2])
    fw, mi, _ = run(data, voice, rng)
    calls = np.unique(fw[:, :2], axis=0)
    came = np.array([fw[(fw[:, 0] == a) & (fw[:, 1] == b)][:, 2:4].sum(0) for a, b in calls])
    print(f"   calls after which at least one companion came: {(came[:, 0] > 0).sum()} of {len(calls)}")
    out = [S.ratio(fw[fw[:, 0] != d]) for d in range(len(data))]
    print(f"   leaving out any one date: {min(out):.2f} to {max(out):.2f}")

    print("\n3. What does a move call foretell about the caller itself? Movement before matched, 15 m within 120 s")
    own = []
    for T in data:
        a = np.nan_to_num(np.square(T["z"][:, 13]))
        own.append((a >= 15).astype(float))
    line("the caller is 15 m away after 120 s", run(data, voice, rng, during=False, act=own)[2])

    print("\n4. Alarm calls, a lead found among six other kinds")
    al = kinds({"al"})
    line("alarm, as planned for move calls", run(data, al, rng)[2])
    line("alarm, silent for the whole window too", run(data, al, rng, pick=strict)[2])
    others = [S.voices([(s, i) for s, i, ty in d["C"] if "al" in ty], T["n"], T["m"])[1] for d, T in zip(days, data)]
    alone = lambda T, f, r, m: (PICK(T, f, r, m)[0] & (S.design(T, r)[:, 9] == 0), PICK(T, f, r, m)[1])
    line("alarm, no other animal alarmed in the last 120 s", run(data, al, rng, pick=alone)[2])

    print("\n5. Power again, 100 studies a row: every made-up call works from its own moment, also on the silent moments before it")
    rate = S.own_rate(data, voice)
    with concurrent.futures.ProcessPoolExecutor(2) as ex:
        for during, tight, plant in ((True, False, 1.5), (True, False, 2.0), (True, True, 1.0), (True, True, 1.5), (True, True, 2.0),
                                     (False, False, 1.0), (False, False, 1.5)):
            r = list(ex.map(study, [(data, rate, plant, during, tight, 5000 + s) for s in range(100)], chunksize=10))
            say = [x["says"] for x in r]
            print(f"   {'before and during' if during else 'before only':18s} {'silent throughout' if tight else 'as planned':18s} "
                  f"planted {plant}: ratio {np.median([x['ratio'] for x in r]):.2f}, yes {say.count('yes')}%, no {say.count('no')}%", flush=True)

        print("\n6. How often would a planted link give a ratio as low as the one observed? 200 studies a row")
        for tight in (False, True):
            seen = run(data, voice, rng, pick=strict if tight else PICK)[2]["ratio"]
            for plant in (1.0, 1.25, 1.5, 1.75, 2.0):
                r = np.array(list(ex.map(low, [(data, rate, plant, True, tight, 9000 + s) for s in range(200)], chunksize=10)))
                print(f"   {'silent throughout' if tight else 'as planned':18s} observed {seen:.2f}, planted {plant:.2f}: "
                      f"middle {np.median(r):.2f}, as low in {(r <= seen).mean():.1%}", flush=True)


if __name__ == "__main__":
    main()
