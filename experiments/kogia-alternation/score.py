"""Do dwarf sperm whales take turns clicking? (plan.md)

python3 -I experiments/kogia-alternation/score.py DIR [--procs 8]
DIR is a copy of the released repository at 2cfb8ddf (data/ and results/). Standard library only.
"""
import argparse, collections, csv, datetime, glob, hashlib, math, multiprocessing as mp, os, random, sqlite3
import statistics as st, sys

TABLE = "3a8e89a12d141b1c86225a67d35a7e8e7d827e91fffd21288ac7b54e1f8dc542"
DRAWS = 500


def load(root):
    path = os.path.join(root, "results", "encounters_social_timing.csv")
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != TABLE:
        sys.exit("unexpected table")
    table = {r["recording_key"]: r for r in csv.DictReader(open(path)) if r["time_warning"] == "used_wav_duration"}
    out = {}
    for f in glob.glob(os.path.join(root, "data", "*.sqlite3")):
        key = "T%d" % int(os.path.basename(f)[1:-8])
        if key in table and os.path.getsize(f):
            q = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
            rows = q.execute("select UTC, bearing0 from Click_Detector_Clicks order by UTC").fetchall()
            t = [datetime.datetime.fromisoformat(a).timestamp() for a, _ in rows]
            r = table[key]
            out[key] = dict(clicks=[(x - t[0], math.degrees(b)) for x, (_, b) in zip(t, rows)], length=float(r["H2_duration_used_s"]),
                            rate=float(r["H2_obs_turns_per_s"]), p=float(r["H2_p"]))
    return out, sorted(set(table) - set(out))


def failed(b):
    return abs(abs(b) - 90) < 0.01


def tracks(clicks):
    """[(time, track)] by the paper's rule; tracks under five clicks dropped"""
    last, lab, size = {}, [], collections.Counter()
    for t, b in clicks:
        best = None
        for k, (u, c) in last.items():
            d = abs(b - c)
            d = 360 - d if d > 180 else d
            if t - u <= 5 and d <= 30 and (best is None or (d, k) < best):
                best = d, k
        k = best[1] if best else len(size)
        last[k] = t, b
        size[k] += 1
        lab.append(k)
        if len(last) > 60:
            last = {j: v for j, v in last.items() if t - v[0] <= 5}
    return [(t, k) for (t, _), k in zip(clicks, lab) if size[k] >= 5]


def turns(seq, detail=None):
    """entries in alternating runs of two tracks, runs of three and more"""
    total, run, pair = 0, [], None

    def close():
        nonlocal total
        if len(run) >= 3 and pair:
            total += len(run)
            if detail is not None:
                detail.append(list(run))

    for t, k in seq:
        if not run:
            run = [(t, k)]
        elif t - run[-1][0] > 3:
            close()
            run, pair = [(t, k)], None
        elif k == run[-1][1]:
            run[-1] = (t, k)
        else:
            q = frozenset((k, run[-1][1]))
            if pair is None or q == pair:
                pair = q
                run.append((t, k))
            else:
                close()
                run, pair = [run[-1], (t, k)], q
    close()
    return total


def p_value(seq, length, near, rng, draws=DRAWS):
    obs, ks, null = turns(seq), sorted({k for _, k in seq}), []
    if len(ks) < 2:
        return obs, 0.0, 1.0
    for _ in range(draws):
        if near:
            off = {k: rng.uniform(1, 5) * rng.choice((-1, 1)) for k in ks}
            s = sorted((t + off[k], k) for t, k in seq)
        else:
            off = {k: rng.uniform(0, length) for k in ks}
            s = sorted(((t + off[k]) % length, k) for t, k in seq)
        null.append(turns(s))
    return obs, st.fmean(null), sum(x >= obs for x in null) / draws


