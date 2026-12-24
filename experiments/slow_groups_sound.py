"""Slow clicks on the WhaleSonic bottom recorders (S09), by direction. Usage: slow_groups_sound.py LIST.csv PART OUT [PROCESSES]
PART is dev or held. One ten-minute file at a time: fetch, check its SHA-256 against the list, read, delete. Needs numpy, scipy
and the programs curl and flac. Without arguments: self-tests on made-up sound and on a broken download, without network.
If a file fails, the run ends with an error; run it again to fetch only what is missing. The scorer refuses a partial set.

Pulses   0.8-4.5 kHz energy over 8 ms, four times its 3 s median, highest within 50 ms, on each of three recorders.
Match    the same pulse on the other two recorders of a cluster (A or B) within the sound travel time, fitting one direction.
Voice    matches whose two delays move by at most 6 ms from one to the next, within 60 s.
Slow     see lone() and find(). Low: energy at 0.7-3.5 kHz against 5-7.5 kHz, noise removed.
This program writes the pulses of all seven recorders, one small table per file; find() makes the slow clicks from a table."""
import csv, hashlib, os, subprocess, sys, tempfile, urllib.request, zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest import mock
import numpy as np
from scipy.ndimage import maximum_filter1d, median_filter, uniform_filter1d
from scipy.signal import butter, resample_poly, sosfiltfilt

URL = "https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/"
FS, C, LOW = 16000, 1470., 0.
CLUSTER = dict(A=(0, 1, 2), B=(4, 5, 6))


def samples(s):
    """Seconds in whole samples: a difference exactly on a limit must not hang on rounding."""
    return np.rint(np.asarray(s) * FS)


def places():
    """Positions from the archive's own channel list."""
    text = urllib.request.urlopen(URL + "BottomHydrophones/channels.yaml", timeout=60).read().decode()
    v = [float(l.strip()[1:]) for l in text.splitlines() if l.strip().startswith("- ")]
    return np.array(v[:21]).reshape(7, 3)


def pulses(x):
    h = sosfiltfilt(butter(3, [800, 4500], fs=FS, btype="bandpass", output="sos"), x); p = h * h
    e = uniform_filter1d(p, 128); fine = uniform_filter1d(p, 32)
    fl = np.repeat(median_filter(e[::160], 301), 160)[:len(e)]; fl = np.r_[fl, np.full(len(e) - len(fl), fl[-1])] + 1e-12
    out = []
    for i in np.flatnonzero((e == maximum_filter1d(e, 1601)) & (e > 4 * fl)):
        if i < 1600 or i > len(x) - 2400: continue
        m = i - 160 + fine[i - 160:i + 161].argmax(); b = np.flatnonzero(fine[m - 240:m + 1] < max(.25 * fine[m], 2 * fl[m]))
        out.append((m - 240 + b[-1] + 1 if len(b) else m - 240, 10 * np.log10(e[i] / fl[i])))
    return np.array(out).reshape(-1, 2)


def low(x, on):
    f = np.arange(321) * 25.; w = np.hanning(640); P = lambda a: abs(np.fft.rfft(x[a:a + 640] * w)) ** 2
    out = []
    for i in on.astype(int):
        d = np.maximum(P(i - 16) - P(i - 1100), 1e-12); out.append(10 * np.log10(d[(f > 700) & (f < 3500)].mean() / d[(f > 5000) & (f < 7500)].mean()))
    return np.array(out)


def match(ch, place, slack=.004):
    """Pulses of the first recorder with a partner on both others. Loudest partners win; one sound is used once."""
    a, b, c = ch; far = lambda i, j: np.linalg.norm(place[i] - place[j]) / C + slack
    G = np.linalg.pinv((place[[1, 2]] - place[0])[:, :2]); out = []
    for n, (t, lev) in enumerate(a):
        B = b[abs(b[:, 0] - t) <= far(0, 1) * FS]; K = c[abs(c[:, 0] - t) <= far(0, 2) * FS]
        for u in B:
            for v in K:
                d = np.array([u[0] - t, v[0] - t]) / FS
                if abs(d[1] - d[0]) <= far(1, 2) and np.linalg.norm(G @ d) * C <= 1.1: out.append((t / FS, *d, min(lev, u[1], v[1]), n))
    return np.array(out).reshape(-1, 5)


