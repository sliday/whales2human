"""One reader for the movement records of S06 (Jacobs et al.) that removes the four kinds of error known in them.

  In a program:     sys.path.insert(0, "tools"); import s06;  m = s06.loadmat("D/S06/sw14_119aprh10.mat")
                    m is what scipy.io.loadmat gives, repaired. s06.notes(m) says what was done.
  Any old program:  python tools/s06.py run PROGRAM.py ARGUMENTS            unchanged, on repaired records. Also as python -I tools/s06.py run ...
                    PYTHONPATH=tools/s06_path python PROGRAM.py ARGUMENTS   the same for programs that start several processes. Never with -I
                    One line on stderr for each repaired record. No such line: nothing was repaired
  The files:        python tools/s06.py check D/S06                         is every listed error really there?
  The list:         python tools/s06.py list

Choose with S06_REPAIR=faults,end,compass (the default, any part of it, or none) and S06_COMPASS=acc (default) or mag.
What each repair does, who found the error, and what stays unrepaired: tools/s06.md. Files on disk are never changed."""
import os
import re
import runpy
import sys
from pathlib import Path

# Depth that no whale made: first and last second. The first samples of 20 files are false, the others are single bursts. @sergey-nechaev, #1927
FAULTS = {
    "sw14_106a": [(0, 1.2)], "sw14_106b": [(0, 1.2)], "sw14_114a": [(0, 1.1), (11973.3, 11975.4)], "sw14_114b": [(0, 1.2)], "sw14_119a": [(0, 1.2)],
    "sw14_119b": [(0, 1.2), (1021.2, 1021.3), (2819.8, 2819.8)], "sw15_061a": [(0, 1.2)], "sw15_061b": [(0, 1.1)], "sw15_078a": [(0, 1.2), (3999.1, 3999.1)],
    "sw15_078b": [(0, 1.2), (3524.0, 3527.6)], "sw15_090b": [(0, 1.0)], "sw15_090c": [(0, 1.2)], "sw15_091b": [(0, 1.1)], "sw15_100b": [(0, 1.0)],
    "sw16_103a": [(0, 1.2)], "sw16_115a": [(0, 1.3)], "sw16_115b": [(0, 1.2), (7038.3, 7041.6), (7092.5, 7095.4)], "sw16_133a": [(0, 1.2), (29399.0, 29399.1)],
    "sw16_133b": [(0, 4.6), (70.5, 73.9), (8405.0, 8405.0), (20459.7, 20463.1)], "sw16_134a": [(0, 1.1), (25076.2, 25079.3), (25092.7, 25095.7)]}
# The tag came off: seconds from the start. Six from T-298, ten by @boris-timofeenko (#1953), at depth, then it floated up. The last nine from
# deployments.csv of T-1632, @sergey-nechaev: six at the surface, 115b at 25 m, 133b at 135 m, 134a at 80 m. Where #1953 gives two times, the second:
# at the first 115b and 134a still rise at more than 1 m/s, as a whale does
END = {"sw14_106a": 30625, "sw14_106b": 32120, "sw14_114b": 23360, "sw14_119a": 33440, "sw14_119b": 31580, "sw15_061b": 26800, "sw15_061c": 21860,
       "sw15_078a": 35570, "sw15_085a": 34230, "sw15_090b": 32480, "sw15_090c": 30140, "sw15_091a": 31520, "sw15_091b": 29540, "sw15_097a": 23060,
       "sw15_100b": 33920, "sw16_133a": 22280,
       "sw14_114a": 27988, "sw15_078c": 36143, "sw15_090a": 36851, "sw15_100a": 20510, "sw16_103a": 22118, "sw16_115a": 16776, "sw16_115b": 3220,
       "sw16_133b": 16260, "sw16_134a": 13510}
# One axis of one sensor has the wrong sign. @abarsegov, #1613. Most likely the accelerometer: test by @ponikarovskii, in #2118 by @sergey-nechaev
MIRROR = ("sw14_106b", "sw14_114b", "sw14_119b")
# Known and not repaired here
STAYS = {"sw16_133b": "unsteady magnetometer: heading not usable", "sw15_091a": "the record skips 11.23 s at 6,432 s",
         "sw15_078c": "the record skips 9 to 17 s at 16,346 s, length unknown"}
ALL = ("faults", "end", "compass")
real, say = None, False


def tag_of(path):
    found = re.search(r"sw\d\d_\d{3}[a-z](?=prh)", Path(str(getattr(path, "name", path))).name)
    return found[0] if found else None


def unit(x):
    import numpy as np
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def mend(p, fs, found):
    """a straight line in place of each fault, a second wider on both sides"""
    import numpy as np
    q, good, wide = np.asarray(p, float).ravel().copy(), np.ones(np.size(p), bool), round(fs)
    for a, b in found:
        good[max(0, round(a * fs) - wide):round(b * fs) + wide + 1] = False
    i = np.arange(len(q))
    q[~good] = np.interp(i[~good], i[good], q[good])
    return q.reshape(np.shape(p))


