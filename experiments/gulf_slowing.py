"""T02 #2615. Forecast loss of a Gulf angle track while both tracks are present."""
import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path
from statistics import median

import numpy as np

from .pace_transfer import ridge

PARTS = ("canyon2018", "rest2018", "canyon2019", "slope2019")


def read(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def inputs(folder):
    for line in Path(__file__).with_name("gulf-slowing.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((folder/name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    sites = defaultdict(list)
    for r in read(folder/"inputs.csv"):
        _, site, _, file = r["file"].split("/")
        name = Path(file).stem[5:]
        stamp = datetime.strptime(name, "%Y_%m%d_%H%M%S").replace(tzinfo=UTC)
        sites[site].append((int(stamp.timestamp()), name))
    clock = {}
    for site, times in sites.items():
        key = site.split("_")[-1] + site.split("_")[-2]
        times.sort()
        for (t, name), (n, _) in pairwise(times + [(times[-1][0]+13740, "")]):
            clock[key, name] = t, min(t+13740, n)
    for part in PARTS:
        ids = {r["whale"]: r["file"] for r in read(folder/f"whales-{part}.csv")}
        tracks = defaultdict(lambda: defaultdict(dict))
        for r in read(folder/f"minutes-{part}.csv.gz"):
            k, t = r["whale"], int(r["time"])
            a = tracks[ids[k]][k]
            assert t not in a
            # Keep exact printed units when testing for ties or 0.080 separation.
            a[t] = round(float(r["interval"])*10000), round(float(r["sine"])*1000)
        ok = {frozenset((r["whale"], r["other"])) for r in read(folder/f"pairs-{part}.csv")
              if float(r["repeats"]) <= .20 and float(r["twin"]) <= .25}
        for name, group in tracks.items():
            start, end = clock[part.replace("rest", "canyon"), name]
            assert all(list(x) == sorted(x) for x in group.values())
            yield part, name, start, end, group, ok


def history(track, c, start):
    if c not in track:
        return
    times = [t for t in track if t <= c]
    if times[0] < start+60 or len(times) < 8 or c-times[0] < 480:
        return
    if any(track[t][0] <= 0 for t in times):
        return
    blocks = []
    for end in (c, c-120, c-240):
        v = [track[t][0] for t in (end, end-60) if t in track]
        if not v:
            return
        blocks.append(median(v))
    hits, last = 0, start-60
    for t in times:
        if t-last >= 60:
            hits += 1
            last = t
    recent = {t: track[t][1] for t in times if t >= c-300}
    features = [c-times[0], len(recent), max(y-x for x, y in pairwise(times)),
                recent[c]/1000, (recent[c]-track[times[0]][1])/1000,
                sum(blocks)/30000, abs(blocks[0]-blocks[1])/10000]
    return features, -np.sign(np.diff(blocks)), recent, hits


def choose(heard, b, c):
    angles = heard[b][2]
    options = {}
    for k, (_, _, x, _) in heard.items():
        shared = x.keys() & angles.keys()
        if k == b or len(shared) < 5 or any(abs(x[t]-angles[t]) < 80 for t in shared):
            continue
        options[k] = len(shared), abs(x[c]-angles[c]), -x[c]
    if options:
        a = max(options, key=options.get)
        if list(options.values()).count(options[a]) == 1:
            n, width, _ = options[a]
            return a, [width/1000, n, len(heard)]


def decisions(files, pad=690, screen=False, inclusive=True):
    drop = Counter()
    for part, name, start, end, tracks, ok in files:
        for c in range(start+30, end-29-pad, 300):
            heard = {k: v for k, x in tracks.items() if (v := history(x, c, start))}
            drop["history"] += sum(c in x for x in tracks.values()) - len(heard)
            for b, (own, signs, _, hits) in heard.items():
                if hits < 13:
                    drop["short"] += 1
                    continue
                match = choose(heard, b, c)
                if not match:
                    drop["no_partner_or_tie"] += 1
                    continue
                a, shared = match
                if screen and frozenset((a, b)) not in ok:
                    drop["echo_or_unchecked"] += 1
                    continue
                new, old = heard[a][1]
                after = max(tracks[b])-c
                y = int(after < 300 or (inclusive and after == 300))
                yield (start//86400, part[-4:], (part, name, b), c, a, own+list(signs),
                       heard[a][0]+shared, new, old, y)
    print("excluded", dict(drop))


def score(rows):
    day, season, b, _, _, own, other, new, old, y = map(np.array, zip(*rows))
    pairs = {(r[2], r[4]) for r in rows}
    donors = {(*k[:2], a) for k, a in pairs}
    print(len({k[:2] for k, _ in pairs}), "files", len(pairs), "ordered pairs",
          len(donors), "A tracks", len(donors | {k for k, _ in pairs}), "tracks overall",
          len({r[2] for r in rows if r[-1]}), "distinct B ends")
    days = np.unique(day)
    print(len(days), "days", len(set(map(tuple, b))), "B tracks", len(y), "forecasts",
          sum(y), "ends")
    for sign in (-1, 0, 1):
        print("sign", sign, "ends", y[new == sign].sum(), "of", sum(new == sign))
    # Post-score diagnostic. Use each B track's own mix of current signs.
    groups = defaultdict(list)
    for i, key in enumerate(map(tuple, b)):
        groups[key].append(i)
    mix = np.empty((len(y), 3))
    for g in groups.values():
        mix[g] = np.bincount(new[g].astype(int)+1, minlength=3)/len(g)
    print("B tracks with both signs", sum(np.ptp(new[g]) == 2 for g in groups.values()))
    losses = []
    extra = []
    for d in days:
        train, test = abs(day-d) > 1, day == d
        if not train.any():
            print("no training")
            return
        k = test[~train]
        base, joint = [ridge(x, y, train)[k].clip(.01, .99) for x in (own, np.c_[own, other])]
        pred = np.array([base, joint, joint+.03*new[test], joint+.03*old[test]]).clip(.01, .99)
        losses.append(((pred-y[test])**2).mean(axis=1))
        alt = np.array([np.full(len(base), y[train].mean()), base+.03*new[test],
                        base+.03*old[test]]).clip(.01, .99)
        rotated = np.clip(base[:, None]+[-.03, 0, .03], .01, .99)
        err = (mix[test]*(rotated-y[test, None])**2).sum()/sum(test)
        extra.append([*((alt-y[test])**2).mean(axis=1), err])
    losses = np.array(losses)
    print("mean B, joint, current, older", losses.mean(axis=0))
    print("post-score rate, B+current, B+older, B+rotations", np.mean(extra, axis=0))
    print("days better than B", (np.array(extra) < losses[:, :1]).sum(axis=0))
    for year in sorted(set(season)):
        which = np.isin(days, day[season == year])
        print(year, which.sum(), "days", sum(season == year), "decisions", losses[which].mean(axis=0))
    gains = losses[:, 1]-losses[:, 2]
    if len(days) > 1:
        omit = (gains.sum()-gains)/(len(days)-1)
        print("omit-one gain range", round(omit.min(), 8), round(omit.max(), 8))


def check():
    tr = {t: (5000, 20) for t in range(90, 1800, 30)}
    c = 930
    h = history(tr, c, 0)
    assert h[3] == 15 and not any(h[1])
    assert history({t: tr[t] for t in tr if t <= c}, c, 0)[0] == h[0]
    a = history({t: (5000, 100) for t in tr}, c, 0)
    assert choose({"a": a, "b": h}, "b", c)[0] == "a"
    assert choose({"a": a, "b": h, "d": a}, "b", c) is None


if __name__ == "__main__":
    check()
    data = list(inputs(Path(sys.argv[1])))
    for pad, screen, inclusive in ((690, False, True), (690, True, True),
                                   (1290, False, True), (690, False, False)):
        print("coverage", pad, "echo check", screen, "include right edge", inclusive)
        score(list(decisions(data, pad, screen, inclusive)))
