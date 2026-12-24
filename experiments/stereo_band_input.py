"""Offline input and M1 acceptance for stereo-bands-plan.md.

S07 WhAM stereo clips (Paradise et al., DSWP and Project CETI, CC BY 4.0)
and S19A annotations (Assayag et al.). Replays the inferred #748 join and
#914 detector. No caller identity is inferred here. No files are written.
"""

from bisect import bisect_left
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import combinations, product
from math import isfinite
from pathlib import Path
import wave


FS = 120_000
SCREENS = (3, 10)  # ms
MANIFEST = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
LINES = range(2, 220)
FILES = range(1204, 1423)


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _verified(path, digest):
    _require(path.is_file() and not path.is_symlink(), f"Check file {path.name}")
    _require(path.stat().st_size <= 20_000_000, "Oversized stereo input")
    raw = path.read_bytes()
    _require(sha256(raw).hexdigest() == digest, f"Digest mismatch for {path.name}")
    return raw


def _release(root):
    """Use only the pinned bytes. Check WAV parameters before numerical analysis."""
    manifest = Path(__file__).with_name("stereo-caller-label.sha256")
    lines = _verified(manifest, MANIFEST).decode().splitlines()
    pins = {name: key for key, name in map(str.split, lines)}
    _require(set(pins) == {TABLE, *(f"S07/{n}.wav" for n in FILES)}, "Bad inventory")
    for folder in ("S07", "S19A"):
        _require(not (root / folder).is_symlink(), "Use a regular data directory")
    path = root / TABLE
    if not path.exists():
        path = root / "S19A" / "retagged.csv"
    text = _verified(path, pins[TABLE]).decode("utf-8-sig")
    pcm = {}
    for n in FILES:
        name = f"S07/{n}.wav"
        raw = _verified(root / name, pins[name])
        with wave.open(BytesIO(raw), "rb") as wav:
            _require((wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                      wav.getcomptype()) == (FS, 2, 2, "NONE"), "Unexpected S07 format")
            size = wav.getnframes()
            pcm[n] = wav.readframes(size)
            _require(0 < 4 * size == len(pcm[n]), "Truncated PCM")
    return text, pcm


def _annotations(text):
    """Keep the original positive gap prefix. The header counts as line one."""
    rows = {}
    for i, r in enumerate(csv.DictReader(StringIO(text)), 2):
        if r["Tag"] != "sw061b":
            continue
        n = int(float(r["nClicks"]))
        role = float(r["Focal"])
        _require(role in (0, 1) and n > 0, "Invalid role or click count")
        times = [float(r["TsTo"])]
        gaps = []
        for j in range(1, min(n, 41)):
            s = r[f"ICI{j}"]
            if not s or not float(s) > 0:
                break
            gaps.append(s)
            times.append(times[-1] + float(s))
        _require(all(map(isfinite, times)), "Non-finite click time")
        rows[i] = dict(start=times[0], samples=times, role=int(role), chunk=r["REC"],
                       speaker=r["Whale"], duration=float(r["Duration"]), clip=None,
                       end=times[-1] if n <= 40 and len(times) == n else None,
                       start_text=r["TsTo"], gaps_text=gaps, links={})

    # The entire tag, including the available prefix of incomplete calls,
    # participates in clustering and the other-row mark screen.
    cluster = 0
    reach = float("-inf")
    for i in sorted(rows, key=lambda j: (rows[j]["start"], j)):
        row = rows[i]
        if row["start"] > reach + 30:
            cluster += 1
        reach = max(reach, row["samples"][-1])
        row["cluster"] = cluster
    return rows


def _overlap(rows, clips):
    """Verify whole shared PCM spans within ten frames of the inferred offsets."""
    import numpy as np

    gaps = Counter()
    for i, j in combinations(sorted(clips, key=lambda n: rows[n]["start"]), 2):
        a, b = clips[i], clips[j]
        lag = round(FS * (rows[j]["start"] - rows[i]["start"]))
        if lag >= len(a):
            continue
        matches = []
        for shift in range(lag - 10, lag + 11):
            start = max(0, -shift)
            stop = min(len(a) - shift, len(b))
            if start < stop and np.array_equal(a[shift+start:shift+stop], b[start:stop]):
                matches.append(shift)
        if len(matches) == 1:
            rows[i]["links"][j] = matches[0]
            gaps[matches[0] - lag] += 1
        else:
            gaps["unconfirmed"] += 1
            print("PCM offset missing or ambiguous on lines", i, j)
    print("Predicted intersections and matches by signed offset error in frames",
          sum(gaps.values()), dict(gaps))


def load(data):
    """Read all sw061b rows, return them and 218 linked stereo arrays by line."""
    text, pcm = _release(Path(data))
    rows = _annotations(text)
    import numpy as np

    recs = list(dict.fromkeys(rows[i]["chunk"] for i in LINES))
    order = sorted(LINES, key=lambda i: (recs.index(rows[i]["chunk"]),
                                         int(float(rows[i]["speaker"])), i))
    clips = {}
    for i, n in zip(order, (j for j in FILES if j != 1390), strict=True):
        expected = FS * (rows[i]["duration"] + 1)
        matches = [j for j in FILES if abs(len(pcm[j]) / 4 - expected) <= 2.5]
        _require(matches == [n], "Sequence and duration joins disagree")
        rows[i]["clip"] = n
        clips[i] = np.frombuffer(pcm[n], dtype="<i2").reshape(-1, 2)

    # 1390 was left unmapped in #748. Verify its containment without turning
    # a duplicate crop into an extra annotation or an independent observation.
    orphan = pcm[1390]
    _require(len(orphan) == 4 * FS and pcm[1366][4*124500:4*244500] == orphan,
             "Unexpected orphan clip")
    _require(pcm[1389][4*141444:] == orphan[:4*92777], "Orphan overlap mismatch")
    print("1390 verified within 1366 and partly within 1389, no added frames")
    _overlap(rows, clips)
    return rows, clips


