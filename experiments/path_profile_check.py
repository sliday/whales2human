"""Recount T-834 assignments and forecasts from raw windows, given the marked times."""
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from itertools import pairwise, permutations, product
from pathlib import Path
from statistics import fmean, median

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, lfilter
import soundfile as sf
import xlrd


def extract(f, t, ch=0):
    # Direct filter coefficients, spectral autocorrelation, explicit squared costs.
    k = f.samplerate//10000
    f.seek(int(t)-440*k)
    x = f.read(560*k, always_2d=True)[:, ch]
    b, a = butter(4, [4000, 20000], fs=f.samplerate, btype="band")
    y = lfilter(b, a, x)[-240*k:]
    e = np.sqrt(np.add.reduceat(y*y, np.arange(0, len(y), k))/k)
    loud = np.lib.stride_tricks.sliding_window_view(e**2, 5).mean(1).max()
    ac = np.fft.irfft(abs(np.fft.rfft(e-e.mean(), 512))**2)[10:101]
    return np.r_[10*np.log10(loud), ac/np.sqrt(ac@ac)]


def win(v, refs):
    direct, swap = [sum(np.sum((val-tpl)**2) for val, tpl in zip(v, order))
                    for order in permutations(refs)]
    return 1. if direct < swap else 0. if direct > swap else .5


def identify(x):
    v, old = x[0, :, 3, :], x[1, :, :3, :]
    p = win(v[:, 1:], old[:, :, 1:].sum(axis=1)/3)
    db = np.sort(old[:, :, 0])[:, 1]
    h = win(v[:, 0], db)
    return p, h, p if min(np.ptp(db), np.ptp(v[:, 0])) <= 3 else h


def day_links(root):
    """Look for rival links before using any focal labels. Include unlabelled rows."""
    hashes = {}
    for table in ("inputs.sha256", "sensor-shape.sha256"):
        for line in Path(__file__).with_name(table).read_text().splitlines():
            digest, key = line.split()
            name = Path(key).name
            if name.startswith("sw140") and name.endswith(".xls"):
                if hashes.setdefault(name, digest) != digest:
                    raise ValueError(name)
    assert len(hashes) == 21
    intervals, roles, onset = defaultdict(dict), {}, {}
    for name, digest in hashes.items():
        path = root/name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sh.nrows):
            r = sh.row_values(i)
            t = [round(x*60000) for x in r[4:] if x != ""]
            if len(t) == r[0] and len(t) >= 4 and all(x < y for x, y in pairwise(t)):
                key = (name, i+1)
                intervals[name[5]][key] = [y-x for x, y in pairwise(t)]
                roles[key], onset[key] = r[1], t[0]
    hits = [(a, b) for a, u in intervals["a"].items() for b, v in intervals["b"].items()
            if len(u) == len(v) and all(abs(x-y) <= 120 for x, y in zip(u, v))]
    degree = Counter(k for pair in hits for k in pair)
    unique = [(a, b) for a, b in hits if degree[a] == degree[b] == 1]
    print("day", len(roles), "4+ rows", len(hits), "links", len(unique), "unique",
          Counter((roles[a], roles[b]) for a, b in unique))
    shifts = defaultdict(list)
    for a, b in unique:
        shifts[a[0], b[0]].append(onset[b]-onset[a])
    for files, group in shifts.items():
        if len(group) >= 4:
            passed = sum(abs(x-median(group[:i]+group[i+1:])) <= 900 for i, x in enumerate(group))
            print("within 15 ms of other offsets", files, passed, "of", len(group))
    for a, b in hits:
        if degree[a] > 1 or degree[b] > 1:
            print("rival", a, b)


