"""Usage: python3 -s -E experiments/monterey_accuracy.py DATA_DIR STEP

Is the public Monterey sperm whale click table (S470O) right? A stratified sample of half-minutes from 2015 to 2018 is
heard again on MBARI's public sound (S470M). DATA_DIR/clicks_soldeg.csv is the pinned table. Steps, in this order:

reserve  writes monterey-accuracy-reserved.csv, the visits of 2019-2022 kept for later plans, from dates alone
draw     draws the published half-minutes by seed (add --pilot for the few used to set up the method). For a new sample add
         --fresh SEED: then no month without visits serves both the pilot and the main draw, as happened here
chances  writes monterey-accuracy-chances.csv from the table: how likely each half-minute was to be drawn, and what
         background of the main draw the pilot had used
fetch    streams their sound, finds clicks, keeps small numbered clips in DATA_DIR/clips (--procs N)
sheets   shuffles the marks to be judged, draws them under numbers alone and writes key and half-minutes to DATA_DIR. The
         published key stays as it is, and the step says whether the new one is the same
train    draws 24 pilot marks with their answers, planted clicks and empty moments only, to show a new judge first
pulses   added after the judging failed: what our finder and the table share without any judge, with a shifted control;
         needs the clips and DATA_DIR/raw, the authors' daily detections (see monterey_table_rule.py)
raw      fetches those daily detections, listed with their git hashes in monterey-accuracy-raw.txt, and keeps three columns
score    joins monterey-accuracy-marks.csv (number, one column per judge: click, unsure or no) to the published key and
         stops if that key was changed; no sound needed
test     breaks downloads on purpose, without network, and checks that a partial set is refused

If a download fails, fetch and raw end with an error; run them again to fill the gaps. The steps that read the sound or the
detections stop unless all of it is there. A half-minute that the archive does not hold is noted as such and is no gap.

Times after 2018 are cut to their date when the table is read. Needs numpy, scipy and matplotlib.
"""

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import http.client
import multiprocessing
import re
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from unittest import mock

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, resample_poly, sosfiltfilt, spectrogram

SEED = 470
HERE = Path(__file__).resolve().parent
LAST = dt.date(2018, 12, 10)  # the visit from 17 December 2018 runs on into January 2019 and is reserved whole
TOGETHER, BOUNDARY = 2, 6  # days: dates this close are one visit; the same across the turn of 2018
SPAN, MARGIN = 30, 6.0  # s
CLASSES = ("no visit", "silent", "1-9", "10-19", "20+")
PER = 3  # half-minutes per year, quarter of the day and class
FS = 50000  # Hz, after decimation from 256 kHz
BAND, LEVEL = (1400, 4000), 12.0  # Hz, the band of the table; dB of 0.5 ms of sound over the local noise
MERGE, SAME = 0.025, 0.030  # s: repeats of a click; a listed and an own click are one
START = 0.0047  # s from a listed time (the start of a box) to the peak of the click, median of the pilot
PLANTS, PLANT_DB = 40, (8.0, 22.0)
BLANKS = 50
AROUND, NEAR, SHEET = 4.0, 0.06, 12  # s on each side in the two pictures of a mark, marks per sheet
MATCHED = 0.3  # least correlation between the two recordings of a half-minute; all but one have 0.6 or more
JUDGES = ["judge3"], ["judge1"], ["judge2"], ["judge1", "judge2"]  # judge3 decides, see the note
STEPS = (12, 15, 18)  # dB, edges of the loudness groups
TABLE = "7c57ec6b599ea4409b9076fd798ace28fcb9fa067e61e8091e1a55955dd14904"  # SHA-256 of the pinned table
KEY = "3a130a79a13daa415b55c87055efa9940ff5c59b699287b19d483a2e37397085"  # SHA-256 of the key that the saved marks were made for
RAW = "https://raw.githubusercontent.com/woestreich/cachalot_seasonal/3b83f194c4cbd3851865e5a922436273975a0b54/data/BLED/"
LOW = "https://pacific-sound-16khz.s3.amazonaws.com/"
HIGH = "https://pacific-sound-256khz-{}.s3.us-west-2.amazonaws.com/"


def get(url, first=None, last=None, tries=6):
    ask = urllib.request.Request(url, headers={} if first is None else {"Range": f"bytes={first}-{last}"})
    for k in range(tries):
        try:
            with urllib.request.urlopen(ask, timeout=60) as f:
                return f.read()
        except (OSError, http.client.HTTPException):
            if k == tries - 1:
                raise
            time.sleep(2**k)


def table(data):
    """Every date in the table, and {date: seconds of the day} up to 2018 only."""
    days, clicks = set(), defaultdict(list)
    if hashlib.sha256((data / "clicks_soldeg.csv").read_bytes()).hexdigest() != TABLE:
        raise SystemExit("clicks_soldeg.csv is cut off or not the pinned table")
    with (data / "clicks_soldeg.csv").open() as f:
        next(f)
        for line in f:
            stamp = line.split(",")[3].strip('"')
            day = dt.date.fromisoformat(stamp[:10])
            days.add(day)
            if day <= LAST:
                h, m, s = (stamp[11:] or "0:0:0").split(":")
                clicks[day].append(int(h) * 3600 + int(m) * 60 + float(s))
    return sorted(days), {d: np.sort(t) for d, t in clicks.items()}


def visits(days, gap=TOGETHER):
    out = [[days[0]]]
    for a, b in zip(days, days[1:]):
        out[-1].append(b) if (b - a).days <= gap else out.append([b])
    return out


