"""Where the rule was chosen: S06 depth and S19A codas, drawn on the grid of the Azores figure.

python3 -I dominica.py HERE FOLDER_WITH_MAT_FILES CODA_TABLE.csv"""
import csv, glob, os, re, sys

sys.path.insert(0, sys.argv[1])
import numpy as np
from scipy.io import loadmat
from score import first_coda, score, show, tail
from resting import rests

COLUMN, UNIT = 60 * 60 / 56.324, 14.9      # seconds per column, metres per row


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


def codas(table):
    """Start times of the wearer's own codas, seconds of the tag."""
    out = {}
    for r in csv.DictReader(open(table)):
        if float(r["Focal"] or 0) == 1:
            tag = "sw%s_%s" % (r["Date"][-2:], r["Tag"].removeprefix("sw"))
            out.setdefault(tag, []).append(float(r["TsTo"]))
    return out


def drawn(z, times, phase):
    """Trace and marks as a drawing with whole columns and rows would show them."""
    col = np.floor(np.arange(len(z)) / COLUMN + phase + .5)
    row = np.round(z / UNIT)
    keep = np.r_[True, (np.diff(col) != 0) | (np.diff(row) != 0)]
    marks = {(col[int(t)], row[int(t)] * UNIT) for t in times if t < len(z)}
    return col[keep], row[keep] * UNIT, sorted(marks)


def collect(D, C, phase):
    out = []
    for tag in sorted(D):
        if tag in C:
            out += rests(tag, *drawn(D[tag], C[tag], phase))[0]
    return out


def pretend(R, rng):
    """The same rests and codas, but each whale leaves by the age of the rest alone. Pass rate if codas mean nothing."""
    leave = {}
    for age in {r.length for r in R if not r.open}:
        leave[age] = sum(r.length == age and not r.open for r in R) / sum(r.length >= age for r in R)
    out = []
    for r in R:
        end = next((a for a in sorted(leave) if a <= r.length and rng.random() < leave[a]), None)
        out.append(r._replace(open=True) if end is None else
                   r._replace(length=end, open=False, codas=tuple(c for c in r.codas if c <= end), dips=tuple(c for c in r.dips if c <= end)))
    return out


if __name__ == "__main__":
    D, C = depths(sys.argv[2]), codas(sys.argv[3])
    print(len(D), "tags with depth,", len(set(D) & set(C)), "also with codas of the wearer")
    grids = [collect(D, C, k / 12) for k in range(12)]
    for k, R in enumerate(grids):
        show(f"grid phase {k}/12, {len(R)} rests", *score(R))
    R = grids[0]
    for tag in sorted({r.whale for r in R if any(a >= 2 for a in r.codas)}):
        show(f"  without {tag}", *score([r for r in R if r.whale != tag]))
    show("  one case per rest, its first coda", first_coda(R))
    for name, kw in [(f"coda in the last {b} columns", {"back": b}) for b in (2, 3, 5, 6, 9)] + [
            (f"codas from column {f}", {"first": f}) for f in (0, 1, 3, 5)] + [
            ("same whale only", {"same": True, "least": 3}), ("alike in dips", {"dips": True}), ("open rests left out", {"closed": True})]:
        got = [tail(score(R, **kw)[0]) for R in grids]
        print(f"{name}: seen {min(g[0] for g in got)} to {max(g[0] for g in got)}, expected {min(g[1] for g in got):.1f} to {max(g[1] for g in got):.1f}, chance {min(g[2] for g in got):.4f} to {max(g[2] for g in got):.4f}")
    rng, passed, n = np.random.default_rng(1), 0, 2000
    for _ in range(n):
        s, e, p = tail(score(pretend(grids[0], rng))[0])
        passed += e >= 3 and p <= .05 and s <= e / 2
    print(f"codas that mean nothing pass in {passed / n:.3f} of {n} pretended seas")
    COLUMN, UNIT = 1.0, .01
    show("at one second: codas from 128 s, in the last 256 s", *score(collect(D, C, 0), first=128, back=256))
