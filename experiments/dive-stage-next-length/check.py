"""Independent plain-Python checker for dive-stage-next-length (zero imports from score.py).

Usage:
  python3 -IB experiments/dive-stage-next-length/check.py /path/to/clall.txt
"""
import bisect
import math
import pathlib
import random
import statistics
import sys

RUN_TOL = math.log(1.25)
Z_TOL = 75.0
FRAC_TOL = 0.15


def q_lin(xs, p):
    pos = p * (len(xs) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (pos - lo) * (xs[hi] - xs[lo])


def match3(ann, abr):
    abr_s = sorted(abr, key=lambda r: (r["run_pre"], r["z_e"], r["bot_frac"]))
    used = [False] * len(ann)
    out = []
    for b in abr_s:
        best_j = -1
        best_d = 4.0
        for j, a in enumerate(ann):
            if used[j]:
                continue
            dr = abs(math.log(a["run_pre"]) - math.log(b["run_pre"]))
            if dr > RUN_TOL:
                continue
            dz = abs(a["z_e"] - b["z_e"])
            if dz > Z_TOL:
                continue
            df = abs(a["bot_frac"] - b["bot_frac"])
            if df > FRAC_TOL:
                continue
            d = dr / RUN_TOL + dz / Z_TOL + df / FRAC_TOL
            if d < best_d:
                best_d = d
                best_j = j
        if best_j >= 0:
            used[best_j] = True
            out.append((ann[best_j], b))
    return out


def boot_975(td):
    bmap = {}
    for _, blk, v in td:
        bmap.setdefault(blk, []).append(v)
    keys = sorted(bmap)
    est = sum(v for _, _, v in td) / len(td)
    bs = [sum(bmap[k]) for k in keys]
    bc = [len(bmap[k]) for k in keys]
    rng = random.Random(1767)
    draws = []
    for _ in range(10000):
        s = c = 0.0
        for _ in range(len(keys)):
            j = rng.randrange(len(keys))
            s += bs[j]
            c += bc[j]
        draws.append(s / c)
    draws.sort()
    return est, q_lin(draws, 0.0125), q_lin(draws, 0.9875), len(td), len(keys)


def main():
    p = pathlib.Path(sys.argv[1])
    raw = {}
    with p.open("r", encoding="utf-8") as f:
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
                tl.append(s)
                zl.append(z)
        if len(tl) < 2:
            continue
        g = [tl[i + 1] - tl[i] for i in range(len(tl) - 1)]
        runs = []
        r = 0
        for gv in g:
            r = r + 1 if 0.2 <= gv <= 2.5 else 0
            runs.append(r)

        did = [0]
        for i in range(len(g)):
            nd = (g[i] > 300.0) or (zl[i + 1] < 50.0)
            did.append(did[-1] + (1 if nd else 0))
        dmax = {}
        for d, zv in zip(did, zl):
            if math.isfinite(zv):
                if d not in dmax or zv > dmax[d]:
                    dmax[d] = zv
        bbounds = {}
        for i, (d, zv) in enumerate(zip(did, zl)):
            top = dmax.get(d)
            if top is not None and top >= 300.0 and math.isfinite(zv) and zv >= 0.8 * top:
                if d not in bbounds:
                    bbounds[d] = [i, i, tl[i], tl[i]]
                else:
                    bbounds[d][1] = i
                    bbounds[d][3] = tl[i]

        for e in range(len(g)):
            if g[e] < 3.0 or e <= 6 or runs[e - 1] < 21 or e + 1 >= len(tl):
                continue
            d = did[e]
            top = dmax.get(d, math.nan)
            ze, zn = zl[e], zl[e + 1]
            if not (math.isfinite(ze) and math.isfinite(zn) and math.isfinite(top)):
                continue
            if top < 300.0 or ze < 0.8 * top:
                continue
            back = bisect.bisect_left(tl, tl[e] - 20.0)
            zb = zl[back]
            if not math.isfinite(zb) or abs(ze - zb) / max(tl[e] - tl[back], 1.0) >= 0.5:
                continue
            med_pre = statistics.median(g[e - 6 : e - 1])
            ll = math.log(g[e - 1] / med_pre)
            ann = math.log(1.05) < ll < math.log(1.40)
            abr = abs(ll) < math.log(1.02)
            if not (ann or abr):
                continue
            _, bot_last, tbs, tbe = bbounds[d]
            k = e + 1
            while k < len(g) and 0.2 <= g[k] <= 2.5:
                k += 1
            nr = k - (e + 1)
            cs = None
            if e >= 16 and e + 5 < len(g):
                if all(0.2 <= x <= 2.5 for x in g[e - 16 : e - 11]) and all(0.2 <= x <= 2.5 for x in g[e + 1 : e + 6]):
                    cs = math.log(statistics.median(g[e + 1 : e + 6]) / statistics.median(g[e - 16 : e - 11]))
            events.append({
                "tag": tg, "blk": tg[:4], "ann": ann, "abr": abr,
                "run_pre": float(runs[e - 1]), "z_e": ze,
                "bot_frac": (tl[e] - tbs) / max(tbe - tbs, 1.0),
                "rem_bot": tbe - tl[e],
                "next_len": math.log(nr) if nr >= 1 else None,
                "in_bot": (e + 1 + nr < bot_last) if nr >= 1 else None,
                "clean_shift": cs,
            })

    print(f"CHECK classified: ann={sum(e['ann'] for e in events)}, abr={sum(e['abr'] for e in events)}")
    for label, field, is_pct, only_int in (
        ("P1 next_len 3D", "next_len", True, False),
        ("interior next_len 3D", "next_len", True, True),
        ("P2 clean_shift 3D", "clean_shift", False, False),
    ):
        grp = {}
        for ev in events:
            if ev[field] is None or (only_int and ev["in_bot"] is not True):
                continue
            g_ = grp.setdefault(ev["tag"], (ev["blk"], [], []))
            g_[1 if ev["ann"] else 2].append(ev)
        td = []
        np_tot = 0
        for tg, (blk, a, b) in sorted(grp.items()):
            pairs = match3(a, b)
            if len(pairs) >= 5:
                td.append((tg, blk, sum(x[field] - y[field] for x, y in pairs) / len(pairs)))
                np_tot += len(pairs)
        est, lo, hi, nt, nb = boot_975(td)
        if is_pct:
            f = lambda x: 100.0 * (math.exp(x) - 1.0)
            print(f"{label}: {f(est):+.2f}% ({f(lo):+.2f}% to {f(hi):+.2f}%) tags={nt} blocks={nb} pairs={np_tot}")
        else:
            print(f"{label}: {est:+.4f} ({lo:+.4f} to {hi:+.4f}) tags={nt} blocks={nb} pairs={np_tot}")

    for bal_field in ("z_e", "bot_frac", "rem_bot"):
        grp = {}
        for ev in events:
            g_ = grp.setdefault(ev["tag"], (ev["blk"], [], []))
            g_[1 if ev["ann"] else 2].append(ev[bal_field])
        td = [(tg, blk, sum(a) / len(a) - sum(b) / len(b)) for tg, (blk, a, b) in sorted(grp.items()) if len(a) >= 5 and len(b) >= 5]
        est, lo, hi, nt, nb = boot_975(td)
        print(f"BAL {bal_field}: {est:+.4f} ({lo:+.4f} to {hi:+.4f}) tags={nt} blocks={nb}")


if __name__ == "__main__":
    main()