"""Independent second implementation for experiments/next-length-matched/plan.md.

Plain Python loops, zero imports from score.py.
"""
import hashlib
import math
import pathlib
import random
import sys

CLALL_DIGEST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def med5(xs):
    return sorted(xs)[2]


def run(clall_path):
    h = hashlib.sha256()
    by_tag = {}
    with clall_path.open("rb") as f:
        h.update(f.readline())
        for line in f:
            h.update(line)
            c = line.decode("utf-8").split()
            if len(c) < 4:
                continue
            sv = math.nan if c[1].strip('"') == "NA" else float(c[1].strip('"'))
            tg = c[2].strip('"')
            zv = math.nan if c[3].strip('"') == "NA" else float(c[3].strip('"'))
            by_tag.setdefault(tg, []).append((sv, zv))
    if h.hexdigest() != CLALL_DIGEST:
        raise SystemExit("SHA-256 mismatch")

    rows = []
    for tg in sorted(by_tag):
        pts = sorted((s, z) for s, z in by_tag[tg] if math.isfinite(s))
        t, z = [], []
        for s, zv in pts:
            if not t or s != t[-1]:
                t.append(s)
                z.append(zv)
        n = len(t)
        if n < 2:
            continue
        g = [t[i + 1] - t[i] for i in range(n - 1)]
        st = 0
        runs = []
        for gv in g:
            st = st + 1 if 0.2 <= gv <= 2.5 else 0
            runs.append(st)
        did = 0
        dids = [0]
        dmax = {0: z[0] if math.isfinite(z[0]) else None}
        for i in range(1, n):
            if g[i - 1] > 300.0 or (math.isfinite(z[i]) and z[i] < 50.0):
                did += 1
            dids.append(did)
            if math.isfinite(z[i]) and (dmax.get(did) is None or z[i] > dmax[did]):
                dmax[did] = z[i]
        for e in range(len(g)):
            if g[e] < 3.0 or e <= 6 or runs[e - 1] < 21 or e + 1 >= n:
                continue
            top = dmax.get(dids[e])
            if top is None or top < 300.0 or not math.isfinite(z[e]) or not math.isfinite(z[e + 1]):
                continue
            if z[e] < 0.8 * top:
                continue
            lo, hi = 0, n
            tgt = t[e] - 20.0
            while lo < hi:
                m = (lo + hi) // 2
                if t[m] < tgt:
                    lo = m + 1
                else:
                    hi = m
            if not math.isfinite(z[lo]) or abs(z[e] - z[lo]) / max(t[e] - t[lo], 1.0) >= 0.5:
                continue
            mp = med5(g[e - 6 : e - 1])
            lr = math.log(g[e - 1] / mp)
            ann = math.log(1.05) < lr < math.log(1.40)
            abr = abs(lr) < math.log(1.02)
            if not (ann or abr):
                continue
            k = e + 1
            while k < len(g) and 0.2 <= g[k] <= 2.5:
                k += 1
            nr = k - (e + 1)
            nl = math.log(nr) if nr >= 1 else None
            cs = db = None
            if (
                e >= 16
                and e + 5 < len(g)
                and all(0.2 <= g[j] <= 2.5 for j in range(e - 16, e - 11))
                and all(0.2 <= g[j] <= 2.5 for j in range(e + 1, e + 6))
            ):
                me = med5(g[e - 16 : e - 11])
                mo = med5(g[e + 1 : e + 6])
                cs = math.log(mo / me)
                db = math.log(mp / me)
            rows.append((tg, tg[:4], ann, runs[e - 1], g[e], nl, cs, db))

    tol = math.log(1.20)
    by_tg = {}
    for r in rows:
        by_tg.setdefault(r[0], (r[1], [], [], [], []))
        idx_l = 1 if r[2] else 2
        if r[5] is not None:
            by_tg[r[0]][idx_l].append((r[3], r[5]))
        if r[6] is not None:
            by_tg[r[0]][3 if r[2] else 4].append((r[6], r[7]))

    def boot(bmap):
        all_d = [v for vs in bmap.values() for v in vs]
        keys = sorted(bmap)
        est = sum(all_d) / len(all_d)
        rng = random.Random(1767)
        draws = []
        for _ in range(10000):
            s = c = 0.0
            for _ in range(len(keys)):
                k = keys[rng.randrange(len(keys))]
                s += sum(bmap[k])
                c += len(bmap[k])
            draws.append(s / c)
        draws.sort()
        q = lambda p: draws[int(p * (len(draws) - 1))] + (p * (len(draws) - 1) - int(p * (len(draws) - 1))) * (draws[min(int(p * (len(draws) - 1)) + 1, len(draws) - 1)] - draws[int(p * (len(draws) - 1))])
        return est, q(0.0125), q(0.9875), len(all_d), len(keys)

    m1_blk, cs_blk, db_blk = {}, {}, {}
    for blk, ann_nl, abr_nl, ann_cs, abr_cs in by_tg.values():
        used = [False] * len(ann_nl)
        prs = []
        for rb, vb in sorted(abr_nl, key=lambda x: x[0]):
            bj, bd = -1, tol + 1.0
            for j, (ra, _) in enumerate(ann_nl):
                if used[j]:
                    continue
                d = abs(math.log(ra) - math.log(rb))
                if d <= tol and d < bd:
                    bj, bd = j, d
            if bj >= 0:
                used[bj] = True
                prs.append(ann_nl[bj][1] - vb)
        if len(prs) >= 5:
            m1_blk.setdefault(blk, []).append(sum(prs) / len(prs))
        if len(ann_cs) >= 5 and len(abr_cs) >= 5:
            cs_blk.setdefault(blk, []).append(sum(x[0] for x in ann_cs) / len(ann_cs) - sum(x[0] for x in abr_cs) / len(abr_cs))
            db_blk.setdefault(blk, []).append(sum(x[1] for x in ann_cs) / len(ann_cs) - sum(x[1] for x in abr_cs) / len(abr_cs))

    f = lambda x: 100.0 * (math.exp(x) - 1.0)
    e1, l1, h1, t1, b1 = boot(m1_blk)
    e2, l2, h2, t2, b2 = boot(cs_blk)
    e3, l3, h3, t3, b3 = boot(db_blk)
    print(f"CHECK next_len_run_matched: {f(e1):+.2f}% ({f(l1):+.2f}% to {f(h1):+.2f}%) tags={t1} blocks={b1}")
    print(f"CHECK clean_pace_shift: {e2:+.4f} ({l2:+.4f} to {h2:+.4f}) tags={t2} blocks={b2}")
    print(f"CHECK denom_bias: {e3:+.4f} ({l3:+.4f} to {h3:+.4f}) tags={t3} blocks={b3}")


if __name__ == "__main__":
    run(pathlib.Path(sys.argv[1]))
