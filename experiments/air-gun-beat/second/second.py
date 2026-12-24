#!/usr/bin/env python3
import argparse
import csv
import hashlib
import io
import json
import math
import gzip
import re
import time
from collections import defaultdict
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import urlopen

import numpy as np
import soundfile as sf
from scipy import fft, ndimage, signal

BASE = 'https://storage.googleapis.com/'
BUCKET = 'noaa-passive-bioacoustic'
AUDIO = 'jasco/audio/jasco-esrf/'
DETECTIONS = 'jasco/products/detections/jasco-esrf/'
SEASONS = [('20150814', '20151107'), ('20160519', '20161114'), ('20170517', '20170720')]
WRONG = np.array([1., .71, .77, .83, .87, 1.15, 1.21, 1.29, 1.37])
SEED = 241223
FS = 250_000
SHOT_STEP = .020
CLICK_STEP = .001
EPS = np.finfo(np.float32).tiny
WORKERS = 2
PRIMARY = (('delay', 20), ('pause', 10))
PROBES = PRIMARY + tuple(('delay', ms) for ms in (5, 10, 15, 25, 30)) + tuple(('pause', pct) for pct in (2, 5, 15, 20))
DECISIONS = [
    'Select the first UTC file per deployment/hour before excluding 4,218 basenames; no replacements. Combine station 19 lists; omit one undated positive at 17. Seed 241223. Any cross-program rescore comes after this independent result.',
    'Fit fractionally aligned full cycles, then match from the steepest rise; check a trailing half-cycle separately. Use the largest folded rise within 0.3 s. Ambiguous shots qualify for neither exposure nor deaf donation.',
    'Use an oversampled, frequency-shifted analytic envelope and integrate at native window boundaries. Use nonoverlapping blocks and derive 1 ms power from 0.25 ms power. Use the final step’s background-subtracted contrast rather than the development table’s potentially different raw contrast.',
    'Missed clicks halve a permissible gap; a pause starts a new stretch at cost 5. Wobble uses effective intervals within stretches. Compare against the strongest of five independent scrambles.',
    'Rescale unwrapped phase for wrong periods. Use occupied delay bins; time a pause from the click before the gap, using the same local neighbours. Pool pause pairs.',
    'Refit injected variants independently, sharing donor/stage/arrival offset. For heard plants use 20 uniform offsets, shift subsequent clicks cumulatively, cut at 63.8 s and pool scores with 1/20 weight.',
    'Require 20 distinct other-date donors for both sides of that comparison only. Keep draws fixed for day deletion. Count contributing station-days across both roles, once per date/station; use the shot station for sign checks and exposed recordings for minimums.',
    'Report the older rule using today’s groups and errors but without the within-heard no gate and 40-day group gate. Exploratory grid: 5,10,15,20,25,30 ms and 2,5,10,15,20%.',
]


def rng(key):
    return np.random.default_rng(int.from_bytes(hashlib.sha256(str(key).encode()).digest()[:8], 'little') ^ SEED)


def get(url):
    for i in range(4):
        try:
            with urlopen(url, timeout=100) as response:
                return response.read()
        except OSError:
            if i == 3:
                raise
            time.sleep(2**i)


def gcs_list(prefix, delimiter=None):
    args = dict(prefix=prefix, fields='nextPageToken,prefixes,items(name)', maxResults=1000)
    if delimiter:
        args['delimiter'] = delimiter
    while True:
        page = json.loads(get(BASE + 'storage/v1/b/' + BUCKET + '/o?' + urlencode(args)))
        yield from page.get('prefixes', [])
        yield from (x['name'] for x in page.get('items', []))
        if 'nextPageToken' not in page:
            return
        args['pageToken'] = page['nextPageToken']


def object_data(name):
    return get(BASE + BUCKET + '/' + quote(name))


def presence_date(s):
    for fmt in ('%y,%b,%d', '%Y,%b,%d', '%Y-%m-%d', '%Y/%m/%d', '%m/%d/%Y', '%m/%d/%y', '%d-%b-%Y', '%d-%b-%y'):
        try:
            return datetime.strptime(s.strip(), fmt).strftime('%Y%m%d')
        except ValueError:
            pass
    raise ValueError(f'Unexpected presence date {s!r}')


def station_files(station):
    days = set()
    suffixes = ('19a', '19b') if station == 19 else (str(station),)
    for suffix in suffixes:
        files = [x for x in gcs_list(DETECTIONS + f'stn{suffix}/') if x.endswith('SpermWhale_Presence.csv')]
        if not files:
            raise RuntimeError(f'No presence data at station {suffix}')
        for name in files:
            for row in csv.reader(object_data(name).decode('utf-8-sig').splitlines()):
                if len(row) >= 2 and row[1].strip() == '1':
                    if row[0].strip().upper() in ('NA', ''):
                        print(f'Station {suffix}: ignoring an undated positive presence row', flush=True)
                        continue
                    days.add(presence_date(row[0]))
    days = {d for d in days if any(a <= d <= b for a, b in SEASONS)}
    chosen = {}
    for deployment in gcs_list(AUDIO + f'stn{station}/', '/'):
        if '.9.250000.' not in deployment:
            continue
        for name in gcs_list(deployment + 'audio/'):
            match = re.search(r'\.(\d{8})T(\d{6})Z\.flac$', name, re.I)
            if not match or match[1] not in days:
                continue
            key = deployment, match[1], match[2][:2]
            chosen[key] = min(chosen.get(key, name), name)
    print(f'Station {station}: {len(days)} presence dates; {len(chosen)} hourly candidates', flush=True)
    return [(name, station, day) for (_, day, _), name in sorted(chosen.items())]


def db(power):
    return 10 * np.log10(np.maximum(power, EPS))