def unmirror(m, blame="acc"):
    """Raw and turned axes, pitch, roll and heading of a record with a wrong sign, by the repair of #1613.
    The turn from tag to whale is found from the raw and the turned axes, the first magnetometer axis changes its sign, and if the
    accelerometer is to blame left and right change places as well."""
    import numpy as np

    def frame(a, b):
        x = unit(a)
        y = unit(np.cross(x, unit(b)))
        return np.stack([x, y, np.cross(x, y)], -1)
    turn = np.einsum("nij,nkj->nik", frame(m["Aw"], m["Mw"]), frame(m["A"], m["M"]))
    out = {"M": m["M"] * [-1, 1, 1], "A": m["A"], "Aw": m["Aw"]}
    out["Mw"] = np.einsum("nij,nj->ni", turn, out["M"])
    if blame == "acc":
        out.update(M=m["M"], A=m["A"] * [-1, 1, 1], Aw=m["Aw"] * [1, -1, 1], Mw=out["Mw"] * [1, -1, 1])
    A, M = unit(out["Aw"]), out["Mw"]
    pitch, roll = np.arcsin(np.clip(A[:, 0], -1, 1)), np.arctan2(A[:, 1], A[:, 2])
    x = M[:, 0] * np.cos(pitch) - M[:, 1] * np.sin(roll) * np.sin(pitch) - M[:, 2] * np.cos(roll) * np.sin(pitch)
    out.update(pitch=pitch, roll=roll, head=np.arctan2(-(M[:, 1] * np.cos(roll) - M[:, 2] * np.sin(roll)), x))
    return out


def dip_spread(m, where=slice(None)):
    """middle half of the angle between gravity and the magnetic field, in degrees. A whole compass gives a few, a mirrored one over 40"""
    import numpy as np
    dip = np.degrees(np.arcsin(np.clip((unit(np.asarray(m["A"], float)) * unit(np.asarray(m["M"], float))).sum(1), -1, 1)))[where]
    return float(np.subtract(*np.nanpercentile(dip, [75, 25])))


def choice(repair=None):
    part = os.environ.get("S06_REPAIR", ",".join(ALL)) if repair is None else ",".join(repair)
    part = [x for x in part.replace("none", "").split(",") if x]
    if set(part) - set(ALL):
        raise ValueError(f"S06_REPAIR knows {', '.join(ALL)} and none, not {part}")
    return part


def fix(m, tag, repair=None, blame=None):
    """Repair what a loaded record holds. Changes and returns the dictionary. Arrays stay as wide as they were."""
    import numpy as np
    part, blame, done = choice(repair), blame or os.environ.get("S06_COMPASS", "acc"), []
    if blame not in ("acc", "mag"):
        raise ValueError("S06_COMPASS is acc or mag")
    fs, long = float(np.ravel(m["fs"])[0]), [k for k, v in m.items() if hasattr(v, "shape") and np.ndim(v) and max(v.shape) > 1000]
    size = max((max(m[k].shape) for k in long), default=0)
    if "faults" in part and tag in FAULTS and "p" in m:
        m["p"] = mend(m["p"], fs, FAULTS[tag])
        done.append(f"{len(FAULTS[tag])} faults of the depth bridged")
    if "compass" in part and tag in MIRROR and any(k in m for k in ("head", "Mw", "M", "A", "Aw", "roll", "pitch")):
        missing = [k for k in ("A", "M", "Aw", "Mw") if k not in m]
        if missing:
            raise KeyError(f"{tag}: the compass repair needs {', '.join(missing)}. Use s06.loadmat, or S06_REPAIR=faults,end")
        if dip_spread(m) < 20:
            done.append("compass left alone: this file is already repaired")
        else:
            for k, v in unmirror({k: np.asarray(m[k], float) for k in ("A", "M", "Aw", "Mw")}, blame).items():
                if k in m:
                    m[k] = v.reshape(np.shape(m[k]))
            done.append(f"wrong sign turned, {'accelerometer' if blame == 'acc' else 'magnetometer'} blamed")
    if "end" in part and tag in END:
        n = int(END[tag] * fs)
        for k in long:
            if max(m[k].shape) == size:
                m[k] = m[k][:n] if m[k].shape[0] == size else m[k][:, :n]
        done.append(f"ends at {END[tag]} s, where the tag came off")
    if tag in STAYS:
        done.append("NOT repaired: " + STAYS[tag])
    m["__s06__"] = done
    return m


def notes(m):
    return m.get("__s06__", [])