def check_tags(root):
    # Correspondence in the four pairs of #202, worksheet header counted.
    for a, b, ra, rb in [(15, 19, [7, 10], [7, 8]), (15, 19, [13, 18], [10, 14]),
                         (16, 21, [21, 22], [17, 18]), (16, 21, [19, 20], [15, 16])]:
        two, roles = [], []
        for name, idx in ((f"sw140a_Coda_{a}", ra), (f"sw140b_Coda_{b}", rb)):
            sh = xlrd.open_workbook(str(root/(name+".xls"))).sheet_by_index(0)
            rows = [sh.row_values(j-1) for j in idx]
            roles.append([v[1] for v in rows])
            with sf.SoundFile(root/(name+".flac")) as f:
                two.append([[extract(f, round(t*60000)) for t in v[4:8]] for v in rows])
        assert roles[0] == roles[1][::-1] and sum(roles[1]) == 1
        data = np.asarray(two)
        print("tag", a, ra, "b,a profile/level/combined/louder-focal",
              [(*identify(data[[i, 1-i]]), win(data[i, :, 3, 0], roles[i])) for i in (1, 0)])


def check_interior(f, anchor, gap):
    """Remeasure the nearest local peaks and normalized waveform products."""
    start = min(anchor)-60000
    f.seek(4*start)
    x = f.read(4*(max(anchor)+gap+2500-start))[:, :3]
    b, a = butter(4, [4000, 20000], fs=200000, btype="band")
    hits, corr, movement = [], [], []
    for ch, t in enumerate(anchor):
        y = lfilter(b, a, x[:, ch])
        energy = np.convolve(y[::4]**2, np.ones(25), "same")
        j = t-start+gap
        radius = 0 if ch == 0 else 15
        h = j-radius+np.argmax(energy[j-radius:j+radius+1])
        assert np.max(energy[h-150:h+151]) == energy[h]
        hits.append(int(h+start))
        movement.append(int(np.argmax(energy[h-1250:h+1251])-1250))
        u = 4*(t-start)
        v = y[u-120:u+120]
        w = np.lib.stride_tricks.sliding_window_view(y[4*h-200:4*h+200], 240)
        corr.append(np.max(abs(w@v)/np.linalg.norm(v)/np.linalg.norm(w, axis=1)))
    assert sorted(corr)[1] >= .70
    print("earlier", anchor[0], hits, "correlation", np.round(corr, 4),
          "movement to stronger peak (ms)", np.array(movement)/50)
    return hits


def local_peaks(rms, start, width, ratio):
    hits = []
    for j in np.flatnonzero(maximum_filter1d(rms, width) == rms):
        if j < 55000 or j > len(rms)-1251:
            continue
        lo = (j-50013)//5000*5000
        bg = np.median(rms[lo:lo+50000])
        if rms[j] >= ratio*bg > 0:
            hits.append(j+start)
    return np.array(hits)


def example(root):
    """One file. Scan all local delay matches without the tracker's path priorities."""
    file = "2023-12-19--22-00-00.flac"
    path = root/file
    hashes = Path(__file__).with_name("bottom-pressure.sha256").read_text().splitlines()
    with path.open("rb") as stream:
        if [hashlib.file_digest(stream, "sha256").hexdigest(), file] not in [s.split() for s in hashes]:
            raise ValueError(file)
    # Three receivers, four previous A then four previous B. 50 kHz from file start.
    marks = np.array([[28150902, 28192504, 28235568, 28280543, 28176431, 28213742, 28250695, 28286776],
                      [28155547, 28197152, 28240216, 28285186, 28182313, 28219628, 28256537, 28292670],
                      [28159341, 28200946, 28244009, 28288978, 28184899, 28222234, 28259130, 28295204]])
    anchor = marks[0, 7]
    start = 559*50000
    with sf.SoundFile(path) as f:
        check_state(f, marks, file)
        f.seek(4*start)
        data = f.read(10*200000)
        b, a = butter(4, [4000, 20000], fs=200000, btype="band")
        primary = []
        for ch in range(3):
            y = lfilter(b, a, data[:, ch])[::4]
            rms = np.sqrt(np.convolve(y*y, np.ones(25)/25, "same"))
            primary.append(local_peaks(rms, start, 2501, 2.8))
            if ch == 1:
                short = local_peaks(rms, start, 301, 2.8)
                weak, strong = 28329139, 28330291
                assert weak in short and weak not in primary[1] and strong in primary[1]
                assert np.argmax(rms[weak-start-1250:weak-start+1251])-1250 == strong-weak
                print("A2 peak ratio, strong/weak", round(float(rms[strong-start]/rms[weak-start]), 4))

        def arrivals(last, insert=False):
            result = []
            for t in primary[0]:
                if anchor < t <= last[0]+100000:
                    options = []
                    for ch in (1, 2):
                        peaks = np.append(primary[ch], weak) if insert and ch == 1 else primary[ch]
                        options.append(peaks[abs((peaks-t)-(last[ch]-last[0])) <= 150])
                    result.extend((int(t), int(u), int(v)) for u in options[0] for v in options[1])
            return result

        for j in (3, 7):
            for insert in (False, True):
                print("A" if j == 3 else "B", "insert", insert, arrivals(marks[:, j], insert))
        later = arrivals(marks[:, 7])[0]
        first = arrivals(marks[:, 7], True)[0]
        print("B median, original and restored gaps ms",
              np.median(np.diff(marks[0, 4:]))/50, (later[0]-anchor)/50, (first[0]-anchor)/50)
        earlier = check_interior(f, marks[:, 7], first[0]-anchor)
        assert tuple(earlier) == first
        check_extra(root, f, dict(ticks=marks, follow=later, t=anchor), earlier, 5, 175000)


