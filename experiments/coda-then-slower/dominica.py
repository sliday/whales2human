"""Where the rule was chosen: S06 depth, S19A codas and S429C clicks, drawn on the grid of the Azores figure.

python3 -I dominica.py HERE FOLDER_WITH_MAT_FILES CODA_TABLE.csv clall.txt"""
import csv, glob, os, re, sys

sys.path.insert(0, sys.argv[1])
import numpy as np
from scipy.io import loadmat
from rule import HEAD, SURFACE, TOP, descents, show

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


def collect(D, C, K, phase=None, **limits):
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
        out += descents(tag, x[keep], y[keep], marks, np.c_[col(k[:, 0]), k], **limits)
    return out


def swap(D, F, test):
    """The descents of D for which test(own coda, coda in F) is not None, with that answer as the cue."""
    other = {(d.whale, d.start): d.coda for d in F}
    return [d._replace(coda=a) for d in D for a in [test(d.coda, other[d.whale, d.start])] if a is not None]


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
    print(len(fine), "descents,", sum(d.coda for d in fine), "with a coda above 200 m,", len({d.whale for d in fine}), "tags\n")
    print(HEAD)
    show("The rule, one second and one metre", fine)
    show("The rule, turning the list of each tag", fine, turn=True)
    for i in range(0, 12, 3):
        show(f"On the grid of the figure, {i}", collect(D, C, K, i / 12))
    P = {t: np.c_[np.arange(len(z)), z] for t, z in D.items()}
    show("Speed from the pressure record", collect(D, C, P))
    for top, end in ((300, 500), (200, 400), (250, 500), (150, 500), (300, 550), (300, 600)):
        show(f"Coda above {top} m, speed from {top} to {end} m", collect(D, C, K, top=top, end=end))
    H = codas(sys.argv[3], 0)
    H = collect(D, {t: H.get(t, []) for t in C}, K)
    show("Own coda, none heard", swap(fine, H, lambda own, heard: None if heard else own))
    show("Coda heard, none of its own", swap(fine, H, lambda own, heard: None if own else heard))
    show("Both, against neither", swap(fine, H, lambda own, heard: own if own == heard else None))
    # Was the whale slower already before its first coda? Mean speed from the last surface second to the depth of that coda.
    pairs = []
    for tag in sorted(C):
        E, z = sorted((d for d in fine if d.whale == tag), key=lambda d: d.start), D[tag]
        reach = lambda d, y: (y - SURFACE) / max(1, int(np.argmax(z[int(d.start):] >= y)))
        for i, d in enumerate(E):
            silent = [e for e in E[:i] if not e.coda][-1:] + [e for e in E[i:] if not e.coda][:1]
            if d.coda and silent:
                y = next(z[int(c)] for c in sorted(C[tag]) if c >= d.start and SURFACE < z[int(c)] < TOP)
                if y >= 40:
                    pairs.append((reach(d, y) < np.mean([reach(e, y) for e in silent]), d.speed < np.mean([e.speed for e in silent])))
    was, then = np.array(pairs).T
    print(f"\nFirst coda at 40 m or deeper: {len(was)}. Slower than the silent neighbours down to that coda: {was.sum()}. "
          f"Slower below 200 m: {then[was].sum()} of {was.sum()} of these and {then[~was].sum()} of {(~was).sum()} of the others.")
    print()
    for day in sorted({d.whale[:8] for d in fine}):
        show(f"Without {day[2:]}", [d for d in fine if d.whale[:8] != day])
