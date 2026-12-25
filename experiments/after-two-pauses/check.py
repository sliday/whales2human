"""Independent second implementation for experiments/after-two-pauses/plan.md.

Written with plain Python loops and no imports from score.py.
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
        hdr = f.readline()
        h.update(hdr)
        for line in f:
            h.update(line)
            cols = line.decode("utf-8").split()
            if len(cols) < 4:
                continue
            sv = math.nan if cols[1].strip('"') == "NA" else float(cols[1].strip('"'))
            tg = cols[2].strip('"')
            zv = math.nan if cols[3].strip('"') == "NA" else float(cols[3].strip('"'))
            by_tag.setdefault(tg, []).append((sv, zv))
    if h.hexdigest() != CLALL_DIGEST:
        raise SystemExit("SHA-256 mismatch on clall.txt")

    events = []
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
        streak = 0
        run_len = []
        for gv in g:
            streak = streak + 1 if (0.2 <= gv <= 2.5) else 0
            run_len.append(streak)
        did = 0
        dids = [0]
        dmax = {0: z[0] if math.isfinite(z[0]) else None}
        for i in range(1, n):
            if g[i - 1] > 300.0 or (math.isfinite(z[i]) and z[i] < 50.0):
                did += 1
            dids.append(did)
            if math.isfinite(z[i]):
                if dmax.get(did) is None or z[i] > dmax[did]:
                    dmax[did] = z[i]
        for e in range(len(g)):
            if g[e] < 3.0 or e <= 6 or run_len[e - 1] < 21 or e + 1 >= n:
                continue
            top = dmax.get(dids[e])
            if top is None or top < 300.0 or not math.isfinite(z[e]) or not math.isfinite(z[e + 1]):
                continue
            if z[e] < 0.8 * top:
                continue
            target = t[e] - 20.0
            lo, hi = 0, n
            while lo < hi:
                mid = (lo + hi) // 2
                if t[mid] < target:
                    lo = mid + 1
                else:
                    hi = mid
            back = lo
            if not math.isfinite(z[back]) or abs(z[e] - z[back]) / max(t[e] - t[back], 1.0) >= 0.5:
                continue
            mp = med5(g[e - 6 : e - 1])
            lr = math.log(g[e - 1] / mp)
            ann = math.log(1.05) < lr < math.log(1.40)
            evn = abs(lr) < math.log(1.02)
            wd = math.log(0.95) < lr < math.log(1.02)
            if not (ann or evn or wd):
                continue
            pj = None
            if e + 5 < len(g) and all(0.2 <= g[k] <= 2.5 for k in range(e + 1, e + 6)):
                pj = abs(math.log(med5(g[e + 1 : e + 6]) / mp))
            pv = math.log(abs(z[e + 1] - z[e]) / g[e] + 1e-3)
            events.append((tg, tg[:4], ann, evn, wd, pj, pv))

    def summarise(val_idx, b_idx, is_pct=False):
        grp = {}
        for r in events:
            if r[val_idx] is None:
                continue
            tg = r[0]
            if tg not in grp:
                grp[tg] = (r[1], [], [])
            if r[2]:
                grp[tg][1].append(r[val_idx])
            if r[b_idx]:
                grp[tg][2].append(r[val_idx])
        diffs = {}
        for blk, a, b in grp.values():
            if len(a) >= 5 and len(b) >= 5:
                diffs.setdefault(blk, []).append(sum(a) / len(a) - sum(b) / len(b))
        all_d = [v for vs in diffs.values() for v in vs]
        keys = sorted(diffs)
        est = sum(all_d) / len(all_d)
        rng = random.Random(1767)
        draws = []
        for _ in range(10000):
            s = c = 0.0
            for _ in range(len(keys)):
                k = keys[rng.randrange(len(keys))]
                s += sum(diffs[k])
                c += len(diffs[k])
            draws.append(s / c)
        draws.sort()
        q = lambda p: draws[int(p * (len(draws) - 1))] + (p * (len(draws) - 1) - int(p * (len(draws) - 1))) * (draws[min(int(p * (len(draws) - 1)) + 1, len(draws) - 1)] - draws[int(p * (len(draws) - 1))])
        lo, hi = q(0.0125), q(0.9875)
        if is_pct:
            f = lambda x: 100.0 * (math.exp(x) - 1.0)
            return f"{f(est):+.2f}% ({f(lo):+.2f}% to {f(hi):+.2f}%) tags={len(all_d)} blocks={len(keys)}"
        return f"{est:+.4f} ({lo:+.4f} to {hi:+.4f}) tags={len(all_d)} blocks={len(keys)}"

    print(f"CHECK ann={sum(r[2] for r in events)} even={sum(r[3] for r in events)} wide={sum(r[4] for r in events)}")
    print("  pace_jump:", summarise(5, 3, False))
    print("  pause_vspeed:", summarise(6, 3, True))
    print("  pace_jump_wide:", summarise(5, 4, False))
    print("  pause_vspeed_wide:", summarise(6, 4, True))


if __name__ == "__main__":
    run(pathlib.Path(sys.argv[1]))
