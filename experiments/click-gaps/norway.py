"""Does a long gap in the click table mean the surface off Norway too? norway.py CLALL.TXT Supplementary_data.Rdata [--plan]

Rules: norway-plan.md. --plan prints the clocks and the number of gaps only."""
import hashlib
import sys
import warnings

import numpy as np
import rdata

from click_gaps import CLICKS, DEEP, LONG, SHALLOW, SHORT, runs

TABLE = "aba021b7"                                                                 # first digits, full value in inputs.sha256
ONE = {"sw19_248a": "sw19_248", "sw19_248b": "sw19_248"}                           # two tags on one whale (#164)


def load(clicks, table):
    warnings.filterwarnings("ignore")
    with open(table, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest().startswith(TABLE), "another table"
    m = rdata.read_rda(table)["mtab"].rename(columns=str)
    D = {str(k): (d.datetime.to_numpy(float) - d.datetime.min(), d.depth_first.to_numpy(float)) for k, d in m.sort_values("datetime").groupby(m.ind.astype(str))}
    C, h = {k: [] for k in D}, hashlib.sha256()
    with open(clicks, "rb") as f:
        for line in f:
            h.update(line)
            q = line.split()
            t = q[2].strip(b'"').decode() if len(q) > 3 else ""
            if t in C and q[3] != b"NA":
                C[t].append((float(q[1]), float(q[3])))
    assert h.hexdigest() == CLICKS, "another version of clall.txt"
    out = {}
    for k in D:
        if C[k]:
            u, z = D[k]
            c = np.array(sorted(C[k]))

            def apart(shift):
                i = np.clip(np.searchsorted(c[:, 0], u + shift), 0, len(c) - 1)
                ok = np.abs(c[i, 0] - shift - u) < 3
                return np.nanmedian(np.abs(c[i[ok], 1] - z[ok])) if ok.sum() > 30 else np.inf
            for grid in (np.arange(-600, 4200, 5.), np.arange(-6, 6.1, .5)):
                base = 0 if len(grid) > 100 else shift
                shift = base + grid[int(np.argmin([apart(base + g) for g in grid]))]
            out[k] = u, z, c[:, 0] - shift, shift, apart(shift)
    return out


def gaps(u, t):
    """gaps between listed clicks that lie inside the depth table"""
    return [(a, b) for a, b in zip(t, t[1:]) if b - a > SHORT and a >= u[0] and b <= u[-1]]


def limits(share, rng):
    v = np.array(list(share.values()))
    m = v[rng.integers(len(v), size=(9999, len(v)))].mean(1)
    return v.mean(), np.percentile(m, 5), np.percentile(m, 95), len(v)


def main():
    A = load(*sys.argv[1:3])
    G = {k: gaps(u, t) for k, (u, z, t, *_) in A.items()}
    for k, (u, z, t, shift, err) in A.items():
        d = np.array([b - a for a, b in G[k]] or [0])
        print(f"  {k}: {len(u) / 60:.1f} h, clocks {shift:+.1f} s, depths {err:.2f} m apart, gaps of {SHORT} to {LONG} s {((d > SHORT) & (d < LONG)).sum()}, longer {(d >= LONG).sum()}")
    if "--plan" in sys.argv:
        return
    rng = np.random.default_rng(20261224)
    for top in (SHALLOW, 10, 5):                                                    # 5 m was added after the score, asked for by @siriusfreak
        for name, low, high in ((f"{LONG} s or more", LONG, np.inf), (f"{SHORT} to {LONG} s", SHORT, LONG)):
            by, may = {}, 0
            for k, (u, z, *_) in A.items():
                for a, b in G[k]:
                    if low <= b - a < high:
                        inside = (u >= a) & (u <= b)
                        up = bool((z[inside] < top).any())
                        by.setdefault(ONE.get(k, k), []).append(up)
                        if not up:
                            i = np.flatnonzero(inside)
                            x = z[max(i[0] - 1, 0):i[-1] + 2] if len(i) else z[[np.searchsorted(u, a) - 1, np.searchsorted(u, b)]]
                            may += bool((x[1:] + x[:-1] - 2 * top <= 4 * 60).any())
            n, share = sum(map(len, by.values())), {k: np.mean(v) for k, v in by.items() if len(v) >= 3}
            mean, lo, hi, w = limits(share, rng)
            if top == SHALLOW:
                word = ("the rule holds" if lo >= .9 else "the rule fails" if mean < .9 else "open") if low == LONG else ("no surfacings" if hi <= .1 else "often surfacings" if mean > .1 else "open")
            print(f"above {top} m, gaps of {name}: {sum(map(sum, by.values()))} of {n}; mean of {w} whales {mean:.3f}, one-sided 95% limits {lo:.3f} and {hi:.3f}; "
                  f"no shallow mark but a visit between two marks possible {may}" + (f" -> {word}" if top == SHALLOW else ""))
    every = [(b - a, bool((z[(u >= a) & (u <= b)] < SHALLOW).any())) for k, (u, z, *_) in A.items() for a, b in G[k]]
    for low, high in zip((120, 180, 240, 360, 480, 600, 900, 1800, 3600), (180, 240, 360, 480, 600, 900, 1800, 3600, np.inf)):
        x = [up for d, up in every if low <= d < high]
        print(f"  gaps of {low / 60:.0f} to {high / 60:.0f} min: surfaced in {sum(x)} of {len(x)}")
    rest = missed = dives = silent = 0
    for k, (u, z, t, *_) in A.items():
        deep = [(a, b) for a, b in runs(z >= SHALLOW) if z[a:b].max() > DEEP]
        for (_, a), (b, _) in zip(deep, deep[1:]):
            if u[a] > t[0] and u[b] < t[-1]:
                rest += 1
                missed += not any(d - c >= LONG and c < u[b] and d > u[a] for c, d in G[k])
        for a, b in deep:
            if u[a] > t[0] and u[min(b, len(u) - 1)] < t[-1]:
                dives += 1
                silent += not ((t > u[a]) & (t < u[min(b, len(u) - 1)])).any()
    print(f"rests above {SHALLOW} m between two dives below {DEEP} m: {rest}, without a gap of {LONG} s {missed}")
    print(f"dives below {DEEP} m inside the list: {dives}, without a listed click {silent}")


if __name__ == "__main__":
    main()