def voices(m, step=.006, wait=60.):
    """Greedy: a pulse joins the voice whose last delays are nearest. A pulse with several possible partners takes the one that joins the longest voice."""
    V = []; label = np.full(len(m), -1)
    for n in np.unique(m[:, 4]):
        k = np.flatnonzero(m[:, 4] == n); best = None
        for i in k:
            for j, v in enumerate(V):
                l = m[v[-1]]
                if samples(m[i, 0] - l[0]) <= samples(wait) and samples(abs(m[i, 1:3] - l[1:3]).max()) <= samples(step) and (best is None or len(v) > best[0]): best = len(v), j, i
        if best: V[best[1]].append(best[2]); label[best[2]] = best[1]
        else:
            for i in k: V.append([i]); label[i] = len(V) - 1
    return label


def lone(t, lev):
    """Which sounds of one voice are slow clicks. The first within 0.6 s counts. Of two sounds closer than 2 s the stronger
    counts; one with two or more others at least a quarter as strong (-6 dB) that close is a usual click."""
    t = samples(t); near2 = samples(2); k = np.flatnonzero(np.r_[True, np.diff(t) > samples(.6)]); near = (abs(t[k][:, None] - t[k]) < near2) & ~np.eye(len(k), dtype=bool)
    k = k[(near & (lev[k][None] >= lev[k][:, None] - 6)).sum(1) < 2]
    near = (abs(t[k][:, None] - t[k]) < near2) & ~np.eye(len(k), dtype=bool)
    return k[~(near & (lev[k][None] + 1e-6 * k[None] > lev[k][:, None] + 1e-6 * k[:, None])).any(1)]


def find(z, place):
    """Slow clicks of one file's pulse table: for each cluster, rows of time (s), two delays (s), level (dB), extra low energy (dB), voice.
    Matching loses clicks when other whales click. So each voice is filled: every pulse of the first recorder that has a
    partner at the voice's delay (10 ms) on at least one other recorder belongs to it, whatever its time."""
    out = {}
    for c, idx in CLUSTER.items():
        P = [z[f"p{i}"] for i in idx]; lows = z[f"low{idx[0]}"]; m = match(P, place[list(idx)]); m = m[np.lexsort((-m[:, 3], m[:, 4]))]
        lab = voices(m); rows = []; taken = []
        a = P[0][:, 0] / FS
        for v in sorted(np.unique(lab[lab >= 0]), key=lambda v: -(lab == v).sum()):
            q = m[lab == v]; k = lone(q[:, 0], q[:, 3])
            if len(k) < 5 or np.median(lows[q[k, 4].astype(int)]) < LOW: continue
            q = q[k]; s, u = P[0][:, 0], samples(q[:, :3]); n = np.flatnonzero((s > u[0, 0] - 30 * FS) & (s < u[-1, 0] + 30 * FS)); d = [np.interp(s[n], u[:, 0], u[:, j]) for j in (1, 2)]
            hit = sum(np.array([len(p) and abs(p[:, 0] - x - y).min() <= .010 * FS + 1e-7 for x, y in zip(s[n], e)], bool).astype(int) for p, e in zip(P[1:], d))
            n = n[hit > 0]; k = n[lone(a[n], P[0][n, 1])]
            if any(10 * len(np.intersect1d(k, o)) > 3 * len(k) for o in taken): continue      # the same whale found twice
            taken.append(k); rows += [(a[i], np.interp(a[i], q[:, 0], q[:, 1]), np.interp(a[i], q[:, 0], q[:, 2]), P[0][i, 1], lows[i], len(taken)) for i in k]
        out[c] = np.array(rows).reshape(-1, 6)
    return out