def integrate_blocks(power, scale, native_step, native_n):
    # Integrate a baseband-power envelope, with output boundaries on the source sample grid.
    edges = np.arange(native_n // native_step + 1) * (native_step / scale)
    integ = np.empty(len(power) + 1)
    integ[0] = 0
    np.cumsum(power, dtype=np.float64, out=integ[1:])
    k = np.minimum(edges.astype(int), len(power) - 1)
    area = integ[k] + (edges - k) * power[k]
    return (np.diff(area) * (scale / native_step)).astype(np.float32)


def band(spectrum, n, lo, hi, native_step):
    bw = hi - lo
    freq_step = FS / n
    start, stop = math.ceil(lo / freq_step), math.floor(hi / freq_step) + 1
    center = (start + stop - 1) // 2
    idx = np.arange(start, stop)
    ramp = np.minimum(1., np.minimum(idx * freq_step - lo, hi - idx * freq_step) / (.1 * bw))
    taper = (.5 - .5 * np.cos(np.pi * ramp)).astype(np.float32)
    # Narrow frequency-shifted inverse; the carrier cancels when taking power.
    length = fft.next_fast_len(min(n, math.ceil(n * 4 * bw / FS)))
    baseband = np.zeros(length, dtype=np.complex64)
    baseband[(idx - center) % length] = spectrum[start:stop] * taper * (2 * length / n)
    wave = fft.ifft(baseband, overwrite_x=True, workers=1)
    power = wave.real**2 + wave.imag**2
    return integrate_blocks(power, n / length, native_step, n)


def match_shots(power):
    log_power = .5 * np.log(np.maximum(power, EPS)).astype(float)
    y = ndimage.uniform_filter1d(log_power, 5, mode='nearest')
    y = np.clip(y - np.median(y), -1, 3)
    y -= y.mean()
    count = len(y)
    if not np.any(y):
        return {'shot_status': 'absent', 'shot_times': [], 'shot_interval': None, 'shot_correlation': 0.}
    low, high = round(6/SHOT_STEP), round(16/SHOT_STEP)
    lags = np.arange(high + 1)
    ac = signal.correlate(y, y, method='fft')[count-1:count+high] / (count - lags)
    lag = low + np.argmax(ac[low:])
    if lag / 2 >= low:
        left = max(low, round(lag / 2) - 15)
        right = min(high, round(lag / 2) + 15)
        half = left + np.argmax(ac[left:right+1])
        if ac[half] > .8 * ac[lag]:
            lag = half
    if not low <= lag <= high or 4 * lag > count:
        return {'shot_status': 'uncertain', 'shot_times': [], 'shot_interval': None, 'shot_correlation': None}
    grid = np.arange(count)
    cycles = lambda p: np.interp((np.arange(int(count // p))[:, None] + np.arange(round(p)) / round(p)) * p, grid, y)
    best = None
    for p in lag + np.arange(-24, 25) / 4:
        mean = cycles(p).mean(axis=0)
        key = float(np.mean(mean**2))
        if best is None or key > best[0]:
            best = key, p, mean
    _, period, template = best
    onset = int(np.argmax(template - np.roll(template, 1)))
    reference = np.roll(template, -onset)
    rise = max(np.max(np.roll(reference, -k) - reference) for k in range(1, 16)) * (20 / np.log(10))
    times, whole, tail = [], [], []
    for guess in np.arange(onset * period / len(template), count - period / 2 + 20, period):
        starts = guess + np.arange(-20, 21)
        starts = starts[(starts >= 0) & (starts + period / 2 <= count)]
        if not len(starts):
            continue
        offsets = np.arange(len(reference)) * period / len(reference)
        # Compare on the same phase support so truncation does not pick the shift.
        full = guess + period <= count
        if full:
            starts = starts[starts + offsets[-1] <= count - 1]
        if not len(starts):
            continue
        offsets = offsets[offsets + starts.max() <= count - 1]
        if len(offsets) < len(reference) / 2:
            continue
        seg = np.interp(starts[:, None] + offsets, grid, y)
        seg -= seg.mean(axis=1, keepdims=True)
        ref = reference[:len(offsets)] - np.mean(reference[:len(offsets)])
        norms = np.linalg.norm(seg, axis=1) * np.linalg.norm(ref)
        cor = np.divide(seg @ ref, norms, out=np.zeros(len(seg)), where=norms > 0)
        chosen = np.argmax(cor)
        hit = float((starts[chosen] + .5) * SHOT_STEP + 1.)
        if full:
            whole.append(float(cor[chosen]))
            times.append(hit)
        elif cor[chosen] >= .40:
            tail.append(hit)
    median = float(np.median(whole)) if whole else 0.
    times.extend(tail)
    passed = median >= .65 and min(whole, default=0) >= .40 and rise >= 3 and len(times) >= 4
    return {'shot_status': 'present' if passed else 'absent' if median < .60 else 'uncertain',
            'shot_times': times if passed else [], 'shot_interval': float(period * SHOT_STEP),
            'shot_correlation': median, 'shot_min_correlation': min(whole, default=0), 'shot_rise_db': float(rise)}


def window_medians(power, width):
    blocks = power[:len(power)//width*width].reshape(-1, width)
    center = (np.arange(len(blocks)) + .5) * width - .5
    return center, np.median(blocks, axis=1)


def leak_score(power, times, period):
    center, levels = window_medians(power, 50)
    times = (np.asarray(times) - 1) / CLICK_STEP
    period = period / CLICK_STEP
    whole = times[times + period <= len(power)]
    if len(whole) < 3:
        return 0.
    phase = np.arange(round(period / 50)) * (period / round(period / 50)) + 25
    aligned = np.interp(whole[:, None] + phase, center, db(levels))
    smooth = ndimage.uniform_filter1d(np.median(aligned, axis=0), 5, mode='nearest')
    return float(np.max(np.abs(smooth - np.median(smooth))))


def clicks(power):
    center, levels = window_medians(power, 2000)
    background = np.interp(np.arange(len(power)), center, db(levels))
    height = db(power) - background
    idx = signal.find_peaks(height, height=7, distance=30)[0]
    if len(idx) > 400:
        idx = np.sort(idx[np.argpartition(height[idx], -400)[-400:]])
    return (idx + .5) * CLICK_STEP + 1, height[idx]


def chain(t, h):
    n = len(t)
    if not n:
        return 0., np.array([], dtype=int), np.array([])
    gain = np.minimum(h, 30) / 15
    score = np.full((n, n), -np.inf)
    step = np.full((n, n), np.nan)
    trace = np.full((n, n), -1, dtype=np.int16)
    edge = np.full(n, -1, dtype=np.int16)
    jump = np.full(n, -1, dtype=np.int16)
    reward = np.empty(n)
    left, right = np.searchsorted(t, t + .35), np.searchsorted(t, t + 2.2, side='right')
    prevleft = np.searchsorted(t, t - 2.2)
    pauseleft = np.searchsorted(t, t - 10)
    height_cost = np.minimum(.5 * ((h[:, None] - h) / 5)**2, 3)
    for i in range(n):
        entry = gain[i] - 1
        if pauseleft[i] < prevleft[i]:
            k = pauseleft[i] + np.argmax(reward[pauseleft[i]:prevleft[i]])
            after_pause = reward[k] + gain[i] - 5
            if after_pause > entry:
                entry, jump[i] = after_pause, k
        k = np.argmax(score[:i, i]) if i else -1
        if i and score[k, i] > entry:
            edge[i], reward[i] = k, score[k, i]
        else:
            reward[i] = entry
        js = np.arange(left[i], right[i])
        if not len(js):
            continue
        interval = t[js] - t[i]
        base = gain[js] - height_cost[i, js]
        best = entry + base
        best_step = interval.copy()
        predecessor = np.full(len(js), -1, dtype=np.int16)
        ks = np.flatnonzero(np.isfinite(score[:i, i]))
        if len(ks):
            previous = np.log(step[ks, i])[:, None]
            for factor, cost in ((1, 0), (2, 1.5)):
                effective = interval / factor
                dynamic = score[ks, i, None] - np.minimum(.5 * ((np.log(effective) - previous) / .10)**2, 4.)
                winners = np.argmax(dynamic, axis=0)
                candidate = dynamic[winners, np.arange(len(js))] + base - cost
                improve = (candidate > best) & (effective >= .35)
                best[improve], best_step[improve], predecessor[improve] = candidate[improve], effective[improve], ks[winners[improve]]
        score[i, js], step[i, js], trace[i, js] = best, best_step, predecessor
    j = int(np.argmax(reward))
    total, i = float(reward[j]), edge[j]
    path, intervals = [j], []
    while True:
        if i < 0:
            i = jump[j]
            if i < 0:
                break
            intervals.append(np.nan)
            prev = edge[i]
        else:
            intervals.append(step[i, j])
            prev = trace[i, j]
        path.append(i)
        j, i = i, prev
    return total, np.array(path[::-1]), np.array(intervals[::-1])


def find_whale(power, generator):
    t, h = clicks(power)
    if len(t) < 25:
        return None
    strength, idx, effective = chain(t, h)
    if len(idx) < 25 or t[idx[-1]] - t[idx[0]] <= 20:
        return None
    changes = np.abs(np.diff(np.log(effective)))
    changes = changes[np.isfinite(changes)]
    if not len(changes) or not .004 <= np.median(changes) <= .15:
        return None
    for _ in range(5):
        scramble = t + generator.uniform(-.5, .5, len(t))
        order = np.argsort(scramble)
        if strength < 1.5 * chain(scramble[order], h[order])[0]:
            return None
    return t[idx], h[idx]


def click_contrast(t, lower, upper):
    step = 63 / FS
    size = round(2 / step)
    idx = np.rint((t - 1) / step - .5).astype(int)
    scan = np.arange(-round(.004 / step), round(.004 / step) + 1)
    def excess(power):
        center, levels = window_medians(power, size)
        k = np.clip(idx[:, None] + scan, 0, len(power)-1)
        return db(power[k].max(axis=1) - np.interp(idx, center, levels))
    return float(np.median(excess(lower) - excess(upper)))


def analyze(audio, key, stages=None):
    n = len(audio)
    if n < 60 * FS:
        return {'excluded': 'short', 'shot_times': [], 'shot_interval': None, 'shots': False,
                'whale': False, 'click_times': [], 'leak_db': None}
    spec = fft.rfft(audio, workers=1)
    spec[0] = 0
    shot_power = band(spec, n, 40, 160, 5000)[50:-25]
    out = match_shots(shot_power)
    shots = out['shot_status'] == 'present'
    low = band(spec, n, 4_000, 16_000, 63)
    source_length = len(low) * 63
    medium = integrate_blocks(low, 63, 250, source_length)[1000:-500]
    leak = leak_score(medium, out['shot_times'], out['shot_interval']) if shots else 0.
    out.update(shots=shots, whale=False, click_times=[], click_heights=[], leak_db=leak,
               loudness_db=float(np.percentile(db(shot_power), 98) - np.percentile(db(shot_power), 10)))
    if leak > .5:
        out['excluded'] = 'click-band leakage'
        return out
    train = find_whale(medium, rng(key))
    if train is not None:
        trim = slice(FS // 63, -(FS // 2 // 63))
        contrast = click_contrast(train[0], low[trim], band(spec, n, 25_000, 45_000, 63)[trim])
        out['contrast_db'] = contrast
        if contrast >= 8:
            out.update(whale=True, click_times=train[0].tolist(), click_heights=train[1].tolist())
    if stages is not None and shots and train is None:
        file = stages / (hashlib.sha256(key.encode()).hexdigest() + '.npy')
        tmp = file.with_suffix('.tmp')
        with tmp.open('wb') as f:
            np.save(f, medium, allow_pickle=False)
        tmp.replace(file)
        out['stage'] = str(file)
    return out


def process(task, storage):
    file, station, day = task
    with sf.SoundFile(io.BytesIO(object_data(file))) as f:
        if f.samplerate != FS or f.channels != 1:
            raise ValueError(f'Unexpected rate/channels: {file}: {f.samplerate} / {f.channels}')
        result = analyze(f.read(dtype='float32'), file, storage)
    return {'file': file, 'station': station, 'day': day, **result}


def load_rows(path):
    if not path.exists():
        return []
    rows = []
    with path.open('rb+') as f:
        while line := f.readline():
            if not line.endswith(b'\n'):
                f.seek(-len(line), 1)
                f.truncate()
                break
            rows.append(json.loads(line))
    return rows


def hourly_candidates(mode):
    path = Path(f'{mode}-manifest.json')
    if path.exists():
        return json.loads(path.read_text())
    stations = (14, 16) if mode == 'dev' else (13, 15, 17, 19)
    tasks = []
    with ProcessPoolExecutor(max_workers=WORKERS) as executor:
        for group in executor.map(station_files, stations):
            if mode == 'dev':
                rng(f'{mode}-{group[0][1]}').shuffle(group)
                group = group[:150]
            tasks.extend(group)
    rng(mode).shuffle(tasks)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(tasks))
    tmp.replace(path)
    return tasks


def manifest(mode):
    tasks = hourly_candidates(mode)
    if mode == 'dev':
        return tasks
    with gzip.open('opened-before.txt.gz', 'rt') as f:
        excluded = set(f.read().splitlines())
    eligible = [r for r in tasks if Path(r[0]).name not in excluded]
    if len(excluded) != 4218 or len({r[0] for r in eligible}) != 24881 or len(eligible) != 24881:
        raise RuntimeError('Hourly manifest and exclusion list do not match the published counts')
    return eligible


def scan(mode):
    dev = mode == 'dev'
    out = Path('dev-records.jsonl' if dev else 'records.jsonl')
    storage = None if dev else Path('stage-power')
    if storage is not None:
        storage.mkdir(exist_ok=True)
    tasks = manifest(mode)
    rows = load_rows(out)
    seen = {r['file'] for r in rows}
    if not seen <= {task[0] for task in tasks} or len(seen) != len(rows):
        raise RuntimeError('Ineligible or duplicate recordings in resume file')
    todo = iter(task for task in tasks if task[0] not in seen)
    print(f'{len(tasks)} candidates; {len(seen)} complete', flush=True)
    failed = 0
    ledger = Path(f'{mode}-requests.jsonl')
    with out.open('a', buffering=1) as stream, ledger.open('a', buffering=1) as requests, ProcessPoolExecutor(max_workers=WORKERS) as executor:
        pending = {}
        def submit():
            task = next(todo, None)
            if task:
                requests.write(json.dumps(task) + '\n')
                pending[executor.submit(process, task, storage)] = task
        for _ in range(WORKERS):
            submit()
        while pending:
            done, _ = wait(pending, return_when=FIRST_COMPLETED)
            for future in done:
                task = pending.pop(future)
                try:
                    row = future.result()
                except Exception as exc:
                    failed += 1
                    print(f'Failed {task[0]}: {exc}', flush=True)
                    if failed >= 12:
                        raise RuntimeError('Stopping after 12 incomplete files; resume from saved records') from exc
                else:
                    stream.write(json.dumps(row, separators=(',', ':'), allow_nan=False) + '\n')
                    rows.append(row)
                    if len(rows) % 50 == 0:
                        print(f'{len(rows)}/{len(tasks)} complete', flush=True)
                submit()
    if failed:
        raise RuntimeError(f'{failed} files unfinished; resume from saved records')
    if dev:
        report = counts(rows)
        report['by_station'] = {str(s): counts([r for r in rows if r['station'] == s]) for s in (14, 16)}
        Path('development.json').write_text(json.dumps(report, indent=2) + '\n')
        print(json.dumps(report), flush=True)


def counts(rows):
    retained = [r for r in rows if 'excluded' not in r]
    return dict(recordings=len(rows), retained=len(retained), short=sum(r.get('excluded') == 'short' for r in rows),
                leaky=sum(r.get('excluded') == 'click-band leakage' for r in rows),
                with_shots=sum(r['shots'] for r in retained), with_whale=sum(r['whale'] for r in retained),
                with_both=sum(r['shots'] and r['whale'] for r in retained),
                detected_shots_including_leaky=sum(r['shots'] for r in rows))


def click_features(click_t):
    click_t = np.asarray(click_t)
    intervals = np.diff(click_t)
    # Sorting once gives the central two neighbours on both the linear and log scales.
    padded = np.full(len(intervals) + 6, np.inf)
    padded[3:-3] = intervals
    windows = np.lib.stride_tricks.sliding_window_view(padded, 7)
    neighbours = np.sort(windows[:, [0, 1, 2, 4, 5, 6]], axis=1)
    size = np.sum(np.isfinite(neighbours), axis=1)
    i = np.arange(len(intervals))
    lower, upper = neighbours[i, (size-1)//2], neighbours[i, size//2]
    residuals = np.log(intervals) - .5*(np.log(lower) + np.log(upper))
    usable = np.abs(residuals) < .45
    pauses = intervals > 1.25 * (lower + upper)
    return click_t[:-1][usable], residuals[usable], click_t[:-1][pauses]


def phase(times, shots, period):
    idx = np.arange(len(shots))
    out = np.interp(times, shots, idx)
    out = np.where(times < shots[0], (times - shots[0]) / period, out)
    return np.where(times > shots[-1], idx[-1] + (times - shots[-1]) / period, out)


def measures(features, shots, period):
    clicks_t, residual, pauses = features
    if len(residual) < 21:
        return None, (0., 0)
    delay = None
    corrected = residual - residual.mean()
    tss = corrected @ corrected
    bins = np.floor((phase(clicks_t, shots, period)[None, :] / WRONG[:, None] % 1) * 8).astype(int)
    bins = (bins % 8 + (np.arange(len(WRONG)) * 8)[:, None]).ravel()
    n = np.bincount(bins, minlength=72).reshape(9, 8)
    sums = np.bincount(bins, weights=np.tile(corrected, 9), minlength=72).reshape(9, 8)
    between = np.divide(sums**2, n, out=np.zeros_like(sums), where=n > 0).sum(axis=1)
    k = (n > 0).sum(axis=1)
    within = tss - between
    if np.all((k > 1) & (within > 0)):
        ratios = between * (len(residual) - k) / ((k - 1) * within)
        delay = float(ratios[0] - ratios[1:].mean())
    pairs = len(pauses) * (len(pauses)-1) // 2
    pause = 0.
    if pairs:
        vector = np.exp(2j * np.pi * phase(pauses, shots, period)[None, :] / WRONG[:, None]).sum(axis=1)
        sums = (np.abs(vector)**2 - len(pauses)) / 2
        pause = float(sums[0] - sums[1:].mean())
    return delay, (pause, pairs)


def change_train(t, start, period, probe, generator):
    shifted = t.copy()
    metric, amount = probe
    for arrival in np.arange(start, 63.8, period):
        idx = np.searchsorted(shifted, arrival, side='right')
        if metric == 'pause':
            if generator.random() < amount / 100:
                shifted[idx:] += generator.uniform(1.5, 5.)
        else:
            shifted[idx:] += amount / 1000
    return shifted


def insert_train(power, t, h):
    indices = ((t - 1) / CLICK_STEP).astype(int)
    keep = (indices >= 0) & (indices < len(power))
    modified = power.copy()
    np.add.at(modified, indices[keep], np.expm1(h[keep] * (np.log(10) / 10)) * np.median(power))
    return modified


def day_key(row):
    return row['station'], row['day']


def register(entries, row, donor, score, share=1.):
    entries.append((day_key(row), day_key(donor), score, share))


def sums_for(entries, metric):
    total, denom = 0., 0.
    parts = defaultdict(lambda: np.zeros(2))
    for anchor, donor, (delay, pause), share in entries:
        if metric == 'delay':
            if delay is None:
                continue
            value, number = delay, 1
        else:
            value, number = pause
        if not number:
            continue
        xy = np.array([share * value, share * number])
        total += xy[0]
        denom += xy[1]
        parts[anchor] += xy
        if donor != anchor:
            parts[donor] += xy
    # Each entry belongs to both days, but only once when those days coincide.
    deleted = {k: (total-x)/(denom-w) if not math.isclose(denom, w, rel_tol=1e-12) else None
               for k, (x, w) in parts.items()}
    return {'mean': float(total/denom) if denom else None, 'weight': float(denom), 'days': len(parts)}, deleted


def contrast(*terms):
    # Linear combination of group ratios, recalculated after each joint deletion.
    keys = sorted(set().union(*(deleted for _, (_, deleted) in terms)))
    result = {'difference': None, 'error': None, 'over_2.24_errors': False, 'days': len(keys)}
    if any(group['mean'] is None for _, (group, _) in terms):
        return result
    delta = sum(factor * group['mean'] for factor, (group, _) in terms)
    result['difference'] = delta
    if len(keys) < 2 or any(None in deleted.values() for _, (_, deleted) in terms):
        return result
    values = np.array([sum(factor * deleted.get(key, group['mean']) for factor, (group, deleted) in terms)
                       for key in keys])
    se = float(np.sqrt((len(keys)-1) / len(keys) * np.sum((values-values.mean())**2)))
    result.update(error=se)
    result['over_2.24_errors'] = delta > 2.24 * se
    return result


def difference(a, b):
    return contrast((1, a), (-1, b))


def plant_comparisons(heard, deaf, heard_plus, deaf_plus):
    return {'planted_minus_heard': difference(deaf_plus, heard),
            'added_minus_real': contrast((1, heard_plus), (-2, heard), (1, deaf)),
            'added_to_heard': difference(heard_plus, heard)}


def decide(groups, exposed, support):
    results = {}
    for metric in ('delay', 'pause'):
        selected = {name: sums_for(group, metric) for name, group in groups[metric].items()}
        heard, deaf = selected['heard'], selected['deaf']
        vs_deaf = difference(heard, deaf)
        vs_other = difference(selected['matched'], selected['other'])
        plants = plant_comparisons(heard, deaf, selected['heard_planted'], selected['planted'])
        station = {}
        for s in sorted({r['station'] for r in exposed}):
            count = sum(r['station'] == s for r in exposed)
            if count >= 100:
                scoped = lambda name: sums_for([e for e in groups[metric][name] if e[0][0] == s], metric)
                station[str(s)] = {'heard_recordings': count, **difference(scoped('heard'), scoped('deaf'))}
        n_positive = sum(d['difference'] is not None and d['difference'] > 0 for d in station.values())
        enough = support['deaf'] >= 300 and support['other'] >= 300
        supported = enough and all(group['days'] >= 40 for group, _ in selected.values())
        yes = vs_deaf['over_2.24_errors'] and vs_other['over_2.24_errors'] and n_positive > len(station) / 2
        old_no = plants['planted_minus_heard']['over_2.24_errors']
        no = old_no and plants['added_minus_real']['over_2.24_errors']
        def rule(ok, negative):
            if not ok:
                return 'undecided'
            return 'both' if yes and negative else 'yes' if yes else 'no' if negative else 'undecided'
        results[metric] = {'groups': {k: v[0] for k, v in selected.items()}, 'heard_minus_deaf': vs_deaf,
                           'heard_minus_other': vs_other, **plants, 'supported': supported,
                           'eligible_stations': station, 'positive_stations': n_positive,
                           'rule': rule(supported, no), 'second_version_rule': rule(enough, old_no)}
    days = len({day_key(row) for row in exposed})
    def verdict(key):
        labels = [r[key] for r in results.values()]
        return ('no verdict' if len(exposed) < 500 or days < 40 else
                'yes' if any(r in ('yes', 'both') for r in labels) else
                'no' if labels == ['no', 'no'] else 'undecided')
    return {'scores': results, 'verdict': verdict('rule'), 'second_version_verdict': verdict('second_version_rule'),
            'exposed_recordings': len(exposed), 'exposed_station_days': days}


def control(task):
    stage, donor, probes, direct = task
    key = stage['file'] + '|' + donor['file']
    gen = rng(key)
    t = np.array(donor['click_times'])
    if not direct:
        h = np.array(donor['click_heights'])
        powers = stage['power'] if 'power' in stage else np.load(stage['stage'], allow_pickle=False)
    shots, period = stage['shot_times'], stage['shot_interval']
    first = gen.uniform(1, 1 + period)
    result = {}
    for probe in (None, *probes):
        variant = t if probe is None else change_train(t, first, period, probe, rng((key, 'pause')))
        if direct:
            recovered = variant[variant <= 63.8]
        else:
            fitted = find_whale(insert_train(powers, variant, h), rng((key, probe, 'refit')))
            if fitted is None:
                continue
            recovered = fitted[0]
        result[probe] = measures(click_features(recovered), shots, period)
    return result


def heard_plants(task):
    row, probes = task
    t = np.array(row['click_times'])
    shots, period = row['shot_times'], row['shot_interval']
    offsets = rng(('arrivals', row['file'])).uniform(1, 1 + period, 20)
    out = {}
    for probe in probes:
        gen = rng(('response', row['file']))
        values = []
        for first in offsets:
            moved = change_train(t, first, period, probe, gen)
            values.append(measures(click_features(moved[moved <= 63.8]), shots, period))
        out[probe] = values
    return out


def build_scores(rows, probes=PROBES, direct=False):
    gen = rng('comparisons')
    pool = sorted((r for r in rows if 'excluded' not in r), key=lambda r: r['file'])
    exposed = [r for r in pool if r['shots'] and r['whale']]
    donors = [r for r in pool if r['shot_status'] == 'absent' and r['whale']]
    stages = [r for r in pool if r['shots'] and not r['whale'] and 'contrast_db' not in r]
    base, deaf, matched, other = [], [], [], []
    planted, on_heard = {p: [] for p in probes}, {p: [] for p in probes}
    phase_features = [click_features(r['click_times']) for r in exposed]
    countable = np.array([len(features[1]) >= 21 for features in phase_features], dtype=bool)
    dates = np.array([r['day'] for r in exposed])
    periods = np.log([r['shot_interval'] for r in exposed])
    for i, row in enumerate(exposed):
        shots, period = row['shot_times'], row['shot_interval']
        register(base, row, row, measures(phase_features[i], shots, period))
        if not countable[i]:
            continue
        eligible = np.flatnonzero(countable & (dates != row['day']) & (np.abs(periods - periods[i]) > .12))
        if len(eligible) >= 20:
            matched.append(base[-1])
            for j in gen.choice(eligible, 20, replace=False):
                register(other, row, exposed[j], measures(phase_features[j], shots, period), .05)
    gen.shuffle(donors)
    slots = np.repeat(np.arange(len(stages)), 3)
    gen.shuffle(slots)
    injections = [(stages[i], donor, probes, direct) for i, donor in zip(slots[:5000], donors)]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        for (stage, donor, _, _), variants in zip(injections, ex.map(control, injections, chunksize=4)):
            for probe, score in variants.items():
                register(deaf if probe is None else planted[probe], stage, donor, score)
        usable = [row for row, valid in zip(exposed, countable) if valid]
        tasks = ((row, probes) for row in usable)
        for row, variants in zip(usable, ex.map(heard_plants, tasks, chunksize=4)):
            for probe, values in variants.items():
                for score in values:
                    register(on_heard[probe], row, row, score, .05)
    def groups_for(probe):
        return dict(heard=base, matched=matched, deaf=deaf, planted=planted[probe],
                    heard_planted=on_heard[probe], other=other)
    groups = {p[0]: groups_for(p) for p in PRIMARY}
    support = {'deaf': len(deaf), 'other': len(matched), 'injections': len(injections),
               'planted_delay': len(planted[PRIMARY[0]]), 'planted_pause': len(planted[PRIMARY[1]]),
               'available_donors': len(donors), 'available_stages': len(stages)}
    out = decide(groups, exposed, support)
    out['exploratory'] = {}
    for probe in probes:
        metric, amount = probe
        sel = {name: sums_for(group, metric) for name, group in groups_for(probe).items()}
        tests = plant_comparisons(sel['heard'], sel['deaf'], sel['heard_planted'], sel['planted'])
        supported = support['deaf'] >= 300 and support['other'] >= 300 and all(g['days'] >= 40 for g, _ in sel.values())
        ruled_out = supported and tests['added_minus_real']['over_2.24_errors'] and tests['planted_minus_heard']['over_2.24_errors']
        out['exploratory'][f'{metric}_{amount}'] = dict(tests, ruled_out=ruled_out, supported=supported)
    thirds = np.array_split(np.argsort([r['loudness_db'] for r in exposed], kind='stable'), 3)
    out.update(comparisons=support, counts=counts(rows), loudness_delay={name: sums_for([base[i] for i in indices], 'delay')[0]
               for name, indices in zip(('faint', 'middle', 'loud'), thirds)})
    return out


def score():
    if Path('result.json').exists():
        raise RuntimeError('The test has already been scored')
    rows = load_rows(Path('records.jsonl'))
    expected = {r[0] for r in manifest('test')}
    if len(rows) != len(expected) or {r['file'] for r in rows} != expected:
        raise RuntimeError('Refusing to score an incomplete hourly run')
    sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if sha != Path('second.sha256').read_text().split()[0]:
        raise RuntimeError('Program differs from frozen copy')
    result = build_scores(rows)
    result.update(sha256=sha, changed_after_freeze=False, decisions=DECISIONS,
                  development=json.loads(Path('development.json').read_text()),
                  synthetic=Path('synthetic.txt').read_text().splitlines())
    tmp = Path('result.tmp')
    tmp.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    def fmt(x):
        return 'unavailable' if x is None else f'{x:.5g}'
    c, d = result['counts'], result['development']
    lines = [f"Hourly test: {c['recordings']:,} recordings; {c['with_shots']:,} with shots, {c['with_whale']:,} with a whale, "
             f"{c['with_both']:,} with both ({result['exposed_station_days']} station-days). "
             f"Excluded {c['short']} short and {c['leaky']} leaky ({c['detected_shots_including_leaky']:,} shot detections before leakage exclusion).",
             f"Development (before bidirectional leakage exclusion): {d['with_shots']}/{d['recordings']} shots ({d['with_shots']/d['recordings']:.1%}); "
             f"{d['with_whale']}/{d['recordings']} whale ({d['with_whale']/d['recordings']:.1%}); no shot–click comparisons."]
    s = result['comparisons']
    lines.append(f"Controls: {s['deaf']} recovered deaf, {s['planted_delay']} delay plants, {s['planted_pause']} pause plants, "
                 f"{s['other']} other-whale anchors, {s['injections']} injections per variant.")
    for metric, details in result['scores'].items():
        means = ', '.join(f"{group} {fmt(m['mean'])}" for group, m in details['groups'].items())
        comparisons = '; '.join(f"{label.replace('_', ' ')} {fmt(details[label]['difference'])} ± {fmt(details[label]['error'])}"
                               for label in ('heard_minus_deaf', 'heard_minus_other', 'planted_minus_heard', 'added_minus_real'))
        lines.append(f"{metric.capitalize()}: {means}. {comparisons}. {details['positive_stations']}/{len(details['eligible_stations'])} eligible stations positive. Rule: {details['rule']}.")
    thirds = ', '.join(f"{k} {fmt(v['mean'])}" for k, v in result['loudness_delay'].items())
    ruled_out = ', '.join(k for k, v in result['exploratory'].items() if v['ruled_out']) or 'none'
    lines.extend([f"Verdict: {result['verdict']}. Older rule: {result['second_version_verdict']}. Delay by loudness third: {thirds}.",
                  f"Exploratory exclusions (ms, %): {ruled_out}.",
                  'Synthetic checks passed: three shot periods, noise, random peaks, two-sided leakage, explicit day deletions and four 3,000-recording studies.',
                  f"SHA-256: {sha}; unchanged after freeze.", 'Decisions:', *[f'- {d}' for d in DECISIONS]])
    output = Path('output.tmp')
    output.write_text('\n'.join(lines) + '\n')
    output.replace('output.txt')
    tmp.replace('result.json')
    print('\n'.join(lines[:7]), flush=True)


def deletion_test():
    gen = rng('day deletion')
    groups = [[], [], []]
    for group in groups:
        for i in range(80):
            day = 13 + i % 2, i % 9
            donor = day if i % 4 == 0 else (13 + i % 3, (i+2) % 9)
            group.append((day, donor, (float(gen.normal()), (float(gen.normal()), i % 5)), 1. if i%2 else .05))
    for metric in ('delay', 'pause'):
        factors = (1, -2, 1)
        result = contrast(*[(a, sums_for(group, metric)) for a, group in zip(factors, groups)])
        days = {key for group in groups for x, y, score, _ in group if metric == 'delay' or score[1][1] for key in (x, y)}
        def recompute(drop):
            total = 0.
            for factor, group in zip(factors, groups):
                num, den = 0., 0.
                for x, y, (delay, (p, n)), weight in group:
                    if drop in (x, y):
                        continue
                    if metric == 'delay':
                        num += weight * delay
                        den += weight
                    elif n:
                        num += weight * p
                        den += weight * n
                total += factor * num/den
            return total
        explicit = [recompute(day) for day in days]
        error = np.std(explicit) * np.sqrt(len(days)-1)
        assert math.isclose(result['error'], error, rel_tol=1e-11)
        assert math.isclose(result['difference'], recompute(None), rel_tol=1e-11)
        print(f'{metric}: explicit day deletions {error:.12g}, grouped jackknife {result["error"]:.12g}', flush=True)


def simulated_study(reaction):
    # Independent synthetic exposed and donor trains; controls score times directly here.
    rows = []
    gen = rng('simulated trains')
    for i in range(3000):
        period = gen.uniform(6.5, 14.5)
        shots = np.arange(gen.uniform(1, 1+period), 63.5, period).tolist()
        station = (13, 15, 17, 19)[i % 4]
        day = f'sim-{i // 12:03d}'
        base = dict(station=station, day=day, shot_interval=period, loudness_db=12.)
        def train():
            rate = gen.uniform(.53, .74)
            gaps = gen.normal(rate, .017, 125)
            gaps += (gen.random(len(gaps)) < .008) * gen.uniform(1.6, 4.5, len(gaps))
            times = 1.2 + np.cumsum(gaps)
            return times[times <= 63.5]
        times = train()
        if reaction:
            response = rng(('simulation', i))
            moved = change_train(times, response.uniform(1., 1.+period), period, reaction, response)
            times = moved[moved <= 63.8]
        rows.append(dict(base, file=f'heard-{i}', shots=True, whale=True, shot_status='present', shot_times=shots,
                         click_times=times.tolist()))
        rows.append(dict(base, file=f'donor-{i}', shots=False, whale=True, shot_status='absent', shot_times=[],
                         click_times=train().tolist()))
        if i % 3 == 0:
            rows.append(dict(base, file=f'stage-{i}', shots=True, whale=False, shot_status='present', shot_times=shots))
    result = build_scores(rows, probes=PRIMARY, direct=True)
    labels = {k: v['rule'] for k, v in result['scores'].items()}
    print(f'3,000 exposures, reaction={reaction}: {result["verdict"]}; {labels}', flush=True)
    if reaction:
        assert result['verdict'] == 'yes' and labels[reaction[0]] in ('yes', 'both'), result
    else:
        assert result['verdict'] != 'yes', result


def synthetic():
    gen = rng('synthetic wave')
    n = 64 * FS
    kernel_t = np.arange(round(FS*.8)) / FS
    shot = np.sin(2*np.pi*90*kernel_t) * np.exp(-kernel_t/.13) * np.minimum(kernel_t/.018, 1.)
    pulse_t = np.arange(251) / FS - .0005
    click = np.cos(2*np.pi*9500*pulse_t) * np.exp(-.5*(pulse_t/.00011)**2)
    t = np.cumsum(gen.normal(.61, .016, 105)) + 1.4
    t = t[t < 63]
    for interval in (7, 10, 14):
        x = gen.normal(0, .001, n).astype(np.float32)
        true = np.arange(3.2, 63, interval)
        for st in true:
            k = round(st * FS)
            x[k:k+len(shot)] += .12 * shot
        if interval == 10:
            for ct in t:
                k = round(ct * FS)
                x[k:k+len(click)] += .08 * click
        row = analyze(x, f'synthetic-{interval}')
        detected = np.array(row['shot_times'])
        assert row['shots'] and abs(row['shot_interval'] - interval) < .12 and len(detected) >= 4, row
        assert np.all(np.min(abs(detected[:, None] - true), axis=1) < .15), (detected, true)
        if interval == 10:
            assert row['whale'], row
        print(f'Found {len(detected)} synthetic shots with {interval} s interval; whale={row["whale"]}', flush=True)
    noise = analyze(gen.normal(0, .001, n).astype(np.float32), 'noise-only')
    assert not noise['shots'] and not noise['whale'], noise
    print('Noise-only waveform: no shots and no whale', flush=True)
    x = gen.normal(0, .001, n).astype(np.float32)
    for ct in gen.uniform(1.5, 62.5, 100):
        k = round(ct * FS)
        x[k:k+len(click)] += .08 * click
    random_wave = analyze(x, 'random-peaks')
    assert not random_wave['whale'], random_wave
    print('100 randomly timed waveform peaks: no whale', flush=True)
    del x
    for multiplier in (.01, 100.):
        power = np.ones(62500)
        for off in range(1000, 60000, 10000):
            power[off:off+450] = multiplier
        assert leak_score(power, [2, 12, 22, 32, 42, 52], 10) > .5
    print('Upward and downward click-band leakage rejected', flush=True)
    stage = dict(file='stage', shot_times=[2, 12, 22, 32, 42, 52], shot_interval=10.,
                 power=gen.lognormal(0., .2, 62500).astype(np.float32))
    donor = dict(file='donor', click_times=t, click_heights=gen.normal(21, 1, len(t)))
    recovered = control((stage, donor, PRIMARY, False))
    assert set(recovered) == {None, *PRIMARY} and all(v[0] is not None for v in recovered.values())
    print('Synthetic power-stage recovery: deaf, delay and pause variants', flush=True)
    short = np.ones(22) * .6
    short[[3, 10]] = 3.
    features = click_features(np.r_[0., np.cumsum(short)])
    assert len(features[1]) == 20 and len(features[2]) == 2
    assert measures(features, stage['shot_times'], 10.) == (None, (0., 0))
    empty = {k: [] for k in ('heard', 'deaf', 'other', 'matched', 'planted', 'heard_planted')}
    sample = [{'station': 13, 'day': i} for i in range(100)]
    vote = decide({'delay': empty, 'pause': empty}, sample, {'deaf': 0, 'other': 0})['scores']['pause']
    assert len(vote['eligible_stations']) == 1 and vote['positive_stations'] == 0
    print('Twenty residuals exclude two pauses; an empty qualifying station votes nonpositive', flush=True)
    deletion_test()
    for reaction in (None, ('delay', 20), ('delay', 50), ('pause', 10)):
        simulated_study(reaction)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['synthetic', 'dev', 'test', 'score'])
    arg = parser.parse_args()
    if arg.command == 'synthetic':
        synthetic()
    elif arg.command == 'dev':
        scan('dev')
    elif arg.command == 'test':
        if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != Path('second.sha256').read_text().split()[0]:
            raise RuntimeError('Freeze and hash the program before opening test recordings')
        scan('test')
    else:
        score()
