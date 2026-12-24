"""Independent arithmetic using T-509's Decimal reader, not its scorer."""
import csv
import hashlib
import sys
from bisect import bisect_right
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shallow-search"))
import check as ref


def segments(data, march, april):
    """Run each direction separately with constant lag on each seam side."""
    traces, times, line = data
    for u, v, offset in ref.PAIRS:
        for a, b, delta in [(u, v, D(offset)), (v, u, -D(offset))]:
            if "078c" in (a, b):
                broken, edge, step = "078c", D("16345.6"), march
            elif "091a" in (a, b):
                broken, edge, step = "091a", D("6432.4"), april
            else:
                yield from ref.collect(data, a, b, delta, 60)
                continue
            for after in [False, True]:
                correction = step if after else D(0)
                lag = delta + (correction if b == broken else -correction)
                local = data
                if after and broken == "091a":
                    # Align search detections to native pressure for this segment.
                    aligned = [t-step for t in times[broken]]
                    ids = dict(zip(aligned, map(line[broken].get, times[broken])))
                    local = traces, times | {broken: aligned}, line | {broken: ids}
                for e in ref.collect(local, a, b, lag, 60):
                    if b == broken:
                        start, end = e.sec-600, e.sec+190
                    else:
                        start, end = e.sec+lag-45, e.sec+lag
                    if (after and start >= edge) or (not after and end <= edge-D(".1")):
                        yield e


def leaks(data, original, march, april):
    motion = clicks = late = 0
    for e in original:
        a, start, end, *_ = e.checks
        if a not in ("078c", "091a"):
            continue
        shift = D("2466.84") if a == "078c" else D("-2011.47")
        now = e.sec-shift
        sensor = (10*(now-5))//1/10
        if a == "078c":
            sensor += march if sensor >= D("16345.6") else 0
            marks = [t for t, i in data[2][a].items() if start <= i <= end]
            n = sum(t >= D("16345.6") and t+march > now for t in marks)
            clicks += n > 0
            late += n
        elif sensor >= D("6432.4"):
            sensor += april
        motion += sensor > now
    return motion, clicks, late


def restrict(data, rows, bounds):
    traces = data[0]
    worn, early, first = [], [], []
    previous = {}
    for e in rows:
        a, b = e.checks[0], e.b
        lag = next(D(d) if a == u else -D(d) for u, v, d in ref.PAIRS if a in (u, v))
        t = e.sec+lag
        for tag, edge in [("078c", D("16345.6")), ("091a", D("6432.4"))]:
            if b == tag and e.sec >= edge:
                t += D("11.23")
            if a == tag and t >= edge:
                t -= D("11.23")
        if not (bounds[b][0]+600 <= e.sec < bounds[b][1]-190
                and bounds[a][0]+45 <= t < bounds[a][1]):
            continue
        worn.append(e)
        if (b == "078c" and e.sec > 16345) or (a == "078c" and t > 16345):
            continue
        j = 10*e.sec
        states = (ref.motion(traces[b], i) for i in range(j, j-251, -1))
        if any(v >= .2 or pitch < -5 for _, v, pitch in states):
            continue
        early.append(e)
        if b not in previous or max(traces[b][0][previous[b]:j+1]) > 10:
            first.append(e)
            previous[b] = j
    return worn, early, first


def evaluate(rows):
    train = [e for e in rows if e.b[:3] != "091"]
    daily = {}
    for e, (p, _, f, _) in zip(rows, ref.forecasts(train, rows)):
        y = int(e.tick > 0)
        daily.setdefault(e.b[:3], []).append(((p-y)**2, (f-y)**2))
    dev = [list(map(mean, zip(*v))) for d, v in daily.items() if d != "091"]
    return [*map(mean, zip(*dev)), *map(mean, zip(*daily["091"]))]


def main(root):
    path = root/"deployments.csv"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    with path.open() as f:
        bounds = {r["tag"][-4:]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
                  for r in csv.DictReader(f)}
    data = ref.read(root)
    original = list(ref.rebuild(data, ref.PAIRS))
    print("original", len(original), evaluate(original))
    for m in ["9", "13", "17", "11.23"]:
        for n in ["11.268", "11.23"]:
            corrected = list(segments(data, D(m), D(n)))
            print(m, n, leaks(data, original, D(m), D(n)), len(corrected), evaluate(corrected))
    worn, early, first = restrict(data, corrected, bounds)
    for group in [worn, early, first]:
        print("n", len(group), evaluate(group))
        train = [e for e in group if e.b[:3] != "091"]
        later = [e for e in group if e.b[:3] == "091"]
        print("April force slower", mean((1/(1+(1/p-1)*2**q)-int(e.tick > 0))**2
                                         for e, (p, q, _, _) in zip(later, ref.forecasts(train, later))))
    train = [e for e in first if e.b[:3] != "091"]
    for e, (p, _, f, _) in zip(first, ref.forecasts(train, first)):
        print("decision", e.b, e.sec, int(e.fast), e.tick, p, f)
        if e.tick:
            pitch = (ref.motion(data[0][e.b], i)[2] for i in range(e.sec*10+1, e.tick+1))
            print("first tilt tick", e.sec*10+next(i for i, v in enumerate(pitch, 1) if v < -5))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