def sound(path):
    raw = subprocess.run(["flac", "-dcs", "--force-raw-format", "--endian=little", "--sign=signed", str(path)], stdout=subprocess.PIPE, check=True).stdout
    x = np.frombuffer(raw, "<i2").reshape(-1, 7); return [resample_poly(x[:, i].astype("f4"), 2, 25) for i in range(7)]


def table(out, name): return out / (name[:-5] + ".npz")


def intact(path, digest):
    """Whether a pulse table is there, whole, and made from the recording in our list."""
    try:
        with np.load(path) as z: return str(z["sha256"]) == digest
    except (OSError, EOFError, KeyError, ValueError, zipfile.BadZipFile): return False


def listed(path, part):
    with open(path) as f: return [(r["file"], r["sha256"]) for r in csv.DictReader(f) if r["part"] == part]


def scanned(jobs, out):
    """Stops unless every listed file has its table: a number from some of them is not the result."""
    bad = [n for n, digest in jobs if not intact(table(out, n), digest)]
    if bad or not jobs: sys.exit(f"{len(bad)} of {len(jobs)} files are not scanned (first: {(bad or ['no such part'])[0]}); run slow_groups_sound.py again")


def one(job):
    name, digest, out = job; done = table(out, name); p = out / name
    if intact(done, digest): return name, "have"
    try:
        for _ in range(4):
            subprocess.run(["curl", "-sf", "--retry", "5", "-o", str(p), URL + "BottomHydrophones/flac/" + name])
            if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == digest: break
        else: return name, "FAILED"
        x = sound(p); P = [pulses(y) for y in x]; part = done.with_suffix(".part.npz")      # a run cut off while writing leaves no table
        np.savez_compressed(part, seconds=len(x[0]) / FS, sha256=digest, **{f"p{i}": q for i, q in enumerate(P)}, **{f"low{i}": low(x[i], P[i][:, 0]) for i in (0, 4)})
        part.replace(done); return name, *map(len, P)
    except Exception as e: return name, "FAILED", repr(e)[:200]
    finally: p.unlink(missing_ok=True)


def scan(jobs, out, procs=1):
    out.mkdir(parents=True, exist_ok=True); todo = [(*j, out) for j in jobs]
    if procs == 1:
        for r in map(one, todo): print(*r, flush=True)
    else:
        with ProcessPoolExecutor(procs) as pool:
            for r in pool.map(one, todo): print(*r, flush=True)
    scanned(jobs, out)


def refusal(step, *args):
    try: step(*args)
    except SystemExit as e: return str(e.code)
    raise AssertionError(f"{step.__name__} accepted a partial set")


