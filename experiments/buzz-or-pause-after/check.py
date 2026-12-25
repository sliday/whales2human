"""Independent plain-Python checker for buzz-or-pause-after (zero imports from score.py).

Usage:
  python3 -IB experiments/buzz-or-pause-after/check.py /path/to/clall.txt
"""
import bisect
import math
import pathlib
import random
import statistics
import sys

RUN_TOL = math.log(1.25)
CI_LO = 0.025 / 3.0
CI_HI = 1.0 - 0.025 / 3.0


def q_lin(xs, p):
    pos = p * (len(xs) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (pos - lo) * (xs[hi] - xs[lo])


def boot(tv):
    bmap = {}
    for _, blk, v in tv:
        bmap.setdefault(blk, []).append(v)
    keys = sorted(bmap)
    est = sum(v for _, _, v in tv) / len(tv)
    bs, bc = [sum(bmap[k]) for k in keys], [len(bmap[k]) for k in keys]
    rng = random.Random(1767)
    draws = []
    for _ in range(10000):
        s = c = 0.0
        for _ in range(len(keys)):
            j = rng.randrange(len(keys))
            s += bs[j]; c += bc[j]
        draws.append(s / c)
    draws.sort()
    return est, q_lin(draws, CI_LO), q_lin(draws, CI_HI), len(tv), len(keys)


def match_run(ann, abr):
    used = [False] * len(ann)
    out = []
    for b in sorted(abr, key=lambda r: r["run_pre"]):
        best_j, best_d = -1, 2.0
        for j, a in enumerate(ann):
            if used[j]:
                continue
            d = abs(math.log(a["run_pre"]) - math.log(b["run_pre"]))
            if d <= RUN_TOL and d / RUN_TOL < best_d:
                best_j, best_d = j, d / RUN_TOL
        if best_j >= 0:
            used[best_j] = True
            out.append((ann[best_j], b))
    return out


def main():
    raw = {}
    with pathlib.Path(sys.argv[1]).open("r", encoding="utf-8") as f:
        f.readline()
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            sv = math.nan if parts[1].strip('"') == "NA" else float(parts[1].strip('"'))
            tg = parts[2].strip('"')
            zv = math.nan if parts[3].strip('"') == "NA" else float(parts[3].strip('"'))
            raw.setdefault(tg, []).append((sv, zv))

    events = []
    for tg in sorted(raw):
        pts = sorted((s, z) for s, z in raw[tg] if math.isfinite(s))
        tl, zl = [], []
        for s, z in pts:
            if not tl or s != tl[-1]:
                tl.append(s); zl.append(z)
        if len(tl) < 2:
            continue
        g = [tl[i + 1] - tl[i] for i in range(len(tl) - 1)]
        runs, r = [], 0
        for gv in g:
            r = r + 1 if 0.2 <= gv <= 2.5 else 0
            runs.append(r)
        did = [0]
        for i in range(len(g)):
            did.append(did[-1] + (1 if (g[i] > 300.0 or zl[i + 1] < 50.0) else 0))
        dmax = {}
        for d, zv in zip(did, zl):
            if math.isfinite(zv) and (d not in dmax or zv > dmax[d]):
                dmax[d] = zv
        for e in range(len(g)):
            if g[e] < 3.0 or e <= 6 or runs[e - 1] < 21 or e + 1 >= len(tl):
                continue
            top = dmax.get(did[e], math.nan)
            ze, zn = zl[e], zl[e + 1]
            if not (math.isfinite(ze) and math.isfinite(zn) and math.isfinite(top)):
                continue
            if top < 300.0 or ze < 0.8 * top:
                continue
            back = bisect.bisect_left(tl, tl[e] - 20.0)
            zb = zl[back]
            if not math.isfinite(zb) or abs(ze - zb) / max(tl[e] - tl[back], 1.0) >= 0.5:
                continue
            med = statistics.median(g[e - 6 : e - 1])
            ll = math.log(g[e - 1] / med)
            ann = math.log(1.05) < ll < math.log(1.40)
            abr = abs(ll) < math.log(1.02)
            if not (ann or abr):
                continue
            k = e + 1
            while k < len(g) and 0.2 <= g[k] <= 2.5:
                k += 1
            nr = k - (e + 1)
            ek = "record_end" if k >= len(g) else ("buzz" if g[k] < 0.2 else "pause")
            events.append({
                "tag": tg, "blk": tg[:4], "ann": ann, "abr": abr,
                "run_pre": float(runs[e - 1]), "log_gp": math.log(g[e]),
                "next_len": math.log(nr) if nr >= 1 else None, "ek": ek,
                "is_buzz": None if ek == "record_end" else (1.0 if ek == "buzz" else 0.0),
            })

    print(f"CHECK ann={sum(e['ann'] for e in events)} abr={sum(e['abr'] for e in events)}")
    g1 = {}
    for e in events:
        if e["is_buzz"] is not None:
            g1.setdefault(e["tag"], (e["blk"], [], []))[1 if e["ann"] else 2].append(e["is_buzz"])
    tv1 = [(t, b, sum(x) / len(x) - sum(y) / len(y)) for t, (b, x, y) in sorted(g1.items()) if len(x) >= 5 and len(y) >= 5]
    e1, l1, h1, nt1, nb1 = boot(tv1)
    print(f"P1 delta_p_buzz: {e1:+.4f} ({l1:+.4f} to {h1:+.4f}) tags={nt1} blocks={nb1}")

    g2 = {}
    for e in events:
        if e["ek"] == "pause" and e["next_len"] is not None:
            g2.setdefault(e["tag"], (e["blk"], [], []))[1 if e["ann"] else 2].append(e)
    tv2, np2 = [], 0
    for t, (b, x, y) in sorted(g2.items()):
        pr = match_run(x, y)
        if len(pr) >= 5:
            tv2.append((t, b, sum(a["next_len"] - c["next_len"] for a, c in pr) / len(pr)))
            np2 += len(pr)
    e2, l2, h2, nt2, nb2 = boot(tv2)
    f = lambda x: 100.0 * (math.exp(x) - 1.0)
    print(f"P2 pause-end next_len: {f(e2):+.2f}% ({f(l2):+.2f}% to {f(h2):+.2f}%) tags={nt2} blocks={nb2} pairs={np2}")

    g3 = {}
    for e in events:
        if e["ann"] and e["next_len"] is not None and e["ek"] != "record_end":
            g3.setdefault(e["tag"], (e["blk"], [], []))
            g3[e["tag"]][1].append(e["log_gp"])
            g3[e["tag"]][2].append(e["next_len"])
    tv3 = []
    for t, (b, xs, ys) in sorted(g3.items()):
        if len(xs) >= 10:
            mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
            sxx = sum((x - mx) ** 2 for x in xs)
            if sxx > 0:
                tv3.append((t, b, sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx))
    e3, l3, h3, nt3, nb3 = boot(tv3)
    print(f"P3 slope_dur_ann: {e3:+.4f} ({l3:+.4f} to {h3:+.4f}) tags={nt3} blocks={nb3}")


if __name__ == "__main__":
    main()