def one(args):
    key, r = args
    rng = random.Random(key)
    c = r["clicks"]
    clean = [x for x in c if not failed(x[1])]
    A, B = tracks(c), tracks(clean)
    out = dict(key=key, n=len(c), bad=1 - len(clean) / len(c), nt=len({k for _, k in A}), nc=len({k for _, k in B}), L=r["length"],
               rate=r["rate"], paper=r["p"])
    out["all whole"], out["all near"] = p_value(A, r["length"], False, rng), p_value(A, r["length"], True, rng)
    out["clean whole"], out["clean near"] = p_value(B, r["length"], False, rng), p_value(B, r["length"], True, rng)
    # turns with a failed bearing on one side
    where, runs = dict(zip([t for t, _ in c], [b for _, b in c])), []
    turns(A, runs)
    steps = [(a, b) for run in runs for a, b in zip(run, run[1:])]
    out["touch"] = sum(failed(where[a[0]]) or failed(where[b[0]]) for a, b in steps), len(steps)
    # bearings shuffled inside 10 s, click times kept
    null = []
    for _ in range(200):
        blocks = collections.defaultdict(list)
        for t, b in c:
            blocks[int(t // 10)].append(b)
        for v in blocks.values():
            rng.shuffle(v)
        null.append(turns(tracks([(t, blocks[int(t // 10)].pop()) for t, _ in c])))
    out["shuffled"] = out["all whole"][0], st.fmean(null), sum(x >= out["all whole"][0] for x in null) / 200
    return out


GAPS = []


def planted(args):
    seed, answer = args
    rng = random.Random(seed)

    def train():
        t, x = rng.uniform(0, 1), []
        while t < 200:
            x.append(t)
            t += rng.choice(GAPS)
        return x

    a = train()
    b = [t + rng.uniform(.05, .4) for t in a if rng.random() < .8] if answer else train()
    return p_value(sorted([(t, 0) for t in a] + [(t, 1) for t in b]), 200, True, rng, 200)[2] <= .05


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    data, missing = load(a.root)
    print(f"{len(data)} recordings, {len(missing)} with an empty database: {', '.join(missing)}")
    for r in data.values():
        by = collections.defaultdict(list)
        for t, k in tracks([x for x in r["clicks"] if not failed(x[1])]):
            by[k].append(t)
        GAPS.extend(v - u for x in by.values() for u, v in zip(x, x[1:]) if v > u)
    with mp.get_context("fork").Pool(a.procs) as pool:
        res = pool.map(one, sorted(data.items(), key=lambda kv: -len(kv[1]["clicks"])), 1)
        hit, false = (st.fmean(pool.map(planted, [(f"{x}{i}", x) for i in range(200)], 4)) for x in (True, False))
    res.sort(key=lambda r: int(r["key"][1:]))
    bad = [r["key"] for r in res if abs(r["all whole"][0] / r["L"] - r["rate"]) > .01 * r["rate"] or (r["all whole"][2] <= .05) != (r["paper"] <= .05)]
    print("gate:", "PASSED" if not bad else "FAILED for " + ", ".join(bad))
    print("recording | failed bearings | tracks, clean tracks | turns observed / chance (p): all clicks whole shift, near shift; clean clicks whole shift, near shift")
    f = lambda x: f"{x[0]}/{x[1]:.0f} ({x[2]:.3f})"
    for r in res:
        print(f"{r['key']:5s} {r['bad']:.0%} | {r['nt']}, {r['nc']} | " + ", ".join(f(r[k]) for k in ("all whole", "all near", "clean whole", "clean near")))
    n, share = len(res), {}
    for k in ("all whole", "all near", "clean whole", "clean near"):
        share[k] = sum(r[k][2] <= .05 for r in res)
        print(f"{k}: p <= .05 in {share[k]} of {n}; turns {sum(r[k][0] for r in res)} against {sum(r[k][1] for r in res):.0f}")
    print(f"steps between tracks with a failed bearing on one side: {sum(r['touch'][0] for r in res) / sum(r['touch'][1] for r in res):.1%}")
    print(f"bearings shuffled inside 10 s: turns {sum(r['shuffled'][0] for r in res)} against {sum(r['shuffled'][1] for r in res):.0f} shuffled; "
          f"real labels give more (p <= .05) in {sum(r['shuffled'][2] <= .05 for r in res)}, fewer (p >= .95) in {sum(r['shuffled'][2] >= .95 for r in res)} of {n}")
    print(f"planted answers found by the near shift in {hit:.0%}, whales that ignore each other in {false:.0%}")
    if bad:
        print("VERDICT: none, the gate failed")
        return
    print("VERDICT 1:", "the published result rests on failed bearings" if share["clean whole"] < n / 2 else "the published result survives without failed bearings")
    v = "turns beyond shared activity" if share["clean near"] >= n / 2 else "not shown" if share["clean near"] < n / 4 else "undecided"
    if v == "not shown" and (hit < .8 or false > .1):
        v = "undecided, the near shift is not sensitive enough"
    print("VERDICT 2:", v)


if __name__ == "__main__":
    main()