def broken_download_test():
    """Of two listed recordings one is missing at the source, a local folder: the scan must end with an error. The real scorer
    must refuse the real held-out list while tables are missing or from another recording. Those tables are empty stand-ins."""
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder); source = work / "BottomHydrophones/flac"; source.mkdir(parents=True); out = work / "out"
        raw = np.random.default_rng(2).integers(-900, 900, (200000 * 10, 7)).astype("<i2").tobytes()
        subprocess.run(["flac", "-s", "--force-raw-format", "--endian=little", "--sign=signed", "--channels=7", "--bps=16", "--sample-rate=200000",
                        "-o", str(source / "there.flac"), "-"], input=raw, check=True)
        jobs = [("there.flac", hashlib.sha256((source / "there.flac").read_bytes()).hexdigest()), ("gone.flac", "0" * 64)]
        with mock.patch.dict(globals(), URL=work.as_uri() + "/"):
            assert refusal(scan, jobs, out).startswith("1 of 2 files are not scanned (first: gone.flac)")
            scan(jobs[:1], out)                                             # with every file there it ends without an error
            assert refusal(scan, [("there.flac", "0" * 64)], out).startswith("1 of 1")      # another recording under the same name
        done = table(out, "there.flac"); done.write_bytes(done.read_bytes()[:-100]); assert refusal(scanned, jobs[:1], out).startswith("1 of 1")
        assert refusal(scanned, [], out)
        here = Path(__file__).resolve().parent; held = listed(here / "slow-groups-files.csv", "held")
        score = lambda path: subprocess.run([sys.executable, here / "slow_groups_score.py", out, path], capture_output=True, text=True)
        for n, digest in held[1:]: np.savez(table(out, n), sha256=digest)
        for n in (1, 2):
            r = score(here / "slow-groups-files.csv"); assert r.returncode and r.stderr.startswith(f"{n} of {len(held)} files are not scanned (first: {held[0][0]})"), r
            np.savez(table(out, held[1][0]), sha256="0" * 64)
        short = work / "short.csv"; short.write_text("".join((here / "slow-groups-files.csv").read_text().splitlines(True)[:-1]))
        r = score(short); assert r.returncode and "differs" in r.stderr, r
    print("self-test passes: a partial scan is refused by the scan and by the scorer")


def selftest():
    """Two whales in noise, one slow and one with usual clicks, on three recorders: the slow one comes back whole, the other not at all."""
    rng = np.random.default_rng(1); place = np.zeros((7, 3)); place[1, :2], place[2, :2] = (184, -210), (-75, -239)
    n = 200 * FS; x = [rng.normal(size=n).astype("f4") for _ in range(7)]; pulse = np.exp(-np.arange(160) / 40) * np.sin(2 * np.pi * 2500 * np.arange(160) / FS)
    slow_t = np.cumsum([20.3, 4.6, 4.6, 6.2, 4.6, 4.6, 9.2, 4.6, 4.6, 7.1, 4.6, 4.6]); usual = np.arange(10, 190, .83)
    for times, d, amp in ((slow_t, (0, .05, -.08), 9), (usual, (0, -.1, .06), 9)):
        for c, o in enumerate(d):
            for t in times: i = int((t + o) * FS); x[c][i:i + 160] += amp * pulse
    P = [pulses(y) for y in x]; z = {f"p{i}": q for i, q in enumerate(P)} | {f"low{i}": low(x[i], P[i][:, 0]) for i in (0, 4)}
    q = find(z, place)["A"]; best = max((q[q[:, 5] == v] for v in np.unique(q[:, 5])), key=len)
    assert len(best) >= len(slow_t) - 1 and all(abs(slow_t - t).min() < .01 for t in best[:, 0]), best
    assert len(q) == len(best), "usual clicks taken for slow ones"
    for first in rng.integers(0, 500 * FS, 300):         # exactly on a limit, wherever in the file: 6 ms and 60 s join, 2 s and 0.6 s are out
        row = lambda s, d, n: (s / FS, d / FS, d / FS, 20., n)
        assert len(set(voices(np.array([row(first, 960, 0), row(first + 5 * FS, 1056, 1), row(first + 65 * FS, 960, 2)])))) == 1
        assert len(set(voices(np.array([row(first, 960, 0), row(first + 5 * FS, 1057, 1)])))) == 2
        assert len(lone(np.array([first, first + 2 * FS]) / FS, np.array([20., 20.]))) == 2 and len(lone(np.array([first, first + 2 * FS - 1]) / FS, np.array([20., 20.]))) == 1
        assert list(lone(np.array([first, first + 9600]) / FS, np.array([20., 30.]))) == [0]
    print("self-test passes:", len(best), "of", len(slow_t), "slow clicks found, no usual click taken")


if __name__ == "__main__":
    if len(sys.argv) < 4: selftest(); broken_download_test(); sys.exit()
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    scan(listed(sys.argv[1], sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 1)
