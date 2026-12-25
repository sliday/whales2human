"""Independent second implementation for experiments/azores-two-pauses/plan.md.

Uses explicit Python loops and sorted-list medians without importing score.py.
"""
import hashlib
import math
import pathlib
import random
import sys

import scipy.io


DIGESTS = {
    "sw17_196a_data.mat": "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004",
    "sw17_196a_dive.mat": "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6",
    "sw17_196a_echo.mat": "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf",
    "sw17_196a_buzz.mat": "d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2",
}


def median5(values):
    s = sorted(values)
    return s[2]


def lin_depth(arr, t0, fs, s):
    u = (s - t0) * fs
    if u < 0.0 or u > len(arr) - 1:
        return None
    i = int(math.floor(u))
    j = i + 1 if i + 1 < len(arr) else i
    w = u - i
    a, b = float(arr[i]), float(arr[j])
    if not (math.isfinite(a) and math.isfinite(b)):
        return None
    return a * (1.0 - w) + b * w


def run_check(root):
    for fn, digest in DIGESTS.items():
        if hashlib.sha256((root / fn).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"Digest mismatch: {fn}")

    whale = scipy.io.loadmat(root / "sw17_196a_data.mat", simplify_cells=True)["whale"]
    diving = scipy.io.loadmat(root / "sw17_196a_dive.mat", simplify_cells=True)["diving"]
    echo = scipy.io.loadmat(root / "sw17_196a_echo.mat", simplify_cells=True)["echo"]
    buzz = scipy.io.loadmat(root / "sw17_196a_buzz.mat", simplify_cells=True)["buzz"]

    echo_map = {int(r["dive_no"]): r for r in echo}
    buzz_map = {}
    for r in buzz:
        buzz_map.setdefault(int(r["dive_no"]), []).append((float(r["start"]), float(r["end"])))

    rows = []
    for k, w in enumerate(whale):
        dno = int(w["dive_no"])
        dv = diving[k]
        ec = echo_map[dno]
        fs = float(dv["depth_fs"])
        t0 = float(dv["dive_start"])
        max_z = float(dv["max_depth"])
        z_arr = [float(x) for x in dv["depth_data"]]
        p_arr = [float(x) for x in dv["pitch_data"]]

        cl_vals = [float(x) for x in w["CLclean"]] if not isinstance(w["CLclean"], (int, float)) else [float(w["CLclean"])]
        ep_raw = w["echo_per_click"]
        echo_ok = True
        if isinstance(ep_raw, (int, float)):
            if not math.isfinite(float(ep_raw)):
                echo_ok = False
                ep_vals = [None] * len(cl_vals)
            else:
                ep_vals = [float(ep_raw)]
        else:
            ep_vals = [float(x) for x in ep_raw]
        pairs = sorted(
            (c, e)
            for c, e in zip(cl_vals, ep_vals)
            if math.isfinite(c)
        )
        times, epcs = [], []
        for c, e in pairs:
            if not times or c != times[-1]:
                times.append(c)
                epcs.append(e)

        gaps = [times[i + 1] - times[i] for i in range(len(times) - 1)]
        streak = 0
        streaks = []
        for g in gaps:
            if 0.2 <= g <= 2.5:
                streak += 1
            else:
                streak = 0
            streaks.append(streak)

        pm_raw = ec["prey_midtime"]
        if pm_raw is None:
            prey = []
        elif isinstance(pm_raw, (int, float)):
            if not math.isfinite(float(pm_raw)):
                echo_ok = False
                prey = []
            else:
                prey = [float(pm_raw)]
        else:
            prey = [float(x) for x in pm_raw if math.isfinite(float(x))]
        bzs = buzz_map.get(dno, [])

        for e, g in enumerate(gaps):
            if g < 3.0 or e <= 6 or streaks[e - 1] < 21:
                continue
            if max_z < 300.0:
                continue
            te = times[e]
            ze = lin_depth(z_arr, t0, fs, te)
            if ze is None or ze < 0.8 * max_z:
                continue
            back = 0
            while back < len(times) and times[back] < te - 20.0:
                back += 1
            zb = lin_depth(z_arr, t0, fs, times[back])
            if zb is None or abs(ze - zb) / max(te - times[back], 1.0) >= 0.5:
                continue

            ratio = gaps[e - 1] / median5(gaps[e - 6 : e - 1])
            lr = math.log(ratio)
            is_ann = math.log(1.05) < lr < math.log(1.40)
            is_ev = abs(lr) < math.log(1.02)
            is_wd = math.log(0.95) < lr < math.log(1.02)
            if not (is_ann or is_ev or is_wd):
                continue

            ws = int(round((te - 12.0 - t0) * fs))
            we = int(round((te - t0) * fs))
            mv = None
            if 0 <= ws < we <= len(p_arr) and all(math.isfinite(p_arr[j]) for j in range(ws, we)):
                a0, b0 = int(round((te - 2.0 - t0) * fs)), int(round((te - t0) * fs))
                a1, b1 = int(round((te - 12.0 - t0) * fs)), int(round((te - 6.0 - t0) * fs))
                s0 = sum(0.0 if j == 0 else abs(p_arr[j] - p_arr[j - 1]) * fs for j in range(a0, b0)) / (b0 - a0)
                s1 = sum(0.0 if j == 0 else abs(p_arr[j] - p_arr[j - 1]) * fs for j in range(a1, b1)) / (b1 - a1)
                mv = math.log(s0 + 1e-4) - math.log(s1 + 1e-4)

            p5 = (1 if sum(1 for x in prey if te - 5.0 <= x <= te) > 0 else 0) if echo_ok else None
            bzo = any(en >= te - 5.0 and st <= te + 5.0 for st, en in bzs)
            rows.append((dno, is_ann, is_ev, is_wd, math.log(streaks[e - 1]), math.log(g), mv, p5, bzo))

    def summarise(key_idx, cmp_idx, flip=False, subset=None):
        bucket = {}
        for r in rows:
            if subset is not None and not subset(r):
                continue
            v = r[key_idx]
            if v is None:
                continue
            d = r[0]
            if d not in bucket:
                bucket[d] = ([], [])
            if r[1]:
                bucket[d][0].append(v)
            if r[cmp_idx]:
                bucket[d][1].append(v)
        active = sorted(d for d, (a, b) in bucket.items() if a or b)
        aa = [v for a, _ in bucket.values() for v in a]
        bb = [v for _, b in bucket.values() for v in b]
        sgn = -1.0 if flip else 1.0
        est = sgn * (sum(aa) / len(aa) - sum(bb) / len(bb))
        rng = random.Random(1767)
        draws = []
        m = len(active)
        for _ in range(10000):
            sa = ca = sb = cb = 0.0
            for _ in range(m):
                d = active[rng.randrange(m)]
                sa += sum(bucket[d][0])
                ca += len(bucket[d][0])
                sb += sum(bucket[d][1])
                cb += len(bucket[d][1])
            if ca and cb:
                draws.append(sgn * (sa / ca - sb / cb))
        draws.sort()
        lo_i = 0.0125 * (len(draws) - 1)
        hi_i = 0.9875 * (len(draws) - 1)
        lo = draws[int(lo_i)] + (lo_i - int(lo_i)) * (draws[min(int(lo_i) + 1, len(draws) - 1)] - draws[int(lo_i)])
        hi = draws[int(hi_i)] + (hi_i - int(hi_i)) * (draws[min(int(hi_i) + 1, len(draws) - 1)] - draws[int(hi_i)])
        return est, lo, hi, len(aa), len(bb), len(draws)

    p = lambda x: 100.0 * (math.exp(x) - 1.0)
    print(f"CHECK rows={len(rows)} ann={sum(r[1] for r in rows)} even={sum(r[2] for r in rows)} wide={sum(r[3] for r in rows)}")
    for name, ki, ci, fl in [
        ("length", 4, 2, False),
        ("pitch_move", 6, 2, False),
        ("pause", 5, 2, False),
        ("wide_length", 4, 3, False),
        ("wide_pitch_move", 6, 3, False),
        ("wide_pause", 5, 3, False),
        ("prey_5s_any(abr-ann)", 7, 2, True),
    ]:
        e, lo, hi, na, nb, nd = summarise(ki, ci, fl)
        if fl:
            print(f"  {name}: {e:+.4f} ({lo:+.4f} to {hi:+.4f}) n={na}/{nb} draws={nd}")
        else:
            print(f"  {name}: {p(e):+.2f}% ({p(lo):+.2f}% to {p(hi):+.2f}%) n={na}/{nb} draws={nd}")
    e, lo, hi, na, nb, nd = summarise(4, 2, False, lambda r: r[7] == 0)
    print(f"  no_echo_length: {p(e):+.2f}% ({p(lo):+.2f}% to {p(hi):+.2f}%) n={na}/{nb} draws={nd}")
    e, lo, hi, na, nb, nd = summarise(6, 2, False, lambda r: r[7] == 0)
    print(f"  no_echo_pitch_move: {p(e):+.2f}% ({p(lo):+.2f}% to {p(hi):+.2f}%) n={na}/{nb} draws={nd}")
    e, lo, hi, na, nb, nd = summarise(4, 2, False, lambda r: not r[8])
    print(f"  no_buzz_length: {p(e):+.2f}% ({p(lo):+.2f}% to {p(hi):+.2f}%) n={na}/{nb} draws={nd}")


if __name__ == "__main__":
    run_check(pathlib.Path(sys.argv[1]))