def reserve(data):
    """Visits of 2019-2022, and the one that crosses the turn of the year, from the dates alone."""
    days = table(data)[0]
    kept = [d for d in days if d > LAST]
    if min(kept) != dt.date(2018, 12, 17) or any(
        v[0] <= LAST and v[-1].year > 2018 for v in visits(days, BOUNDARY)
    ):
        raise SystemExit("the boundary visit is not where the plan says")
    rows = visits(kept)
    with (HERE / "monterey-accuracy-reserved.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["first", "last", "dates"])
        out.writerows([v[0], v[-1], " ".join(map(str, v))] for v in rows)
    print(len(rows), "visits,", len(kept), "dates reserved;", len(visits([d for d in days if d <= LAST])), "visits left")


def pools(data, seed=SEED):
    """{cell: its half-minutes}, the pilot visits, and the random state after drawing them."""
    days, clicks = table(data)
    rng = np.random.default_rng(seed)
    unit = {d: str(v[0]) for v in visits([d for d in days if d <= LAST]) for d in v}
    names = sorted(set(unit.values()))
    trial = set(rng.choice(names, 8, replace=False))
    every = [dt.date(2015, 8, 1) + dt.timedelta(i) for i in range((LAST - dt.date(2015, 8, 1)).days + 1)]
    cells = defaultdict(list)
    for d in every:
        u = unit.get(d, f"away {d:%Y-%m}")
        n = np.histogram(clicks.get(d, []), np.arange(0, 86401, SPAN))[0]
        kind = np.digitize(n, [1, 10, 20]) + 1 if d in unit else np.zeros(len(n), int)
        for i in range(1, len(n) - 1):
            cells[d.year, i * SPAN // 21600, kind[i]].append((u, d, i * SPAN, int(n[i])))
    return cells, trial, rng


def draw(data, pilot, fresh=None):
    """Half-minutes by year, quarter of the day and listed clicks, one per visit in a cell. Pilot visits are left out.
    In the published draw the pilot's background was not left out. In a fresh one it is, by month."""
    cells, trial, rng = pools(data, SEED if fresh is None else fresh)
    if fresh is not None:
        away = sorted({(year, q[0]) for (year, _, kind), some in cells.items() if kind == 0 for q in some})
        trial |= {rng.choice([u for y, u in away if y == year]) for year in sorted({y for y, _ in away})}
        rng = np.random.default_rng([fresh, pilot])
    rows = []
    for (year, block, kind), some in sorted(cells.items()):
        some = [q for q in some if (q[0] in trial) == pilot or (kind == 0 and fresh is None)]
        used = set()
        want = 1 if pilot else PER * 3  # spares follow, for half-minutes without sound
        for k in rng.permutation(len(some)):
            u, d, s, n = some[k]
            if u not in used and len(used) < want:
                used.add(u)
                rows.append([len(rows), u, d, s, year, block, CLASSES[kind], n, len(some), len(used)])
    with (data / f"draw{'-pilot' * pilot}.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow("id visit date second year block kind listed cell order".split())
        out.writerows(rows)
    print(len(rows), "half-minutes drawn,", len({r[1] for r in rows}), "visits or empty months")


def chance(sizes, k):
    """How likely each visit is to be among the first k different ones (up to 3) when half-minutes are drawn at random."""
    p = np.array(sizes, float) / np.sum(sizes)
    if len(p) <= k:
        return np.ones(len(p))
    out = p.copy()
    if k > 1:
        second = p / (1 - p)
        out += p * (second.sum() - second)
    if k > 2:
        rest = 1 - p[:, None] - p[None]
        np.fill_diagonal(rest, np.inf)
        both = p[:, None] * p[None] / (1 - p[:, None]) / rest
        out += p * (both.sum() - both.sum(0) - both.sum(1))
    return out


def chances(data):
    """One row per half-minute of the key or the sample. A cell takes one half-minute per visit, so one of a long visit is
    less likely to be drawn than one of a short visit. Visits skipped for want of sound are not allowed for."""
    cells, trial, _ = pools(data)
    draws = {}
    for name in ("draw", "draw-pilot"):
        with (data / f"{name}.csv").open() as f:
            draws[name] = list(csv.DictReader(f))
    pilot = [r for r in draws["draw-pilot"] if r["kind"] == CLASSES[0]]
    sample, clips = saved("windows"), {r["clip"] for r in saved("key")}
    held = Counter((r["year"], r["block"], r["kind"]) for r in sample)
    drawn = {r["id"]: r for r in draws["draw"]}
    if any(any(drawn[w["id"]][c] != w[c] for c in ("visit", "date", "second", "cell")) for w in sample):
        raise SystemExit("draw.csv is not the published draw")
    rows = []
    for i in sorted({w["id"] for w in sample} | clips, key=int):
        r = drawn[i]
        kind = CLASSES.index(r["kind"])
        size = Counter(q[0] for q in cells[int(r["year"]), int(r["block"]), kind] if kind == 0 or q[0] not in trial)
        units = sorted(size)
        p = chance([size[u] for u in units], held[r["year"], r["block"], r["kind"]])[units.index(r["visit"])]
        seen = next((word for word, same in (("moment", ("date", "second")), ("date", ("date",)), ("month", ("visit",)))
                     if any(all(q[c] == r[c] for c in same) for q in pilot)), "") if kind == 0 else ""
        rows.append([i, len(units), size[r["visit"]], f"{p:.6g}", f"{p / size[r['visit']]:.6g}", seen])
    with (HERE / "monterey-accuracy-chances.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow("id visits size visit_chance chance pilot".split())
        out.writerows(rows)
    print(len(rows), "half-minutes; background shared with the pilot:", dict(Counter(r[-1] for r in rows if r[-1])))


def saved(name):
    with (HERE / f"monterey-accuracy-{name}.csv").open() as f:
        return list(csv.DictReader(f))


def pcm(url, start, seconds):
    """Samples of a public WAV file from start (s) on, and its rate. 24 or 16 bit, one channel."""
    head, k, form = get(url, 0, 4095), 12, b""
    while head[k : k + 4] != b"data":  # chunk by chunk: the word "data" also stands in the files' own description
        size = int.from_bytes(head[k + 4 : k + 8], "little")
        if head[k : k + 4] == b"fmt ":
            form = head[k + 8 : k + 8 + size]
        k += 8 + size + size % 2
    first, channels = k + 8, int.from_bytes(form[2:4], "little")
    rate, width = int.from_bytes(form[4:8], "little"), int.from_bytes(form[14:16], "little") // 8
    if channels != 1 or width not in (2, 3):
        raise ValueError(f"{channels} channels of {width} bytes in {url}")
    a = first + int(start * rate) * width
    raw = np.frombuffer(get(url, a, a + int(seconds * rate) * width - 1), "u1").reshape(-1, width)
    x = raw[:, -1].astype("i1").astype(np.int32) << 8 * (width - 1)
    for i in range(width - 1):
        x |= raw[:, i].astype(np.int32) << 8 * i
    return x.astype(np.float32), rate


def names(day):
    """[(start, address)] of the 256 kHz files of a day and the evening before."""
    out = []
    for d in (day - dt.timedelta(1), day):
        base, mark = HIGH.format(d.year), ""
        while True:
            page = get(f"{base}?list-type=2&prefix={d:%m}/MARS_{d:%Y%m%d}_&start-after={mark}").decode()
            keys = re.findall(r"<Key>([^<]+\.wav)</Key>", page)
            out += [(dt.datetime.strptime(k[-19:-4], "%Y%m%d_%H%M%S"), base + k) for k in keys]
            if "<IsTruncated>true" not in page or not keys:
                break
            mark = keys[-1]
    return sorted(out)


def loudness(x):
    """dB of 0.5 ms of sound over the local noise, in the band of the table."""
    y = sosfiltfilt(butter(4, BAND, "bandpass", fs=FS, output="sos"), x).astype(np.float32)
    e, half = uniform_filter1d(y**2, 25), FS // 2
    n = len(e) // half
    noise = np.maximum(np.median(e[: n * half].reshape(n, half), axis=1), 1e-9)
    return 10 * np.log10(np.maximum(e, 1e-9) / np.interp(np.arange(len(e)), (np.arange(n) + 0.5) * half, noise))


def finder(x):
    """Our clicks: seconds and dB. The loudest within MERGE stays."""
    db = loudness(x)
    peaks, _ = find_peaks(db, height=LEVEL, distance=int(MERGE * FS))
    return np.column_stack([peaks / FS, db[peaks]])


def shift(a, b):
    """Seconds by which the time of b runs ahead of a (both 16 kHz), and the correlation there."""
    f = butter(4, (1000, 6000), "bandpass", fs=16000, output="sos")
    a, b = (sosfiltfilt(f, q - q.mean()) for q in (a, b))
    n = len(a) + len(b)
    r = np.fft.irfft(np.fft.rfft(b, n) * np.conj(np.fft.rfft(a, n)), n)
    k = int(np.abs(r).argmax())
    return (k - n * (k > n // 2)) / 16000, float(np.abs(r[k]) / np.sqrt((a @ a) * (b @ b)))


def moment(row):
    return f"{row['date']} {row['second']}"


def intact(path, row):
    """Whether the clip of a drawn half-minute is there and was made for it, or the archive is known not to hold it."""
    try:
        if (none := path.with_suffix(".none")).exists():
            return none.read_text().startswith(moment(row) + ": ")
        with np.load(path) as z:
            return str(z["moment"]) == moment(row)
    except (OSError, EOFError, KeyError, ValueError, zipfile.BadZipFile):
        return False


def wanted(data, pilot):
    """[(clip, row)] of the half-minutes to fetch: three of each cell and one or two spares."""
    with (data / f"draw{'-pilot' * pilot}.csv").open() as f:
        rows = [r | {"set": "p" * pilot} for r in csv.DictReader(f)]
    rows = [r for r in rows if int(r["order"]) <= PER + 1 + (r["kind"] == CLASSES[0])]
    return [(data / "clips" / f"{r['id']}{r['set']}.npz", r) for r in rows]


def complete(data, pilot):
    """Stops unless every wanted half-minute is there: a spare must replace silence, never a broken download."""
    jobs = wanted(data, pilot)
    bad = [path.stem for path, row in jobs if not intact(path, row)]
    if bad or not jobs:
        raise SystemExit(f"{len(bad)} of {len(jobs)} half-minutes are missing (first: {(bad or ['none drawn'])[0]}); run fetch{' --pilot' * pilot} again")


def fetch_one(job):
    """Keeps the clip of one half-minute, or a note that the archive has no such sound. A failure leaves neither."""
    out, row = job
    if intact(out, row):
        return out.stem, "there"

    def absent(why):
        out.with_suffix(".none").write_text(f"{moment(row)}: {why}")
        return out.stem, why

    out.with_suffix(".none").unlink(missing_ok=True)
    day, start = dt.date.fromisoformat(row["date"]), int(row["second"]) - MARGIN
    long = SPAN + 2 * MARGIN
    try:
        low, rate = pcm(f"{LOW}{day:%Y/%m}/MARS-{day:%Y%m%d}T000000Z-16kHz.wav", start, long)
        at = dt.datetime.combine(day, dt.time()) + dt.timedelta(seconds=start)
        held = [q for q in names(day) if q[0] <= at]
        if not held:
            return absent("no 256 kHz file")
        begun, url = held[-1]
        into = (at - begun).total_seconds()
        x, fast = pcm(url, into, long)
    except urllib.error.HTTPError as e:
        return absent(str(e)) if e.code in (404, 416) else (out.stem, f"FAILED {e}")  # no such file, or it ends before
    except (OSError, ValueError, http.client.HTTPException) as e:
        return out.stem, f"FAILED {e!r}"
    if rate != 16000 or fast != 256000 or len(x) < long * fast or len(low) < long * rate:
        return absent("file ends")
    if np.mean(low == low[0]) > 0.01 or low.std() == 0:
        return absent("no sound")
    ahead, fit = shift(low, resample_poly(x, 1, 16))
    x = resample_poly(x, 25, 128).astype(np.float32)
    part = out.with_suffix(".part")
    with part.open("wb") as f:
        np.savez(f, x=x, shift=ahead, fit=fit, clicks=finder(x), start=start, url=url, moment=moment(row))
    part.rename(out)
    return out.stem, f"shift {ahead:.4f} fit {fit:.2f}"


def each(work, jobs, procs):
    if procs == 1:
        yield from map(work, jobs)
    else:
        with multiprocessing.Pool(procs) as pool:
            yield from pool.imap_unordered(work, jobs)


def fetch(data, pilot, procs):
    (data / "clips").mkdir(exist_ok=True)
    for name, note in each(fetch_one, wanted(data, pilot), procs):
        print(name, note, flush=True)
    complete(data, pilot)


def listed():
    """[(git hash, name)] of the authors' daily detections up to 10 December 2018."""
    return [line.split() for line in (HERE / "monterey-accuracy-raw.txt").read_text().splitlines()]


def kept(data, name):
    return data / "raw" / name.replace(".wav.Table01.txt", ".tsv.gz")


def detections(data):
    """{date: file} of the daily detections, only if every listed one is there. Each file names its source in its first line."""
    out, bad = {}, []
    for digest, name in listed():
        path = kept(data, name)
        try:
            with gzip.open(path, "rt") as f:
                whole = f.readline() == f"# {digest}\n"
        except (OSError, EOFError):
            whole = False
        if whole:
            out[dt.datetime.strptime(name[5:13], "%Y%m%d").date()] = path
        else:
            bad.append(name)
    if bad:
        raise SystemExit(f"{len(bad)} of {len(bad) + len(out)} daily detections are missing (first: {bad[0]}); run raw again")
    return out


def raw_one(job):
    """Begin, end and occupancy of the spectrogram rows of one day, if the file is the listed one."""
    data, digest, name = job
    try:
        text = get(f"{RAW}{name[5:9]}/{name}")
    except (OSError, http.client.HTTPException) as e:
        return name, f"FAILED {e!r}"
    if hashlib.sha1(b"blob %d\0" % len(text) + text).hexdigest() != digest:
        return name, "FAILED: not the listed content"
    rows = [q for q in (line.split("\t") for line in text.decode().splitlines()) if len(q) > 7 and q[1].startswith("Spectrogram")]
    part = kept(data, name).with_suffix(".part")
    with gzip.open(part, "wt") as f:
        f.write(f"# {digest}\n" + "".join(f"{q[3]}\t{q[4]}\t{q[7]}\n" for q in rows))
    part.rename(kept(data, name))
    return name, f"{len(rows)} rows"


def raw(data, procs):
    (data / "raw").mkdir(exist_ok=True)
    for name, note in each(raw_one, [(data, *q) for q in listed()], procs):
        print(name, note, flush=True)
    detections(data)


def template(data):
    """Waveforms of the loudest pilot clicks, one per half-minute, to plant."""
    found = []
    for path in sorted((data / "clips").glob("*p.npz")):
        with np.load(path) as z:
            c = z["clicks"]
            c = c[(c[:, 0] > 1) & (c[:, 0] < 40)]
            if len(c) and c[:, 1].max() > 18:
                p = int(c[c[:, 1].argmax(), 0] * FS)
                w = sosfiltfilt(butter(4, 800, "highpass", fs=FS, output="sos"), z["x"])[p - 150 : p + 600]
                found.append(w * np.hanning(750) ** 0.1)
    return found


def plant(x, wave, rng):
    """A train of one pilot click, 0.45-1.9 s apart with 5% jitter, at a drawn loudness. Returns sound, a time, the dB."""
    x, pace = x.copy(), np.exp(rng.uniform(np.log(0.45), np.log(1.9)))
    want, t = rng.uniform(*PLANT_DB), [rng.uniform(1, 2)]
    while t[-1] < 40:
        t.append(t[-1] + pace * rng.normal(1, 0.05))
    alone = np.zeros(len(x), np.float32)
    at = (np.array(t[:-1]) * FS).astype(int)
    for p in at:
        alone[p - 150 : p + 600] += wave
    band = butter(4, BAND, "bandpass", fs=FS, output="sos")
    peak = uniform_filter1d(sosfiltfilt(band, alone) ** 2, 25).max()
    noise = np.median(uniform_filter1d(sosfiltfilt(band, x) ** 2, 25))
    x += alone * np.sqrt(10 ** (want / 10) * noise / peak)
    inside = at[(at > MARGIN * FS) & (at < (MARGIN + SPAN) * FS)]
    return x, rng.choice(inside) / FS, want


def picture(axes, x, db, t):
    """Left: 8 s around the mark, sound up to 12 kHz and above it the loudness trace, 0 to 20 dB. Right: 120 ms."""
    for ax, half, n, top in ((axes[0], AROUND, 256, 12), (axes[1], NEAR, 200, 8)):
        a = int((t - half) * FS)
        b = a + round(2 * half * FS)
        f, s, p = spectrogram(x[a:b], FS, nperseg=n, noverlap=n // 2 if half > 1 else n - 10, nfft=512)
        p = 10 * np.log10(p + 1e-9)
        p -= np.median(p, 1, keepdims=True)
        if half > 1:  # the loudest of neighbouring columns, or short clicks vanish between pixels
            k = p.shape[1] // 520
            p, s = p[:, : 520 * k].reshape(len(f), 520, k).max(2), s[: 520 * k].reshape(520, k).mean(1)
            line = db[a:b].reshape(800, -1).max(1)
            ax.plot((np.arange(800) + 0.5) / 100 - half, 12.3 + np.clip(line, 0, 20) * 0.3, color="black", lw=0.8)
            ax.axhline(12.3 + LEVEL * 0.3, color="grey", lw=0.4)
        f, p = f[f <= 1000 * top], p[f <= 1000 * top]
        ax.pcolormesh(s - half, f / 1000, p, vmin=5 if half > 1 else 0, vmax=22, cmap="magma", rasterized=True)
        high = 18.5 if half > 1 else top
        ax.set_ylim(0.3, high)
        ax.set_xlim(-half, half)
        ax.plot([0], [0.3], "^", color="red", ms=9, clip_on=False)
        ax.plot([0], [high], "v", color="red", ms=9, clip_on=False)
        ax.tick_params(labelsize=6)


def collect(data, pilot):
    """The marks to judge: number, kind, clip, time in the clip, dB, and what the table and our finder have there."""
    rng = np.random.default_rng(SEED + 1)
    clicks = table(data)[1]
    items, windows, held, spare = [], [], defaultdict(int), []
    for r in csv.DictReader((data / f"draw{'-pilot' * pilot}.csv").open()):
        path = data / "clips" / f"{r['id']}{'p' * pilot}.npz"
        cell = (r["year"], r["block"], r["kind"])
        if not path.exists():
            continue
        if held[cell] >= (1 if pilot else PER):
            spare += [path] * (r["kind"] == CLASSES[0])
            continue
        held[cell] += 1
        with np.load(path) as z:
            db, ahead, start, own = loudness(z["x"]), float(z["shift"]), float(z["start"]), z["clicks"]
            fit = float(z["fit"])
        t = clicks.get(dt.date.fromisoformat(r["date"]), np.array([]))
        t = t[(t >= int(r["second"])) & (t < int(r["second"]) + SPAN)] - start + ahead + START
        own = own[(own[:, 0] >= MARGIN + ahead) & (own[:, 0] < MARGIN + SPAN + ahead)]
        own = own[(own[:, 0] > AROUND) & (own[:, 0] < len(db) / FS - AROUND)]
        t = t[(t > AROUND) & (t < len(db) / FS - AROUND)]
        gap = np.abs(own[:, 0][:, None] - t[None]) if len(t) else np.full((len(own), 1), 9.0)
        extra = own[gap.min(1) > SAME]
        both = [own[k, 0] - u for u in t if len(own) and abs(own[(k := np.abs(own[:, 0] - u).argmin()), 0] - u) <= SAME]
        near = lambda u: float(db[int((u - 0.015) * FS) : int((u + 0.015) * FS)].max())
        windows.append([*r.values(), len(t), len(own), len(extra), len(both), f"{ahead:.4f}", f"{fit:.2f}"])
        windows[-1] += [" ".join(f"{1000 * v:.1f}" for v in both)]
        for kind, some in (("listed", t), ("own", extra[:, 0])):
            if len(some):
                u = float(rng.choice(some))
                items.append([kind, path.stem, u, near(u)])
        if rng.random() < BLANKS / 240:
            for u in rng.uniform(MARGIN + 1, MARGIN + SPAN - 1, 50):
                if all(np.abs(q - u).min(initial=9) > 0.1 for q in (own[:, 0], t)):
                    items.append(["blank", path.stem, float(u), near(u)])
                    break
    for k, path in enumerate((spare * 3)[: 6 if pilot else PLANTS]):
        items.append(["planted", path.stem, k, 0.0])
    return [items[i] for i in rng.permutation(len(items))], windows


def sheets(data, pilot):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    complete(data, pilot)
    complete(data, True)  # the planted clicks come from the pilot
    items, windows = collect(data, pilot)
    waves, rng = template(data), np.random.default_rng(SEED + 2)
    out = data / f"sheets{'-pilot' * pilot}"
    out.mkdir(exist_ok=True)
    for s in range(0, len(items), SHEET):
        fig, axes = plt.subplots(SHEET, 2, figsize=(17, 1.75 * SHEET), gridspec_kw={"width_ratios": [4, 1]})
        for k, item in enumerate(items[s : s + SHEET]):
            with np.load(data / "clips" / f"{item[1]}.npz") as z:
                x = z["x"]
            if item[0] == "planted":
                x, item[2], item[3] = plant(x, waves[item[2] % len(waves)], rng)
            picture(axes[k], x, loudness(x), item[2])
            axes[k, 0].set_ylabel(s + k + 1, fontsize=15, rotation=0, labelpad=18)
        for ax in axes[len(items[s : s + SHEET]) :].flat:
            ax.axis("off")
        fig.tight_layout(h_pad=0.4)
        fig.savefig(out / f"sheet{s // SHEET + 1:02d}.png", dpi=62)
        plt.close(fig)
    with (data / "monterey-accuracy-key.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("number kind clip second db".split())
        w.writerows([i + 1, q[0], q[1], f"{q[2]:.4f}", f"{q[3]:.1f}"] for i, q in enumerate(items))
    with (data / "monterey-accuracy-windows.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("id visit date second year block kind listed cell order table own extra both ahead fit offsets".split())
        w.writerows(windows)
    print(len(items), "marks on", -(-len(items) // SHEET), "sheets;", len(windows), "half-minutes;", len(waves), "waveforms")
    if not pilot:
        same = all((data / q).read_bytes() == (HERE / q).read_bytes() for q in ("monterey-accuracy-key.csv", "monterey-accuracy-windows.csv"))
        print("the published key:", "the saved marks belong to these pictures" if same else "NO, the saved marks do not belong to these pictures")


def train(data):
    """Two sheets of planted clicks (10 to 20 dB) and empty moments in pilot sound without whales, answers in the title."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    complete(data, True)
    rows = [r for r in csv.DictReader((data / "draw-pilot.csv").open()) if r["kind"] == CLASSES[0]]
    clips = [p for r in rows if (p := data / "clips" / f"{r['id']}p.npz").exists()]
    waves, rng, want = template(data), np.random.default_rng(SEED + 3), 0
    for s in range(2):
        fig, axes = plt.subplots(SHEET, 2, figsize=(17, 1.95 * SHEET), gridspec_kw={"width_ratios": [4, 1]})
        for k in range(SHEET):
            with np.load(clips[(s * SHEET + k) % len(clips)]) as z:
                x = z["x"]
            click = bool(rng.random() < 0.6)
            while click and not 10 <= want <= 20:
                y, t, want = plant(x, waves[rng.integers(len(waves))], rng)
            if not click:
                y, t, _ = plant(x, waves[rng.integers(len(waves))], rng)
                y, t = (y, t + 0.2) if rng.random() < 0.5 else (x, t)
            picture(axes[k], y, loudness(y), t)
            axes[k, 0].set_title(f"{'click, ' + format(want, '.0f') + ' dB' if click else 'no, an empty moment'}", fontsize=11)
            want = 0
        fig.tight_layout(h_pad=0.4)
        fig.savefig(data / f"train{s + 1}.png", dpi=62)
        plt.close(fig)


def pulses(data):
    """Listed clicks our finder has, against the same clicks moved by 0.2-0.4 s, and our pulses the table and the raw
    detections have, by class and loudness. Writes one row per half-minute, prints totals with limits by visit."""
    rng, rows = np.random.default_rng(SEED + 4), []
    clicks, daily = table(data)[1], detections(data)
    complete(data, False)
    if other := [w["id"] for w in saved("windows") if not intact(data / "clips" / f"{w['id']}.npz", w)]:
        raise SystemExit(f"{len(other)} clips are not of the published draw (first: {other[0]})")
    for w in saved("windows"):
        if float(w["fit"]) < MATCHED:
            continue
        with np.load(data / "clips" / f"{w['id']}.npz") as z:
            own = z["clicks"]
        day, second = dt.date.fromisoformat(w["date"]), int(w["second"])
        own = own + [second - MARGIN - float(w["ahead"]) - START, 0]  # on the clock of the table
        inside = own[(own[:, 0] >= second) & (own[:, 0] < second + SPAN)]
        t = clicks.get(day, np.array([]))
        part = t[(t >= second) & (t < second + SPAN)]
        raw = np.loadtxt(daily[day], ndmin=2, delimiter="\t")[:, 0] if day in daily else np.array([])
        has = lambda some, u: np.array([np.abs(some - q).min(initial=9) <= SAME for q in u], bool)
        moved = part + rng.uniform(0.2, 0.4, len(part)) * rng.choice([-1, 1], len(part))
        row = [w["id"], w["visit"], w["year"], w["kind"], len(part), has(own[:, 0], part).sum(), has(own[:, 0], moved).sum()]
        for a, b in zip(STEPS, (*STEPS[1:], 99)):
            u = inside[(inside[:, 1] >= a) & (inside[:, 1] < b), 0]
            row += [len(u), has(t, u).sum(), has(raw, u).sum()]
        rows.append(row)
    head = "id visit year kind listed found moved".split() + [f"{n}{a}" for a in STEPS for n in ("own", "listed", "raw")]
    with (HERE / "monterey-accuracy-pulses.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(head)
        out.writerows(rows)
    column = {h: np.array([r[i] for r in rows]) for i, h in enumerate(head)}

    def share(top, bottom, use):
        units = defaultdict(lambda: np.zeros(2))
        for u, a, b in zip(column["visit"][use], column[top][use], column[bottom][use]):
            units[u] += (a, b)
        v = np.array(list(units.values()))
        some = v[rng.integers(0, len(v), (2000, len(v)))].sum(1)
        low, high = np.nanpercentile(some[:, 0] / np.maximum(some[:, 1], 1), [2.5, 97.5])
        a, b = v.sum(0)
        return f"{a:.0f}/{b:.0f} = {a / max(b, 1):.2f} ({low:.2f} to {high:.2f})"

    whole = np.ones(len(rows), bool)
    print("listed clicks where our finder has a pulse:", share("found", "listed", whole))
    print("the same moved by 0.2-0.4 s:", share("moved", "listed", whole))
    for y in ("2015", "2016", "2017", "2018"):
        print(" ", y, share("found", "listed", column["year"] == y))
    for a in STEPS:
        print(f"our pulses of {a} dB or more, up to the next step:")
        for k in CLASSES:
            use = column["kind"] == k
            print(f"  {k}: {column[f'own{a}'][use].sum() / use.sum():.1f} per half-minute, listed", end=" ")
            print(share(f"listed{a}", f"own{a}", use), "| raw detections", share(f"raw{a}", f"own{a}", use))


def real(marks, loose=False):
    """A mark is a click when the judges' mean is 0.75 or more: click 1, unsure 0.5, no 0. Loose: 0.5 is enough."""
    return np.mean([{"click": 1, "unsure": 0.5, "no": 0}[m] for m in marks]) >= (0.5 if loose else 0.75)


def rates(rows, pick=lambda q: True):
    """Weighted share of listed clicks that are real, and of real clicks that are listed. rows: visit, weight, listed
    clicks, their mark (real, dB) or None, unlisted own clicks, their mark."""
    right = total = missed = 0.0
    for _, w, n, a, m, b in rows:
        if a and pick(a[1]):
            total += w * n
            right += w * n * a[0]
        if b and pick(b[1]):
            missed += w * m * b[0]
    return right / total if total else np.nan, right / (right + missed) if right + missed else np.nan


def limits(rows, pick=lambda q: True, times=2000):
    """95% limits when whole visits are drawn again."""
    units = defaultdict(list)
    for r in rows:
        units[r[0]].append(r)
    units, rng = list(units.values()), np.random.default_rng(SEED)
    draws = [rates([r for k in rng.integers(0, len(units), len(units)) for r in units[k]], pick) for _ in range(times)]
    return np.nanpercentile(draws, [2.5, 97.5], axis=0).T


def marked(judges):
    """The published key with the marks of these judges, only if it is the key they were made for."""
    if hashlib.sha256((HERE / "monterey-accuracy-key.csv").read_bytes()).hexdigest() != KEY:
        raise SystemExit("monterey-accuracy-key.csv is not the key that the saved marks belong to")
    key, marks = saved("key"), {r["number"]: [r[j] for j in judges] for r in saved("marks")}
    if [r["number"] for r in key] != list(marks):
        raise SystemExit("key and marks do not have the same numbers")
    return key, marks


def score(judges, loose=False):
    """The result by the marks of these judges. Half-minutes whose two clocks could not be matched are left out."""
    key, marks = marked(judges)
    windows = [w for w in saved("windows") if float(w["fit"]) >= MATCHED]
    spoilt = {w["id"] for w in saved("windows")} - {w["id"] for w in windows}
    key = [r for r in key if r["clip"] not in spoilt]
    marks = {r["number"]: marks[r["number"]] for r in key}
    print(f"\n== {' and '.join(judges)}{', unsure counted as click' if loose else ''}; {len(spoilt)} half-minutes left out")
    by, flags = defaultdict(dict), {}
    tally = defaultdict(lambda: defaultdict(int))
    for r in key:
        tally[r["kind"]][" ".join(marks[r["number"]])] += 1
        flags[r["number"]] = real(marks[r["number"]], loose)
        by[r["clip"]][r["kind"]] = (flags[r["number"]], float(r["db"]))
    for kind, some in sorted(tally.items()):
        print(kind, dict(sorted(some.items())))
    loud = [flags[r["number"]] for r in key if r["kind"] == "planted" and float(r["db"]) >= LEVEL]
    faint = [flags[r["number"]] for r in key if r["kind"] == "planted" and float(r["db"]) < LEVEL]
    blank = [flags[r["number"]] for r in key if r["kind"] == "blank"]
    print(f"planted at 12 dB or more: {sum(loud)}/{len(loud)}, fainter: {sum(faint)}/{len(faint)}; blank: {sum(blank)}/{len(blank)}")
    print("judging usable:", np.mean(loud) >= 0.8 and np.mean(blank) <= 0.05)
    drawn = defaultdict(int)
    for w in windows:
        drawn[w["year"], w["block"], w["kind"]] += 1
    rows = []
    for w in windows:
        weight, got = int(w["cell"]) / drawn[w["year"], w["block"], w["kind"]], by.get(w["id"], {})
        rows.append((w["visit"], weight, int(w["table"]), got.get("listed"), int(w["extra"]), got.get("own"), w))
    show = lambda name, some, pick=lambda q: True: print(
        f"{name}: {len(some)} half-minutes, {len({r[0] for r in some})} units,",
        *(
            f"{what} {100 * v:.0f}% ({100 * a:.0f} to {100 * b:.0f})"
            for what, v, (a, b) in zip(
                ("listed are real", "real are listed"),
                rates([r[:6] for r in some], pick),
                limits([r[:6] for r in some], pick),
            )
        ),
    )
    show("all", rows)
    for y in ("2015", "2016", "2017", "2018"):
        show(y, [r for r in rows if r[6]["year"] == y])
    for k in CLASSES:
        show(k, [r for r in rows if r[6]["kind"] == k])
    edges = [-99, *STEPS, 99]
    for a, b in zip(edges, edges[1:]):
        show(f"{a} to {b} dB", rows, lambda q, a=a, b=b: a <= q < b)
    for k in CLASSES[:2]:
        some = [r for r in rows if r[6]["kind"] == k]
        print(k, "with a real click of ours:", sum(bool(r[5] and r[5][0]) for r in some), "of", len(some))
    off = [np.array(w["offsets"].split(), float) for w in windows if w["offsets"]]
    each = np.concatenate(off) + 1000 * START
    print(f"listed time to our peak: {len(each)} clicks, median {np.median(each):.1f} ms, SD {each.std():.1f}, ", end="")
    print("5 to 95%:", *np.round(np.percentile(each, [5, 95]), 1))
    print("listed clicks that our finder has:", sum(map(len, off)), "of", sum(int(w["table"]) for w in windows))
    whole = np.array([float(w["ahead"]) for w in windows])
    print("daily 16 kHz file against 256 kHz file, s:", {float(a): int(b) for a, b in zip(*np.unique(whole.round(3), return_counts=True))})


def rescore():
    """Added after review: every half-minute weighted by its true chance of being drawn, and the two checks of the judging
    without background that the pilot had used."""
    odds = {r["id"]: r for r in saved("chances")}
    print("\n== Added after review: weights from the chance of being drawn, one half-minute per visit and cell")
    for judges, loose in (*((j, False) for j in JUDGES), (JUDGES[0], True)):
        key, marks = marked(judges)
        got = defaultdict(dict)
        for r in key:
            got[r["clip"]][r["kind"]] = (real(marks[r["number"]], loose), float(r["db"]))
        whole = saved("windows")
        windows = [w for w in whole if float(w["fit"]) >= MATCHED]
        cell = lambda w: (w["year"], w["block"], w["kind"])
        held, left = Counter(map(cell, whole)), Counter(map(cell, windows))
        rows = [
            (w["visit"], held[cell(w)] / left[cell(w)] / float(odds[w["id"]]["chance"]), int(w["table"]), got[w["id"]].get("listed"), int(w["extra"]), got[w["id"]].get("own"))
            for w in windows
        ]
        (a, b), ((c, d), (e, f)) = (100 * np.array(q) for q in (rates(rows), limits(rows)))
        print(f"{' and '.join(judges)}{', unsure counted as click' * loose}: listed are real {a:.0f}% ({c:.0f} to {d:.0f}), real are listed {b:.0f}% ({e:.0f} to {f:.0f})")
        for word, out in (("moment or date", ("moment", "date")), ("month", ("moment", "date", "month"))):
            use = [r for r in key if odds[r["clip"]]["pilot"] not in out]
            loud = [real(marks[r["number"]], loose) for r in use if r["kind"] == "planted" and float(r["db"]) >= LEVEL]
            blank = [real(marks[r["number"]], loose) for r in use if r["kind"] == "blank"]
            print(f"   without background of a {word} of the pilot: planted at 12 dB or more {sum(loud)}/{len(loud)}, blank {sum(blank)}/{len(blank)}")


def refusal(step, *args):
    try:
        step(*args)
    except SystemExit as e:
        return str(e.code)
    raise AssertionError(f"{step.__name__} accepted a partial set")


def test_draw():
    """The chance of being drawn against a simulated draw, and the weights it gives for a cell with one long visit."""
    rng, sizes = np.random.default_rng(0), [60, 25, 10, 4, 1]
    owner = np.repeat(np.arange(5), sizes)
    for k in (1, 2, 3):
        seen = np.zeros(5)
        for _ in range(20000):
            order = owner[rng.permutation(len(owner))]
            seen[order[np.sort(np.unique(order, return_index=True)[1])[:k]]] += 1
        assert np.abs(seen / 20000 - chance(sizes, k)).max() < 0.015, k
    some = [(str(u), n / c, 1, (u == 0, 20.0), 0, None) for u, (n, c) in enumerate(zip([98, 1, 1], chance([98, 1, 1], 3)))]
    assert abs(rates(some)[0] - 0.98) < 1e-9  # 98 good half-minutes of one visit, a bad one in each of two others

    days = [LAST - dt.timedelta(7 * i) for i in range(170)][::-1]
    with tempfile.TemporaryDirectory() as folder, mock.patch.dict(globals(), table=lambda _: (days, {d: np.array([50.0]) for d in days})):
        read = lambda name: {r["visit"] for r in csv.DictReader((Path(folder) / name).open())}
        for seed in range(2):
            draw(Path(folder), False, seed)
            draw(Path(folder), True, seed)
            assert not read("draw.csv") & read("draw-pilot.csv"), "a visit or month without visits in both"
    with tempfile.TemporaryDirectory() as folder:
        for name in ("key", "marks"):
            (Path(folder) / f"monterey-accuracy-{name}.csv").write_bytes((HERE / f"monterey-accuracy-{name}.csv").read_bytes())
        with mock.patch.dict(globals(), HERE=Path(folder)):
            marked(["judge3"])
            path = Path(folder) / "monterey-accuracy-key.csv"
            lines = path.read_text().splitlines(True)
            path.write_text("".join([lines[0], lines[2], lines[1], *lines[3:]]))
            assert "not the key" in refusal(marked, ["judge3"])


def self_test():
    """Made-up sound and detections, no network. A broken download must stop fetch, raw and every step that reads them."""
    rng, day = np.random.default_rng(0), dt.date(2016, 5, 4)

    def wav(rate, seconds):
        form = b"".join(n.to_bytes(k, "little") for n, k in ((1, 2), (1, 2), (rate, 4), (2 * rate, 4), (2, 2), (16, 2)))
        x = rng.normal(0, 500, rate * seconds).astype("<i2").tobytes()
        return b"RIFF" + bytes(4) + b"WAVEfmt " + (16).to_bytes(4, "little") + form + b"data" + len(x).to_bytes(4, "little") + x + bytes(4096)

    high = HIGH.format(2016)
    page = "<Key>05/MARS_20160504_000000.wav</Key>"
    web = {f"{LOW}2016/05/MARS-20160504T000000Z-16kHz.wav": wav(16000, 60), f"{high}05/MARS_20160504_000000.wav": wav(256000, 60)}
    broken = set()

    def fake(url, first=None, last=None, tries=6):
        if url in broken:
            raise http.client.IncompleteRead(b"")
        if "list-type" in url:
            return page.encode() if "20160504" in url else b""
        if url not in web or (first or 0) >= len(web[url]):
            raise urllib.error.HTTPError(url, 416 if url in web else 404, "not there", None, None)
        return web[url][first : None if last is None else last + 1]

    with tempfile.TemporaryDirectory() as folder, mock.patch.dict(globals(), get=fake):
        data = Path(folder)
        for name in ("draw.csv", "draw-pilot.csv"):  # one half-minute, one on a day without a file, one past the end
            rows = [(0, day, 6), (1, "2016-05-06", 6), (2, day, 600)]
            (data / name).write_text("id,date,second,kind,order\n" + "".join(f"{i},{d},{s},silent,1\n" for i, d, s in rows))
        broken.add(f"{high}05/MARS_20160504_000000.wav")
        for step in ((fetch, data, False, 1), (sheets, data, False)):
            assert refusal(*step).startswith("1 of 3 half-minutes are missing (first: 0)"), step
        assert refusal(train, data).startswith("3 of 3")
        broken.clear()
        fetch(data, False, 1)  # with every download whole it ends without an error; silence of the archive is no gap
        assert sorted(p.name for p in (data / "clips").iterdir()) == ["0.npz", "1.none", "2.none"]
        clip = data / "clips" / "0.npz"
        clip.write_bytes(clip.read_bytes()[:-100])
        assert refusal(sheets, data, False).startswith("1 of 3")
        (data / "draw.csv").write_text(f"id,date,second,kind,order\n1,{day},6,silent,1\n")  # a clip or note of another draw
        assert refusal(sheets, data, False).startswith("1 of 1")
        (data / "clicks_soldeg.csv").write_text("cut off")
        assert refusal(table, data).startswith("clicks_soldeg.csv is cut off")

        text = b"1\tSpectrogram 1\t1\t0.5\t0.6\t0\t0\t1.0\n2\tWaveform 1\t1\t0.5\t0.6\t0\t0\t1.0\n"
        some = [(hashlib.sha1(b"blob %d\0" % len(text) + text).hexdigest(), f"MARS-2016050{k}T000000Z-16kHz.wav.Table01.txt") for k in (4, 5)]
        web.update({f"{RAW}2016/{some[0][1]}": text, f"{RAW}2016/{some[1][1]}": text[:-9]})  # the second is cut off
        with mock.patch.dict(globals(), listed=lambda: some):
            assert refusal(raw, data, 1).startswith("1 of 2 daily detections are missing (first: MARS-20160505")
            web[f"{RAW}2016/{some[1][1]}"] = text
            raw(data, 1)
            assert np.loadtxt(detections(data)[day], ndmin=2, delimiter="\t").tolist() == [[0.5, 0.6, 1.0]]
        assert refusal(detections, data).startswith("1197 of 1197")
    test_draw()
    print("self-test passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("step", choices=("reserve", "draw", "chances", "fetch", "sheets", "train", "raw", "pulses", "score", "test"))
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--fresh", type=int, metavar="SEED", help="with draw: a new sample instead of the published one")
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    if a.step == "fetch":
        fetch(a.data, a.pilot, a.procs)
    elif a.step == "score":
        for judges in JUDGES:
            score(judges)
        score(JUDGES[0], True)
        rescore()
    elif a.step == "pulses":
        pulses(a.data)
    elif a.step == "raw":
        raw(a.data, a.procs)
    elif a.step == "test":
        self_test()
    elif a.step == "train":
        train(a.data)
    elif a.step == "sheets":
        sheets(a.data, a.pilot)
    elif a.step == "draw":
        draw(a.data, a.pilot, a.fresh)
    elif a.step == "chances":
        chances(a.data)
    else:
        reserve(a.data)


if __name__ == "__main__":
    main()