def check_extra(root, f, r, earlier, ch, span):
    """Rebuild the two extra receiver matches independently of the track search."""
    ref = np.array(r["ticks"])[:, 4:]
    times = np.column_stack([ref, earlier, r["follow"]])
    five = times[0, [0, 1, 2, 3, 5]]
    start = (five[0]-span-65000)//5000*5000
    f.seek(4*start)
    x = f.read(4*(five[-1]+span+5000-start))[:, ch]
    b, a = butter(4, [4000, 20000], fs=200000, btype="band")
    y = lfilter(b, a, x)
    rms = np.sqrt(np.convolve(y[::4]**2, np.ones(25)/25, "same"))

    primary = local_peaks(rms, start, 2501, 2.8)
    shifts = primary[abs(primary-r["t"]) <= span]-r["t"]
    matched = []
    for s in shifts:
        differences = abs(five[:, None]+s-primary)
        if np.all((differences <= 200).sum(axis=1) == 1):
            matched.append((s, primary[differences.argmin(axis=1)]))
    (shift, anchors), = matched
    weak = local_peaks(rms, start, 301, 2.3)
    target = earlier[0]+shift

    def probe(d):
        diff = abs(weak-target-d*50)
        if sum(diff <= 200) != 1 or any(np.any(abs(diff-j) <= 200) for j in (1000, 2000)):
            return None
        return int(weak[diff.argmin()])

    hit = probe(0)
    assert hit is not None
    grid = [(d, probe(d)) for d in range(-400, 401, 10) if d]
    errors = [abs(h-target-50*d) for d, h in grid if h is not None]
    k, j = 4*(anchors[3]-start), 4*(hit-start)
    template = y[k-120:k+120]
    windows = np.lib.stride_tricks.sliding_window_view(y[j-200:j+200], 240)
    cc = max(abs(windows@template)/np.linalg.norm(template)/np.linalg.norm(windows, axis=1))
    extra = np.insert(anchors, 4, hit)
    print("extra", r["t"], "offset", shift, "ticks", extra,
          "residual ms", (extra-times[0]-shift)/50, "correlation", round(float(cc), 4))
    print("qualifying displacements ms", [d for d, h in grid if h is not None],
          "of", len(grid), "as close", sum(e <= abs(hit-target) for e in errors))

    raw = (root/"channels.yaml").read_bytes()
    if hashlib.sha256(raw).hexdigest() != "3b9e4a5b7bb103950e2899683c5d6cd2cb69a518d9dfeb36ef705570c1d82744":
        raise ValueError("check channels.yaml")
    blocks = raw.decode().split("position_m:")[1:]
    pos = np.array([[float(line.split()[1]) for line in blocks[c].splitlines()[1:4]]
                    for c in (0, 1, 2, ch)])
    arrivals = np.vstack([times, extra])
    margin = [np.linalg.norm(pos[i]-pos[j])*1000/1469-abs(arrivals[i]-arrivals[j])/50
              for i in range(4) for j in range(i)]
    print("minimum pairwise travel slack ms", np.min(margin, axis=0).round(3))
    joint_check(pos, arrivals)


