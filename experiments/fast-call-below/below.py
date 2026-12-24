"""Is the caller of a coda below a hydrophone hung from a boat? Read from the echo off the sea surface.

Every constant here is stated in plan.md. Import only; score.py and rehearse.py run it.
"""
import os

import numpy as np
import soundfile
import xlrd
from scipy.signal import butter, hilbert, sosfiltfilt

BINS = 220                   # 0.1 ms each, 0 to 22 ms after a click
LOW, HIGH = 60, 200          # echo delays searched: 6.0 to 20.0 ms
ECHO, CLEAR, QUIET = .10, 2., .05
PULSE, SAME = .10, .15       # least height of the pulse interval; tolerance between calls, ms
NEXT, AHEAD = 10., 60.
FALL = 1.                    # ms the delay may shrink between the call and the later one


def sheet(path):
    """Calls of the first worksheet: click times of each row with at least three."""
    s = xlrd.open_workbook(path).sheet_by_index(0)
    out = []
    for i in range(s.nrows):
        t = []
        for v in s.row_values(i):
            try:
                t.append(float(v))
            except ValueError:
                pass
        if len(t) >= 3:
            out.append(sorted(t))
    return sorted(out, key=lambda t: (t[0], len(t)))


def rows(path, calls):
    """For each call: (envelope after the click in 0.1 ms bins, pulse interval in ms, its height) or None."""
    x, fs = soundfile.read(path, always_2d=True)
    x = sosfiltfilt(butter(4, [2000, 24000], "bandpass", fs=fs, output="sos"), x[:, 0])
    span, near, before, after = int(.0225 * fs), int(.006 * fs), int(.0004 * fs), int(.0008 * fs)
    edge = (np.arange(BINS + 1) * 1e-4 * fs + 1e-6).astype(int)
    a, b = int(.0019 * fs), int(.0065 * fs)
    out = []
    for t in calls:
        env, signed = [], []
        for u in t:
            k = max(0, int(u * fs) - near)
            z = x[k : int(u * fs) + near]
            if not len(z):
                continue
            p = k + int(np.abs(z).argmax())
            i = p - before
            if i < 0 or p + after + span >= len(x):
                continue
            s = x[i : p + after]
            c = np.correlate(x[i : i + span + len(s)], s, "valid") / (s @ s)
            env.append(np.abs(hilbert(c)))
            signed.append(c)
        if len(env) < 3:
            out.append(None)
            continue
        e, w = np.median(env, 0), np.median(signed, 0)
        j = a + int(w[a:b].argmax())
        out.append((np.array([e[m:n].max() for m, n in zip(edge, edge[1:])]), j / fs * 1000, w[j]))
    return out


def state(row, pulse, low=LOW):
    """'under', 'not under' or 'unclear', with delay in ms and height of the echo."""
    best, delay = 0., None
    for b in range(low, HIGH):
        c = b - 10 * pulse
        m, n = max(0, int(np.ceil(c - 3))), int(np.floor(c + 3)) + 1
        if row[b] > best and (n <= 0 or row[b] >= row[m:n].max()):
            best, delay = row[b], b / 10 + .05
    floor = np.median(row[low:HIGH])
    if best >= ECHO and best >= CLEAR * floor:
        return "under", delay, best
    return ("not under" if floor <= QUIET else "unclear"), None, best


def judge(calls, read, i, low=LOW):
    """Call i with at least five clicks: its start, its state now, and where the same caller is 10 to 60 s later.

    Later means the caller's last clear call in that time. "stays" is True when it is under there and,
    if it was under at call i, its echo delay has not shrunk by more than FALL.
    """
    t, r = calls[i], read[i]
    if len(t) < 5 or r is None or r[2] < PULSE:
        return None
    now, later = state(r[0], r[1], low), None
    for u, q in zip(calls, read):
        if NEXT <= u[0] - t[0] <= AHEAD and q and q[2] >= PULSE and abs(q[1] - r[1]) <= SAME:
            s = state(q[0], r[1], low)
            if s[0] != "unclear":
                later = s + (u[0],)
    if later is None:
        return None
    stays = later[0] == "under" and not (now[0] == "under" and later[1] < now[1] - FALL - 1e-6)
    return {"at": t[0], "start": "fast" if t[4] - t[0] < .5 else "slower", "now": now[0], "now_ms": now[1],
            "later": later[0], "later_ms": later[1], "later_at": later[3], "stays": stays, "pulse": r[1]}


def recording(folder, name, low=LOW):
    calls = sheet(os.path.join(folder, name + ".xls"))
    read = rows(os.path.join(folder, name + ".WAV"), calls)
    return calls, read, [j for j in (judge(calls, read, i, low) for i in range(len(calls))) if j]
