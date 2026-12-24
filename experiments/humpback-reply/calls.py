"""Humpback calls of five tagged groups: align the tags, join the copies of a call,
measure how much louder the caller's copy is.

Nothing in this file looks at who calls after whom.
"""
import csv
import os

import numpy as np

GROUPS = {
    "A": ["mn25_176a", "mn25_176b"],
    "B": ["mn24_202a", "mn24_202b"],
    "C": ["mn25_174a", "mn25_174b", "mn25_174c"],
    "D": ["mn23_204b", "mn23_204c"],
    "E": ["mn23_201a", "mn23_201b", "mn23_201c"],
}
SAME = 0.5          # s, marks on two tags this close are one call
CLEAR = 6.0         # dB, the caller's copy must be this much louder


def read(folder, tag):
    rows = []
    path = os.path.join(folder, tag + "_focal_classification_final.csv")
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        t, d = float(r["Call start time"]), float(r["Duration"])
        rows.append(dict(tag=tag, key="%.1f_%.1f" % (t, d), t=t, dur=d,
                         who=r["Acoustic assignment"].strip(),
                         period=r["Validation period"].strip()))
    rows.sort(key=lambda r: r["t"])
    return rows


def offset(a, b):
    """Clock of b minus clock of a: the commonest difference between their marks."""
    d = (np.array([r["t"] for r in b])[None, :] - np.array([r["t"] for r in a])[:, None]).ravel()
    v, n = np.unique(np.round(d / 0.2).astype(int), return_counts=True)
    return float(np.median(d[abs(d - v[np.argmax(n)] * 0.2) < 1.0]))


def group(folder, tags):
    """Marks of a group on the clock of its first tag, without the 'Separate' times."""
    marks = {t: read(folder, t) for t in tags}
    offs = {t: 0.0 if t == tags[0] else offset(marks[tags[0]], marks[t]) for t in tags}
    for t in tags:
        for r in marks[t]:
            r["t"] -= offs[t]
            r["end"] = r["t"] + r["dur"]
        marks[t] = [r for r in marks[t] if r["period"] != "Separate"]
    return marks, offs


def spectrum(x):
    """Power in frames of 64 ms every 16 ms, 62 to 1550 Hz, sound at 4 kHz."""
    n = (len(x) - 256) // 64 + 1
    if n < 4:
        return None
    f = np.stack([x[i * 64:i * 64 + 256] for i in range(n)]) * np.hanning(256)
    return (abs(np.fft.rfft(f, axis=1)) ** 2)[:, 4:100]


def louder(xa, xb):
    """dB by which the call is louder in xa than in xb, or None.

    The copies are laid over each other where their pictures agree best (up to
    0.32 s). Background = the 20th percentile of each band. Only the cells that
    stand 10 dB above the background in either copy count.
    """
    A, B = spectrum(xa), spectrum(xb)
    if A is None or B is None:
        return None
    na, nb = np.percentile(A, 20, axis=0) + 1e-30, np.percentile(B, 20, axis=0) + 1e-30
    a, b = np.log10(A / na + 1e-3), np.log10(B / nb + 1e-3)
    best = None
    for s in range(-20, 21):
        i, j = max(0, s), max(0, -s)
        m = min(len(a) - i, len(b) - j)
        if m < 0.6 * min(len(a), len(b)):
            continue
        r = np.corrcoef(a[i:i + m].ravel(), b[j:j + m].ravel())[0, 1]
        if best is None or r > best[0]:
            best = (r, i, j, m)
    _, i, j, m = best
    A, B = A[i:i + m] - na, B[j:j + m] - nb
    k = (A > 9 * na) | (B > 9 * nb)
    if k.sum() < 20:
        return None
    return float(10 * np.log10(max(A[k].sum(), 1e-20) / max(B[k].sum(), 1e-20)))


def calls(marks, sound=None):
    """Every loudest copy ('focal', 'pfocal') is a call of the whale with that tag.

    Dropped as double: another tag has a loudest copy within SAME and no quieter one.
    margin: dB over the loudest other copy, inf if no other tag has the call,
    nan if another tag has it but the difference could not be measured.
    """
    out, doubles = [], 0
    T = {t: np.array([r["t"] for r in marks[t]]) for t in marks}
    for t in marks:
        for r in marks[t]:
            if r["who"] not in ("focal", "pfocal"):
                continue
            margins, copies, double = [], 0, False
            for u in marks:
                if u == t:
                    continue
                near = [marks[u][i] for i in np.where(abs(T[u] - r["t"]) <= SAME)[0]]
                quiet = [q for q in near if q["who"] not in ("focal", "pfocal")]
                double |= bool(near) and not quiet
                if quiet:
                    copies += 1
                    q = min(quiet, key=lambda q: abs(q["t"] - r["t"]))
                    if sound and r["key"] in sound.get(t, ()) and q["key"] in sound.get(u, ()):
                        d = louder(sound[t][r["key"]], sound[u][q["key"]])
                        if d is not None:
                            margins.append(d)
            if double:
                doubles += 1
                continue
            out.append(dict(t=r["t"], end=r["end"], tag=t, sure=r["who"] == "focal",
                            copies=copies, margin=min(margins) if margins else (np.nan if copies else np.inf)))
    out.sort(key=lambda r: r["t"])
    return out, doubles


def load_sound(folder, tags):
    out = {}
    for t in tags:
        p = os.path.join(folder, t + ".npz")
        if os.path.exists(p):
            out[t] = dict(np.load(p, allow_pickle=False))
    return out


def pairs(marks, cs):
    """Every two whales of a group: (name, X, Y, start, end) with X, Y = rows of
    start, end, margin. The window is the time with marks on both tags."""
    tags, out = list(marks), []
    for i, a in enumerate(tags):
        for b in tags[i + 1:]:
            lo = max(marks[a][0]["t"], marks[b][0]["t"])
            hi = min(marks[a][-1]["t"], marks[b][-1]["t"])
            Z = [np.array([(c["t"], c["end"], c["margin"])
                           for c in cs if c["tag"] == u and lo <= c["t"] <= hi]).reshape(-1, 3)
                 for u in (a, b)]
            out.append((a + "/" + b[-1], Z[0], Z[1], lo, hi))
    return out