def joint_check(pos, arrivals):
    """For each emission allow any point, with one clock setting for the six."""
    sensors = pos[1:]-pos[0]
    square = np.sum(sensors**2, axis=1)

    def fits(d):
        # For source x and range r to A1, |x-s_i| = r+d_i. Solve for x=u-r*v.
        u, v = np.linalg.solve(sensors, np.column_stack(((square-d*d)/2, d))).T
        for r in np.roots([v@v-1, -2*(u@v), u@u]):
            if not np.isreal(r) or min(r.real, min(r.real+d)) < 0:
                continue
            predicted = np.linalg.norm((u-r.real*v)-(pos-pos[0]), axis=1)
            if max(abs(predicted-r.real-np.r_[0., d])) < 1e-5:
                return True
        return False

    delta = (arrivals[1:]-arrivals[0]).T/50  # ms
    nominal = [int(fits(row*1.469)) for row in delta]
    grid = [max(map(abs, offsets)) for offsets in product(range(-7, 8), repeat=3)
            if all(fits((row+offsets)*1.469) for row in delta)]
    print("joint nominal 4 history, earlier, later", nominal,
          "common offsets fitting all", len(grid), "of", 15**3,
          "smallest maximum shift ms", min(grid, default=None))


def check_state(f, marks, file):
    """Rebuild B's activity and signal quality with data only through decision time."""
    t = marks[0, -1]
    origin = (300 if file == "2023-12-19--22-00-00.flac" else 0)*50000
    start = max(origin, min(t-162000, np.min(marks)-61000))
    f.seek(4*start)
    x = f.read(4*(t+12500-start), dtype="float32")[:, :3]
    b, a = butter(4, [4000, 20000], fs=200000, btype="band")
    weak = False

    def ratio(rms, i):
        begin = (i-50013)//5000*5000-start
        return rms[i-start]/np.median(rms[begin:begin+50000])

    for ch, row in enumerate(marks):
        y = lfilter(b, a, x[:, ch])[::4]
        rms = np.sqrt(np.convolve(y*y, np.ones(25)/25, "same"))

        for j in row:
            assert ratio(rms, j) >= 2.8
            assert np.argmax(rms[j-start-1250:j-start+1251]) == 1250
        weak |= ratio(rms, row[-1]) < 5
        if ch == 0:
            loc = np.flatnonzero(maximum_filter1d(rms, 2501) == rms)+start
            past = loc[(loc >= max(t-100000, origin+55000)) & (loc < t)]
            busy = sum(ratio(rms, i) >= 2.8 for i in past) >= 6
    return int(busy), int(weak)


