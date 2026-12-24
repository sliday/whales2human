"""How much entropy does the order of calls take away, and is it more than repeats? See plan.md.

Usage: python3 -I experiments/call-entropy/score.py S02.csv S19A.csv --count | --planted | --real
Needs NumPy, pandas and SciPy. Runs on up to eight processes.
"""
import math
import random
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.cluster.vq import kmeans2

BLOCK, LEAST = 10, 20


SEED = next((int(a[7:]) for a in sys.argv if a.startswith("--seed=")), 1)
MONTHS = {"מרץ": "03", "אפר": "04", "מאי": "05"}  # S19A spells some dates twice, 31-03-2015 and 31-מרץ-2015


def day_of(text):
    d, m, y = str(text).replace("/", "-").split("-")
    return f"{y}-{int(next((v for k, v in MONTHS.items() if m.startswith(k)), m)):02d}-{int(d):02d}"


def types(gaps, per=6):
    """A letter for each call: click count, then up to `per` groups of calls with like gaps, all calls pooled."""
    n = np.array([len(g) for g in gaps])
    out = np.empty(len(n), object)
    for k in np.unique(n):
        i = np.flatnonzero(n == k)
        c = min(per, max(1, len(i) // 40))
        x = np.log(np.array([gaps[j] for j in i]))
        lab = kmeans2(x, c, minit="++", seed=SEED)[1] if c > 1 else np.zeros(len(i), int)
        for a, b in zip(i, lab):
            out[a] = (k, int(b))
    code = {t: chr(200 + j) for j, t in enumerate(sorted(set(out)))}
    return [code[t] for t in out]


def gaps_of(frame):
    col = [c for c in frame.columns if c.startswith("ICI") and c[3:].isdigit()]
    g = np.nan_to_num(frame[col].to_numpy(float))
    return [r[r > 0] for r in g]


def pacific(path):
    d = pd.read_csv(path, low_memory=False)
    d = d[(d.date.astype(str).str.len() == 10) & d.clan_name.notna()].reset_index(drop=True)
    g = gaps_of(d)
    keep = [len(x) >= 2 for x in g]
    d, g = d[keep].copy(), [x for x in g if len(x) >= 2]
    d["t"] = types(g)
    text = d.coda_number.astype(str)
    d["k"], d["pre"] = pd.to_numeric(text.str.extract(r"(\d+)$")[0]), text.str.replace(r"\d+$", "", regex=True)
    out = {}
    for (clan, *_), q in d.sort_values("k", kind="stable").groupby(["clan_name", "date", "grpvar", "pre"], dropna=False):
        if len(q) >= LEAST:
            out.setdefault(clan, []).append("".join(q.t))
    return out


def callers(path):
    """Dominica: one tag a day, the calls of each caller apart."""
    d = pd.read_csv(path, low_memory=False)
    d = d[d.Tag != "sw133b"].copy()
    d["Date"] = d.Date.map(day_of)
    n = d.groupby(["Date", "Tag"]).size()
    d = d[[n[a, b] == n[a].max() for a, b in zip(d.Date, d.Tag)]].reset_index(drop=True)
    g = gaps_of(d)
    keep = [len(x) >= 2 for x in g]
    d, g = d[keep].copy(), [x for x in g if len(x) >= 2]
    d["t"] = types(g)
    return {"Dominica, by caller": ["".join(q.t) for _, q in d.sort_values("TsTo").groupby(["Date", "Whale"]) if len(q) >= LEAST]}


def entropy(parts):
    """Bits a call from the lengths of the shortest strings not seen before (Lempel and Ziv; Kontoyiannis)."""
    s = "".join(p + chr(5000 + j) for j, p in enumerate(parts))
    total, n, size = 0., 0, 1
    for i in range(1, len(s)):
        size = max(1, size - 1)
        while i + size <= len(s) and s.find(s[i:i + size], 0, i + size - 1) != -1:
            size += 1
        if ord(s[i]) < 5000:
            total += size / math.log2(i + 1)
            n += 1
    return n / total


def collapse(p):
    return "".join(a for a, b in zip(p, " " + p) if a != b)


def mix(p, rng, block=BLOCK):
    """Calls shuffled inside blocks of `block`, or in the whole day with block=None."""
    b = block or len(p)
    return "".join("".join(rng.sample(p[i:i + b], len(p[i:i + b]))) for i in range(0, len(p), b))


def mix_no_repeats(p, rng):
    """Swaps inside blocks of ten that never put two like calls side by side."""
    s, n = list(p), len(p)
    for _ in range(12 * n):
        i = rng.randrange(n)
        b = i // BLOCK * BLOCK
        j = rng.randrange(b, min(n, b + BLOCK))
        if s[i] == s[j]:
            continue
        s[i], s[j] = s[j], s[i]
        if any(0 <= k < n - 1 and s[k] == s[k + 1] for k in (i - 1, i, j - 1, j)):
            s[i], s[j] = s[j], s[i]
    return "".join(s)


def direction(parts, n=5000):
    """Does the record differ from itself read backward? Statistic, share of random turns that reach it."""
    flat = [collapse(p) for p in parts]
    pair = {}
    for j, p in enumerate(flat):
        for a, b in zip(p, p[1:]):
            row = pair.setdefault((min(a, b), max(a, b)), np.zeros(len(flat)))
            row[j] += 1 if a < b else -1
    size = {k: 0 for k in pair}
    for p in flat:
        for a, b in zip(p, p[1:]):
            size[min(a, b), max(a, b)] += 1
    m, w = np.array(list(pair.values())), np.array([size[k] for k in pair])
    stat = lambda s: ((m @ s) ** 2 / w[:, None]).sum(0)
    rng = np.random.default_rng(5)
    real, null = stat(np.ones((len(flat), 1)))[0], stat(rng.choice([-1, 1], (len(flat), n)))
    return real, null.mean(), (1 + (null >= real).sum()) / (1 + n)


def one(job):
    name, parts, mode, seed = job
    rng = random.Random(seed)
    flat = [c for c in map(collapse, parts) if len(c) >= 8]
    if mode == "real":
        reps = 200
        h = [entropy(parts), np.mean([entropy([mix(p, rng) for p in parts]) for _ in range(20)]), np.mean([entropy([mix(p, rng, None) for p in parts]) for _ in range(20)])]
        return name, h, entropy(flat), [entropy([mix_no_repeats(p, rng) for p in flat]) for _ in range(reps)], sum(map(len, flat))
    q = mode
    base = [mix_no_repeats(p, rng) for p in flat]
    top = [a for a, _ in sorted(((a, sum(p.count(a) for p in base)) for a in set("".join(base))), key=lambda z: -z[1])[:12]]
    rule = dict(zip(top, top[1:] + top[:1]))  # each common call asks for one other call
    got = []
    for p in base:
        s = list(p)
        for i in range(1, len(s)):
            if rng.random() < q and s[i - 1] in rule and (i + 1 == len(s) or s[i + 1] != rule[s[i - 1]]):
                s[i] = rule[s[i - 1]]
        got.append(collapse("".join(s)))
    null = [entropy([mix_no_repeats(p, rng) for p in got]) for _ in range(20)]
    return name, q, np.mean(null) - entropy(got), np.std(null, ddof=1)


if __name__ == "__main__":
    data = {**pacific(sys.argv[1]), **callers(sys.argv[2])}
    if "--count" in sys.argv:
        for k, v in data.items():
            f = [collapse(p) for p in v]
            print(f"{k}: {len(v)} sequences, {sum(map(len, v))} calls, {len(set(''.join(v)))} types, {sum(len(x) for x in f if len(x) >= 8)} calls after repeats are taken out")
    with Pool(8) as pool:
        if "--planted" in sys.argv:
            jobs = [(k, v, q, 100 * r + i) for q in (0, .03, .06, .12) for r in range(6) for i, (k, v) in enumerate(data.items())]
            res = pool.map(one, jobs, 1)
            for q in (0, .03, .06, .12):
                z = np.array([[x[2] / x[3] for x in res[a:a + 8]] for a in range(0, len(res), 8) if res[a][1] == q])
                g = np.array([[x[2] for x in res[a:a + 8]] for a in range(0, len(res), 8) if res[a][1] == q])
                print(f"one call in {'none' if not q else round(1 / q)} follows a rule: Pacific z {(z[:, :7].sum(1) / math.sqrt(7)).round(1)}, {g[:, :7].mean():.3f} bits; Dominica z {z[:, 7].round(1)}, {g[:, 7].mean():.3f} bits")
        if "--real" in sys.argv:
            res = pool.map(one, [(k, v, "real", 7 + i) for i, (k, v) in enumerate(data.items())], 1)
            for name, (o, near, day), c, null, n in res:
                print(f"{name}: {day:.2f} bits a call without order, {near:.2f} with the order of tens only, {o:.2f} in true order; order takes {day - o:.2f} ({100 * (day - o) / day:.0f}%)")
                print(f"    repeats out ({n} calls): {np.mean(null):.3f} shuffled, {c:.3f} true, difference {np.mean(null) - c:+.3f}, p {(1 + sum(x <= c for x in null)) / (1 + len(null)):.4f}")
            sea = [r for r in res if "Dominica" not in r[0]]
            real, null = np.mean([r[2] for r in sea]), np.mean([r[3] for r in sea], 0)
            print(f"1. seven Pacific clans: {null.mean() - real:+.4f} bits a call beyond repeats, p {(1 + (null <= real).sum()) / (1 + len(null)):.4f}, z {(null.mean() - real) / null.std():.1f}")
            d = np.array([[h[2], h[2] - h[0]] for _, h, *_ in sea])
            print(f"spread among clans: entropy {100 * d[:, 0].std() / d[:, 0].mean():.0f}%, order information {100 * d[:, 1].std() / d[:, 1].mean():.0f}%")
            for k, v in data.items():
                r, m, p = direction(v)
                print(f"   forward against backward, {k}: {r:.0f}, by chance {m:.0f}, p {p:.4f}")
            r, m, p = direction([x for k, v in data.items() if "Dominica" not in k for x in v])
            print(f"2. forward against backward, seven Pacific clans: {r:.0f}, by chance {m:.0f}, p {p:.4f}")
