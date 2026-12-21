"""Compare turns before wearer and other credits on the same tag and recording."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from itertools import product
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

NS = 10**9
MS = 10**6
RETAGS = "dswp-2014-2016-retagged-maor-2025.csv"
RELEASE = {"sw061b": 26830, "sw085a": 34260, "sw106a": 30655, "sw106b": 32175, "sw114b": 23390}
RETURNING = {"sw085a", "sw097a"}
HIGH_RATE = {"sw133b", "sw134a"}
YEARS = {14: ("106a", "106b", "114b"), 15: ("061b", "085a", "097a", "100a", "100b"),
         16: ("103a", "115b", "133a", "133b", "134a")}


class Mark(NamedTuple):
    row: int
    tag: str
    rec: str
    start: int
    end: int
    gaps: tuple
    wearer: bool | None
    name: str = ""


class Opening(NamedTuple):
    mark: Mark
    other_row: int
    issue: int
    counts: tuple
    exact_rec: bool
    clear: bool


class Pair(NamedTuple):
    day: str
    wearer: Opening
    other: Opening
    turns: np.ndarray
    level: bool


def read_marks(path, retagged=False):
    def ns(t):
        return round(Decimal(t or "0")*NS)

    table = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = row["REC"][:6]
            start = ns(row["TsTo"])
            if not retagged and tag == "sw133a":
                start -= 7446335500000
            gaps = tuple(ns(row.get(f"ICI{k}")) for k in range(1, int(row["nClicks"])))
            wearer = {"0.0": False, "1.0": True}.get(row["Focal"]) if retagged else row["Whale"] == "1"
            table[tag].append(Mark(i, tag, row["REC"], start, start+ns(row["Duration"]), gaps, wearer,
                                   row.get("Name", "")))
    return table


def same(a, b):
    return len(a) == len(b) and all(abs(x-y) <= 2*MS for x, y in zip(a, b))


def link(first, second):
    def usable(m):
        return len(m.gaps) >= 4 and min(m.gaps[:4]) > 0

    a, b = [m for m in first if usable(m)], [m for m in second if usable(m)]
    candidates = [(u, v) for u in a for v in b if abs(u.start-v.start) <= 5*MS and same(u.gaps[:4], v.gaps[:4])]
    left = Counter(u.row for u, _ in candidates)
    right = Counter(v.row for _, v in candidates)
    return {u.row: v for u, v in candidates if left[u.row] == right[v.row] == 1}


def reject(table, mark, t):
    if min(mark.gaps) <= 0:
        return "missing interval"
    if mark.start <= t or any(t <= c.start < mark.start for c in table[mark.tag]):
        return "intervening"
    if any(c.row != mark.row and mark.start <= c.start <= mark.start+sum(mark.gaps[:4])
           for c in table[mark.tag]):
        return "competing"
    for tag, rows in table.items():
        if tag != mark.tag and tag[:5] == mark.tag[:5]:
            for c in rows:
                if same(c.gaps, mark.gaps) and (tag < mark.tag or (mark.wearer and c.wearer)):
                    return "duplicate"
    return None


def select(primary, secondary, tag, valid, step):
    a, b = primary[tag], secondary[tag]
    matches = link(a, b)
    cuts, kept = Counter(), []
    for m in a:
        n = matches.get(m.row)
        if len(m.gaps) < 4:
            cuts["short"] += 1
            continue
        if n is None or m.wearer is None or n.wearer != m.wearer:
            cuts["no agreed credit"] += 1
            continue
        t = (m.start-250*MS)//(500*MS)*(500*MS)
        reason = reject(primary, m, t) or reject(secondary, n, t)
        if reason:
            cuts[reason] += 1
            continue
        i = (t-1)//step
        if i < 10*NS//step or i >= len(valid) or not valid[i-10*NS//step:i+1].all():
            cuts["coverage"] += 1
            continue
        prior = [c for c in a if c.start < t]
        counts = tuple(sum(c.wearer == role and c.start >= t-30*NS for c in prior) for role in (True, False))
        clear = all(c.end <= t-300*MS for c in prior)
        kept.append(Opening(m._replace(name=n.name), n.row, t, counts, m.rec == n.rec, clear))
    print("selection", tag, len(a), dict(cuts), "kept", len(kept), "wearer", sum(e.mark.wearer for e in kept))
    return kept


def match(openings):
    options = []
    for a in openings:
        if not a.mark.wearer:
            continue
        for b in openings:
            if b.mark.wearer or a.mark.tag != b.mark.tag or a.mark.rec != b.mark.rec:
                continue
            diff = sum(abs(x-y) for x, y in zip(a.counts, b.counts))
            gap = abs(a.issue-b.issue)
            if diff <= 1 and gap >= 2*NS:
                options.append((diff, gap, a.mark.row, b.mark.row, a, b))
    used = set()
    for _, _, i, j, a, b in sorted(options):
        if i not in used and j not in used:
            used.update((i, j))
            yield a, b


def turns(head, pitch, step, t):
    # Compute each endpoint separately since one second spans 12.5 samples on 134a.
    endpoints = (t-1-np.arange(7)*NS)//step
    width = NS//(2*step)
    idx = endpoints[:, None]-np.arange(width)
    weight = np.cos(pitch[idx])
    x = (weight*np.cos(head[idx])).mean(axis=1)
    y = (weight*np.sin(head[idx])).mean(axis=1)
    level = np.max(abs(pitch[endpoints[1]-width+1:endpoints[0]+1])) < np.pi/3
    return 100*abs(x[1:]*y[:-1]-y[1:]*x[:-1]), level


def pairs(root):
    hashes = {}
    for manifest in ("inputs.sha256", "recipient-pace.sha256"):
        for line in Path(__file__).with_name(manifest).read_text().splitlines():
            digest, name = line.split()
            hashes[name] = digest

    def checked(name, key=None):
        path = root/name
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[key or name]:
            raise ValueError(f"Check release of {name}")
        return path

    raw = read_marks(checked("S01/sperm-whale-dialogues.csv"))
    alt = read_marks(checked("S22/"+RETAGS, "retagged/"+RETAGS), True)
    if any(len(m.gaps) >= 4 for m in raw["sw114a"]):
        raise ValueError("Check 114a for long calls")
    print("selection sw114a", len(raw["sw114a"]), "short, kept 0")
    openings = []
    result = []
    for year, tags in YEARS.items():
        for suffix in tags:
            tag = "sw"+suffix
            day = datetime.strptime(str(year)+suffix[:3], "%y%j").date().isoformat()
            rate = 13 if tag in HIGH_RATE else 10
            path = checked(f"S06/sw{year}_{suffix}prh{rate}.mat")
            fields = ["pitch", "head", "p", "roll", "A"]
            data = loadmat(path, squeeze_me=True, variable_names=fields+["fs"])
            step = 80*MS if rate == 13 else 100*MS
            if data["fs"] != NS/step:
                raise ValueError(f"Unexpected sample rate on {tag}")
            valid = np.isfinite(np.column_stack([data[f] for f in fields])).all(axis=1)
            if tag in RELEASE:
                valid = valid[:(RELEASE[tag]-30)*NS//step]
            if suffix in ("100b", "133b"):
                print("pitch", tag, np.isfinite(data["pitch"]).sum(), "of", len(data["pitch"]))
            primary = alt if tag == "sw103a" else raw
            rows = select(primary, alt, tag, valid, step)
            if tag not in RETURNING | {"sw103a"}:
                openings.extend(rows)
            for a, b in match(rows):
                values, level = zip(*(turns(data["head"], data["pitch"], step, r.issue) for r in (a, b)))
                result.append(Pair(day, a, b, np.array(values), all(level)))
    print("primary eligible", len(openings), "wearer", sum(e.mark.wearer for e in openings),
          "recordings", len({e.mark.rec for e in openings}), "tags", len({e.mark.tag for e in openings}),
          "dates", len({e.mark.tag[:5] for e in openings}))
    return result


def time_check(rows, unique, by_day):
    # Keep a date intact even if it connects two different repeat wearers.
    dates = defaultdict(set)
    for r in rows:
        dates[r.wearer.mark.name].add(r.day)
    groups = []
    for group in dates.values():
        joined = group.union(*(g for g in groups if g & group))
        groups = [g for g in groups if not g & group] + [joined]
    blocks = [next(i for i, g in enumerate(groups) if d in g) for d in unique]
    centered = by_day[:, :6] - .5
    observed = abs(centered.mean(axis=0)).max()
    maxima = [abs(np.array(signs)[blocks] @ centered / len(unique)).max()
              for signs in product([-1, 1], repeat=len(groups))]
    print("wearer groups", *map(sorted, groups))
    print("largest deviation", observed, "as large", sum(m >= observed-1e-12 for m in maxima), "of", len(maxima))


def summary(label, rows):
    if not rows:
        print(label, "no pairs")
        return
    days = np.array([r.day for r in rows])
    diff = np.array([r.turns[1]-r.turns[0] for r in rows])
    earlier = diff[:, 1:].mean(axis=1)

    def share(e):
        return (1+e.counts[0])/(sum(e.counts)+2)

    history = [share(r.wearer)-share(r.other) for r in rows]
    hit = (1+np.sign(np.column_stack((diff, earlier, diff[:, 0]-earlier, history))))/2
    unique = np.unique(days)
    by_day = np.array([hit[days == d].mean(axis=0) for d in unique])
    print(label, len(rows), "dates", len(unique), "hits", hit[:, 0].sum(), "balanced", *by_day.mean(axis=0))
    if label in ("primary", "without 061b", "no overlap"):
        print("pooled hits", *hit[:, :6].sum(axis=0))
    if label != "primary":
        return
    rec = np.array([r.wearer.mark.rec for r in rows])
    print("recordings", len(set(rec)), "tags", len({r.wearer.mark.tag for r in rows}))
    for d, scores in zip(unique, by_day):
        print("date", d, sum(days == d), hit[days == d, 0].sum(), *scores)
    excess = by_day[:, 0]-.5
    shifts = [np.dot(signs, excess) for signs in product([-1, 1], repeat=len(excess))]
    print("as favorable", sum(s >= excess.sum()-1e-12 for s in shifts), "of", len(shifts))
    for keys in (days, rec):
        deletions = []
        for omit in np.unique(keys):
            keep = keys != omit
            score = np.mean([hit[keep & (days == d), 0].mean() for d in np.unique(days[keep])])
            deletions.append((float(score), str(omit)))
        print("deletion range", min(deletions), max(deletions))
    times = defaultdict(list)
    for i, r in enumerate(rows):
        a, b = r.wearer, r.other
        print("pair", r.day, a.mark.tag, a.mark.row, b.mark.row, a.other_row, b.other_row,
              *a.counts, *b.counts, *r.turns[:, 0], *diff[i], hit[i, 0])
        times[a.mark.tag].extend([(a.issue, i), (b.issue, i)])
    # On a half-second grid, both sample rates overlap only at separations of 0, 0.5 or 1 s.
    overlaps = [(i, j) for starts in times.values() for k, (x, i) in enumerate(starts)
                for y, j in starts[:k] if abs(x-y) <= NS]
    omitted = {i for link in overlaps for i in link}
    print("overlapping windows", len(overlaps), "pairs involved", len(omitted))
    time_check(rows, unique, by_day)
    summary("without 061b", [r for r in rows if r.wearer.mark.tag != "sw061b"])
    summary("no overlap", [r for i, r in enumerate(rows) if i not in omitted])


def main(root):
    rows = pairs(root)
    primary = [r for r in rows if r.wearer.mark.tag not in RETURNING | {"sw103a"}]
    print("order: final, lags 1 to 5, earlier mean, difference, history")
    summary("primary", primary)
    for key, check in (
        ("identical counts", lambda r: r.wearer.counts == r.other.counts),
        ("exact REC", lambda r: r.wearer.exact_rec and r.other.exact_rec),
        ("10 Hz", lambda r: r.wearer.mark.tag not in HIGH_RATE),
        ("clear", lambda r: r.wearer.clear and r.other.clear),
        ("level", lambda r: r.level),
    ):
        summary(key, list(filter(check, primary)))
    summary("including returning", [r for r in rows if r.wearer.mark.tag != "sw103a"])
    summary("103a", [r for r in rows if r.wearer.mark.tag == "sw103a"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