def check_row(f, r, layout=None):
    marks = np.array(r["ticks"])
    assert np.diff(np.sort(marks), axis=1).min() >= 1200
    assert marks[0, 6] < marks[0, 3] < marks[0, 7] == r["t"]
    delays = (marks[1:]-marks[0]).reshape(2, 2, 4)
    assert abs(np.diff(delays)).max() <= 150
    assert abs(delays[:, 0, :, None]-delays[:, 1, None, :]).max(axis=0).min() >= 600
    x = np.array([[extract(f, 4*t, ch) for t in marks[ch]]
                  for ch in range(3)]).reshape(3, 2, 4, -1)
    result = identify(x)
    assert result == (r["profile"], r["level"], r["combined"])
    assert identify(x[[0, 0]])[:2] == (r["within"], r["local"])
    assert identify(x[[0, 2]])[:2] == (r["third"], r["third_db"])

    def changed(a):
        distance = np.sum((a[-1]-a[:3].mean(axis=0))**2)
        return int(distance > max(np.sum((a[i]-a[(i+1) % 3])**2) for i in range(3)))

    alarm = changed(x[0, 0, :, 1:])
    assert alarm == r["flag"]
    assert changed(x[0, 1, :, 1:]) == r["own"]
    assert changed(x[0, 0, :, :1]) == r["loud"]
    assert [changed(ch[0, :, 1:]) for ch in x[1:]] == r["repeat"]
    gaps = np.diff(marks[0, 4:])
    m = sorted(gaps)[1]
    assert m == r["m"]
    busy, weak = check_state(f, marks, r["file"])
    assert (busy, weak) == (r["busy"], r["weak"])
    base = (1+busy+weak+int(20*max(abs(gaps-m)) > m))/10
    assert abs(base-r["base"]) < 1e-10
    if "follow" not in r:
        assert r["status"] == "missing"
        return result, None
    last = np.array(r["follow"])
    gap = last[0]-marks[0, 7]
    assert gap == r["gap"]
    assert max(abs(last[1:]-last[0]-delays[:, 1, 3])) <= 150
    usable = gap > 12500 and np.all(last > marks[:, 3])
    assert usable == (r["status"] == "ok")
    if usable and gap != r["alternative"]:
        earlier = check_interior(f, marks[:, 7], r["alternative"])
        if layout is not None:
            for name, t, ch, radius in [("2023-12-19--22-00-00.flac", 28286776, 5, 175000),
                                        ("2023-12-21--22-00-00.flac", 2701790, 3, 75000)]:
                if r["file"] == name and r["t"] == t:
                    check_extra(layout, f, r, earlier, ch, radius)
    event = int(abs(gap-m) > m/10)
    return result, [(base+bump-event)**2 for bump in (0, .1*alarm)] if usable else None


def main(root, log, extra):
    if log is None:
        check_tags(root)
        return
    files, pairs, errors = [defaultdict(list) for _ in range(3)]
    for line in log.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("buoy {"):
            r = json.loads(line[5:])
            wav = root/"2023-12-19--22-10-13--fully_annotated_clip.wav"
            with sf.SoundFile(wav) as f:
                x = np.array([[extract(f, t, ch+1) for t in r["ticks"][ch]]
                              for ch in range(2)]).reshape(2, 2, 4, -1)
            assert identify(x) == (r["profile"], r["level"], r["combined"])
            print("buoy", r["ticks"][0][-1], identify(x))
        if line.startswith("trial "):
            r = json.loads(line[6:])
            files[r["file"]].append(r)
    for name, trials in files.items():
        seen = set()
        with sf.SoundFile(root/Path(name).name) as f:
            for r in trials:
                assert seen.isdisjoint((r["a"][0], r["t"]))
                seen.update((r["a"][0], r["t"]))
                scores, loss = check_row(f, r, root if extra else None)
                pairs[name[:10]].append(scores)
                if loss is not None:
                    errors[name[:10]].append(loss)
    for label, groups in [("profile level combined", pairs), ("Brier base A", errors)]:
        for day, values in groups.items():
            print(day, label, len(values), np.mean(values, axis=0).round(7))
        if groups:
            dates = [np.mean(v, axis=0) for v in groups.values()]
            print(label, "equal dates", [round(fmean(x), 8) for x in zip(*dates)])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("log", type=Path, nargs="?")
    p.add_argument("--day", action="store_true", help="check timing against all 21 tag sheets")
    p.add_argument("--extra", action="store_true", help="also recheck B2 and C with channels.yaml")
    p.add_argument("--example", action="store_true", help="one bottom FLAC and channels.yaml only")
    args = p.parse_args()
    if args.extra and not args.log:
        p.error("--extra takes a dev log")
    if args.example:
        if args.log or args.day:
            p.error("--example takes only the input directory")
        example(args.root)
    elif args.day:
        if args.log:
            p.error("--day takes only the input directory")
        day_links(args.root)
    else:
        main(args.root, args.log, args.extra)