def m1(window):
    """Signed peak lag in 1/32-sample ticks and normalized correlation.

    Exactly 307 grid points lie inside ±40 µs. Zero padding makes the old
    Nyquist bin an ordinary positive bin, as in #914. First maximum wins.
    """
    import numpy as np

    _require(window.shape == (120, 2), "Expected a 1 ms stereo window")
    left, right = window.T * np.hanning(120)
    norm = np.sqrt((left @ left) * (right @ right))
    if not norm:
        return 0, 0.0
    spectrum = np.fft.rfft(left, 240).conj() * np.fft.rfft(right, 240)
    ticks = np.arange(-153, 154)
    values = np.fft.irfft(spectrum, 7680)[ticks] * 32
    j = values.argmax()
    return int(ticks[j]), float(values[j] / norm)


def _exposure(rows, positions, screen):
    # Compare supports of the accepted 120-frame windows only. The zero-phase
    # filter uses broader context and neighboring clips can share that context.
    distances = []
    near_pairs = repeated = 0
    for i, peaks in positions.items():
        near_pairs += sum(abs(u-v) <= 1 for u, v in combinations(peaks, 2))
        repeated += len(peaks) - len(set(peaks))
        for j, offset in rows[i]["links"].items():
            distances.extend(abs(u-v-offset) for u, v in product(peaks, positions[j]))
    print(screen, "ms, cross-row minimum frames over verified intersections",
          min(distances, default=None), "within-row pairs at most one frame apart",
          near_pairs, "extra exact peak credits", repeated)


def measure(rows, clips, *, rejected=None):
    """Return accepted[screen_ms][line][rank] and counts[screen_ms].

    Ranks start at one. Arrays hold 120 by 2 filtered samples in full-scale
    units before applying the Hann window. A collision uses [t−s, t+s).
    """
    import numpy as np
    from scipy.signal import butter, sosfiltfilt

    marks = sorted((t, i) for i, r in rows.items() for t in r["samples"])
    times = [t for t, _ in marks]
    filt = butter(4, [2000, 45000], btype="bandpass", fs=FS, output="sos")
    counts = {s: Counter() for s in SCREENS}
    accepted = {s: {i: {} for i in clips} for s in SCREENS}
    positions = {s: {i: [] for i in clips} for s in SCREENS}
    changed = []
    for i, pcm in clips.items():
        x = pcm.astype(float) / 32768
        y = sosfiltfilt(filt, x, axis=0)
        floor = np.median(abs(y), axis=0)
        exact = Fraction(1, 2)
        for rank, t in enumerate(rows[i]["samples"], 1):
            if rank > 1:
                exact += Fraction(rows[i]["gaps_text"][rank-2])
            k = round(FS * (t - rows[i]["start"] + 0.5))
            # Retrospective sensitivity. Compare the selected peak when the
            # same gap columns are accumulated exactly for centering only.
            alternate = round(FS * exact)
            if k != alternate:
                def peak(c):
                    assert 1200 <= c-240 and c+241 <= len(x)-1200
                    return c - 240 + abs(y[c-240:c+241]).sum(axis=1).argmax()
                _require(peak(k) == peak(alternate), "Decimal centering changed peak")
                changed.append((i, rank))
            # The entire inclusive ±240-frame search must lie inside the
            # 1,200-frame guard on both sides, before checking collisions.
            lo, stop = k - 240, k + 241
            if lo < 1200 or stop > len(x) - 1200:
                for s in SCREENS:
                    counts[s]["edge"] += 1
                continue
            usable = []
            for s in SCREENS:
                a = bisect_left(times, t - s/1000)
                b = bisect_left(times, t + s/1000)
                if any(owner != i for _, owner in marks[a:b]):
                    counts[s]["collision"] += 1
                else:
                    usable.append(s)
            if not usable:
                continue
            p = lo + int(abs(y[lo:stop]).sum(axis=1).argmax())
            window = y[p-60:p+60]
            reason = "accepted"
            if abs(x[p-60:p+61]).max() >= .999:
                reason = "clipping"
            elif np.any(abs(y[p-3:p+4]).max(axis=0) <= 10 * floor):
                reason = "weak"
            else:
                tick, corr = m1(window)
                if abs(tick) == 153 or corr < .7:
                    reason = "quality"
                    if rejected is not None:
                        rejected[i, rank] = window.copy()
            for s in usable:
                counts[s][reason] += 1
                if reason == "accepted":
                    accepted[s][i][rank] = window.copy()
                    positions[s][i].append(p)
    for s in SCREENS:
        _exposure(rows, positions[s], s)
    print("Center shifts with unchanged detected peaks", changed)
    return accepted, counts