def loadmat(file, *args, repair=None, blame=None, variable_names=None, **options):
    """scipy.io.loadmat for any file. A record of S06 comes back repaired."""
    global real
    if real is None:
        import scipy.io
        real = scipy.io.loadmat
    tag = tag_of(file)
    if tag is None:
        return real(file, *args, variable_names=variable_names, **options)
    asked = None if variable_names is None else {variable_names} if isinstance(variable_names, str) else set(variable_names)
    more = None if asked is None else sorted(asked | {"fs"} | ({"A", "M", "Aw", "Mw"} if tag in MIRROR and "compass" in choice(repair) and asked - {"p", "fs"} else set()))
    plain = {k: v for k, v in options.items() if k != "squeeze_me"}
    m = real(file, *args, variable_names=more, **plain)
    m = fix(m, tag, repair, blame)
    if say:
        print(f"s06.py: {tag}: {'; '.join(notes(m)) or 'nothing to repair'}", file=sys.stderr)
    if options.get("squeeze_me"):
        import numpy as np
        m = {k: np.squeeze(v)[()] if hasattr(v, "shape") else v for k, v in m.items()}
    return m if asked is None else {k: v for k, v in m.items() if k in asked or k[:2] == "__"}


def patch():
    """from now on every program of this process reads repaired records, and each one is named on stderr"""
    global real, say
    say = True
    import scipy.io
    if scipy.io.loadmat is not loadmat:
        real = scipy.io.loadmat
        scipy.io.loadmat = scipy.io.matlab.loadmat = loadmat


def check(folder):
    """Look for every listed error in the files themselves. Returns the number of errors that are not there."""
    import numpy as np
    wrong = 0

    def say(ok, text):
        nonlocal wrong
        wrong += not ok
        print(("  there    " if ok else "  NOT SEEN ") + text)
    for f in sorted(Path(folder).glob("*prh*.mat")):
        tag = tag_of(f)
        m = loadmat(f, repair=())
        fs, p = float(np.ravel(m["fs"])[0]), np.ravel(m["p"]).astype(float)
        print(f"{tag}: {len(p) / fs / 3600:.1f} h")
        clean = mend(p, fs, FAULTS.get(tag, []))
        for a, b in FAULTS.get(tag, []):
            i, j = max(0, round(a * fs)), round(b * fs) + 1
            far = np.abs(p[i:j] - clean[i:j]).max()
            say(far > 1.5, f"fault at {a:.0f} s: {far:.0f} m from the line through its neighbours")
        if tag in END:
            n, up = int(END[tag] * fs), int((END[tag] + 400) * fs)
            calm = lambda i, j: np.degrees(np.nanstd(np.unwrap(np.ravel(m["roll"])[i:j]))) if j > i else np.nan
            rise = (p[n + int(100 * fs)] - p[min(up, len(p) - 1)]) / (min(up, len(p) - 1) / fs - END[tag] - 100)
            top = np.flatnonzero((clean.ravel() < 5) & (np.arange(len(p)) >= n))
            low = np.max(clean.ravel()[top[0] + int(600 * fs):], initial=0) if len(top) else np.nan
            if clean.ravel()[min(n + int(120 * fs), len(p) - 1)] < 5:      # came off at the surface or just under it
                say(low < 5, f"end at {END[tag]} s: at {clean.ravel()[n]:.0f} m, at the surface within two minutes; deepest from ten minutes on {low:.0f} m")
            else:
                say(.15 < rise < .35, f"end at {END[tag]} s: then rises from {p[n + int(100 * fs)]:.0f} m at {rise:.2f} m/s, roll moves by {calm(n + int(100 * fs), up):.0f} degrees; deepest after ten minutes at the surface {low:.0f} m")
        if tag in MIRROR or tag == "sw16_133b":
            deep = np.ravel(clean) > 50
            now = dip_spread(m, deep)
            say(now > 20, f"angle between gravity and the magnetic field: middle half spans {now:.0f} degrees" + (f", repaired {dip_spread(unmirror(m), deep):.0f}" if tag in MIRROR else ", no repair known"))
    print(f"{wrong} listed errors are not there")
    return wrong


if __name__ == "__main__":
    what, rest = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what == "run" and rest:
        sys.modules["s06"] = sys.modules["__main__"]
        patch()
        sys.argv = rest
        sys.path.insert(0, str(Path(rest[0]).resolve().parent))
        runpy.run_path(rest[0], run_name="__main__")
    elif what == "check" and len(rest) == 1:
        sys.exit(1 if check(rest[0]) else 0)
    elif what == "list":
        for tag in sorted({*FAULTS, *END, *MIRROR, *STAYS}):
            print(tag, "|", "; ".join(filter(None, [f"depth faults at {', '.join(f'{a:.0f} s' for a, _ in FAULTS[tag])}" if tag in FAULTS else "", f"tag off at {END[tag]} s" if tag in END else "",
                                                    "compass mirrored" if tag in MIRROR else "", STAYS.get(tag, "")])))
    else:
        print(__doc__)
