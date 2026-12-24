"""GPS tracks of Irvine et al. 2019 (doi:10.5441/001/1.rj857167, CC0) as rows of a forecast that uses only fixes already made.

One row per fix of a whale B at time T: its next velocity, its own past, and what its companions had done by then."""
import csv
import datetime
import hashlib
from collections import defaultdict

import numpy as np

HASH = "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599"
KM, HOUR = 111.195, 3600.0
ENC = [("27 Mar 2007", "2007-03-27", "2007-04-02"), ("2 Apr 2007", "2007-04-02", "2007-04-07 20:00"), ("7 Apr 2007", "2007-04-07 20:00", "2007-05-20"),
       ("20 Apr 2008", "2008-04-20", "2008-04-29 16:00"), ("29 Apr 2008", "2008-04-29 16:00", "2008-05-20"), ("28 Jun 2008", "2008-06-28", "2008-08-01")]


def sec(s):
    return datetime.datetime.fromisoformat(s).replace(tzinfo=datetime.timezone.utc).timestamp()


def load(path, sats=5, fastest=15.0):
    """whale -> array of (seconds UTC, east km, north km); drops marked and impossible fixes"""
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == HASH, "another version of the archive"
    out = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["manually-marked-outlier"].lower() == "true" or not r["location-lat"] or float(r["gps:satellite-count"] or 0) < sats:
                continue
            la, lo = float(r["location-lat"]), float(r["location-long"])
            out[r["individual-local-identifier"]].append((sec(r["timestamp"][:23]), (lo + 111.5) * KM * np.cos(np.radians(27.5)), (la - 27.5) * KM))
    for k, v in out.items():
        v = np.array(sorted(v))
        v = v[np.r_[True, np.diff(v[:, 0]) > 0]]
        while len(v) > 2:                                              # a fix that no whale could reach and leave again
            d = np.hypot(np.diff(v[:, 1]), np.diff(v[:, 2])) / np.maximum(np.diff(v[:, 0]) / HOUR, .1)
            bad = np.flatnonzero((np.r_[0, d] > fastest) & (np.r_[d, 0] > fastest))
            if not len(bad):
                break
            v = np.delete(v, bad[0], 0)
        out[k] = v
    return dict(out)


def pick(t, lo, hi, want):
    """index of the fix between lo and hi nearest to want, or -1"""
    i, j = np.searchsorted(t, lo), np.searchsorted(t, hi, "right")
    return -1 if i >= j else i + int(abs(t[i:j] - want).argmin())


def motion(v, i, want=1.0, lo=.65, hi=1.7):
    """velocity in km/h over about `want` hours up to fix i, and the first fix used"""
    t = v[:, 0]
    j = pick(t[:i], t[i] - hi * want * HOUR, t[i] - lo * want * HOUR, t[i] - want * HOUR)
    return (None, -1) if j < 0 else ((v[i, 1:] - v[j, 1:]) / ((t[i] - t[j]) / HOUR), j)


def rows(tracks, fresh=.75, ahead=1.0):
    """dicts: enc, b, t, next, own1, own3, and for each companion with a recent fix: its velocity, the way to it and its distance"""
    out = []
    for b, v in tracks.items():
        t = v[:, 0]
        for i in range(2, len(v)):
            k = pick(t, t[i] + .65 * ahead * HOUR, t[i] + 1.7 * ahead * HOUR, t[i] + ahead * HOUR)
            own1, j1 = motion(v, i)
            if k <= i or own1 is None:
                continue
            own3, j3 = motion(v, i, 3.0)
            long = [motion(v, i, h)[0] for h in (6.0, 12.0)]           # older past: where it is relative to where it has been
            near = {}
            for a, u in tracks.items():
                if a == b:
                    continue
                n = np.searchsorted(u[:, 0], t[i], "right") - 1        # its last fix by T
                if n < 1 or t[i] - u[n, 0] > fresh * HOUR:
                    continue
                va, _ = motion(u, n)
                if va is None:
                    continue
                # the way to it is measured from a fix of B that is in no velocity of B, so that one bad fix cannot look like an approach
                q = [m for m in range(max(0, i - 6), i) if m not in (j1, j3) and abs(t[m] - u[n, 0]) < fresh * HOUR]
                m = min(q, key=lambda m: abs(t[m] - u[n, 0])) if q else -1
                near[a] = {"v": va, "d": float(np.hypot(*(u[n, 1:] - v[i, 1:]))), "way": None if m < 0 else u[n, 1:] + va * (t[i] - u[n, 0]) / HOUR - v[m, 1:]}
            e = next((e for e, x, y in ENC if sec(x) <= t[i] < sec(y)), None)
            out.append({"enc": e, "b": b, "t": t[i], "next": (v[k, 1:] - v[i, 1:]) / ((t[k] - t[i]) / HOUR), "own1": own1, "own3": own1 if own3 is None else own3, "own6": own1 * 0 if long[0] is None else long[0], "own12": own1 * 0 if long[1] is None else long[1], "near": near})
    return out
