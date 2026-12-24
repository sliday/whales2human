"""Where the rule was chosen: S06 depth, S19A codas and S429C clicks, drawn on the grid of the Azores figure.

python3 -I dominica.py HERE FOLDER_WITH_MAT_FILES CODA_TABLE.csv clall.txt"""
import csv, glob, os, re, sys

sys.path.insert(0, sys.argv[1])
import numpy as np
from scipy.io import loadmat
from descents import close, descents, older, score, show

COLUMN, ROW = 60 * 60 / 56.324, 14.9       # seconds per column, metres per row


def depths(folder):
    """Metres once a second for each tag. sw15_091a lacks 11 s after 6433 s; sw15_078c stops being whole at 16346 s."""
    out = {}
    for f in sorted(glob.glob(os.path.join(folder, "**", "sw*.mat"), recursive=True)):
        tag = re.match(r"sw\d\d_\d+[a-z]", os.path.basename(f)).group(0)
        m = loadmat(f, variable_names=["p", "fs"])
        rate, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
        z = p[np.round(np.arange(int((len(p) - 1) / rate)) * rate).astype(int)]
        if tag == "sw15_091a":
            z = np.r_[z[:6433], np.full(11, z[6432]), z[6433:]]
        if tag == "sw15_078c":
            z = z[:16346]
        out[tag] = z
    return out


def codas(table, own=1):
    """Start times of the wearer's own codas, or with own=0 of codas it heard, seconds of the tag."""
    out = {}
    for r in csv.DictReader(open(table)):
        if r["Focal"] and float(r["Focal"]) == own:
            tag = "sw%s_%s" % (r["Date"][-2:], r["Tag"].removeprefix("sw"))
            out.setdefault(tag, []).append(float(r["TsTo"]))
    return out


def clicks(table, tags):
    out = {t: [] for t in tags}
    with open(table) as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()[:4]
            if (tag := tag.strip('"')) in out and z != "NA":
                t = float(t)
                out[tag].append((t + 11 * (tag == "sw15_091a" and t > 6433), float(z)))
    return {t: np.array(sorted(v)) for t, v in out.items()}


def collect(D, C, K, phase=None):
    """Descents as the figure would show them, or at one second and one metre without a phase."""
    out = []
    for tag in sorted(C):
        z, t, k = D[tag], np.arange(len(D[tag])), K[tag]
        c = np.array(sorted(x for x in C[tag] if x < len(z)))
        if phase is None:
            col = lambda s: np.floor(s)
            row = lambda y: y
        else:
            col = lambda s: np.floor(np.asarray(s) / COLUMN + phase)
            row = lambda y: np.round(y / ROW) * ROW
        x, y = col(t), row(z)
        keep = np.r_[True, (np.diff(x) != 0) | (np.diff(y) != 0)]
        marks = sorted(set(zip(col(c), row(z[c.astype(int)]))))
        out += descents(tag, x[keep], y[keep], marks, np.c_[col(k[:, 0]), k])
    return out


def twins(K, D):
    """Descents whose first clicks stand on another tag of that day too (first 8 gaps agree to 3 ms)."""
    out = set()
    for i, d in enumerate(D):
        k = K[d.whale]
        j = np.flatnonzero(k[:, 1] == d.onset)
        if not len(j):
            continue
        g = np.diff(k[j[0]:j[0] + 9, 0])
        for o in K:
            if o != d.whale and o[:-1] == d.whale[:-1]:
                h = np.lib.stride_tricks.sliding_window_view(np.diff(K[o][:, 0]), 8)
                if (abs(h - g) < .003).all(1).any():
                    out.add(i)
    return out


if __name__ == "__main__":
    D, C = depths(sys.argv[2]), codas(sys.argv[3])
    C = {t: v for t, v in C.items() if t in D}
    K = clicks(sys.argv[4], C)
    print("tag, middle difference between the two depth records in metres:")
    for t in sorted(C):
        k = K[t][K[t][:, 0] < len(D[t]) - 1]
        off = np.median(abs(D[t][k[:, 0].astype(int)] - k[:, 1]))
        print(f"  {t} {off:.1f}", end="")
        if off > 20:
            C.pop(t)
            print(" left out", end="")
    print("\n")
    fine = collect(D, C, K)
    print(len(fine), "descents,", sum(bool(d.codas) for d in fine), "with a coda below the surface,", len({d.whale for d in fine}), "tags\n")
    print(f"{'':<58} {'n':>4} {'seen':>5} {'expected':>9} {'chance':>9}")
    show("One second, one metre", score(fine))
    G = [collect(D, C, K, i / 12) for i in range(12)]
    for i, d in enumerate(G):
        show(f"Grid {i}", score(d))
    show("Grid 0, same tag only", score(G[0], same=True))
    drop = twins(K, G[0])
    alone = [d for i, d in enumerate(G[0]) if i not in drop]
    show(f"Grid 0, without {len(drop)} starts listed on two tags", score(alone))
    show("Grid 0, without them, same tag only", score(alone, same=True))
    for near, far in ((-7.5, 37.5), (-7.5, 52.5), (7.5, 37.5), (7.5, 67.5), (7.5, 82.5), (7.5, 112.5)):
        show(f"Grid 0, coda {near:g} to {far:g} m above", score(G[0], near, far))
    show("Grid 0, older codas only, none in the last 52.5 m", score(G[0], cue=lambda d, x: older(d.codas, x)))
    H = codas(sys.argv[3], 0)
    other = {(d.whale, d.start): d.codas for d in collect(D, {t: H.get(t, []) for t in C}, K, 0)}
    heard = lambda d: other[d.whale, d.start]
    show("Grid 0, own coda, none heard", score(G[0], cue=lambda d, x: close(d.codas, x) and not close(heard(d), x)))
    show("Grid 0, coda heard, none of its own", score(G[0], cue=lambda d, x: close(heard(d), x) and not close(d.codas, x)))
    show("Grid 0, both", score(G[0], cue=lambda d, x: close(heard(d), x) and close(d.codas, x)))
    for day in sorted({d.whale[:8] for d in G[0]}):
        show(f"Grid 0, without {day[2:]}", score([d for d in G[0] if d.whale[:8] != day]))
