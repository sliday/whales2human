"""Post-score audit: two rows, one PCM sample? Only public release indices are printed."""

import csv
import hashlib
import runpy
import sys
import wave
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

m = runpy.run_path(str(Path(__file__).with_name("bend.py")))
FS = 120000
URL = "https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/"


def sample(v, k):
    return FS // 2 + round(FS * sum(Decimal(v[f"ICI{i}"]) for i in range(1, k)))


def ipi(v, k):
    value = Decimal(v.get(f"IPI{k}") or "0")
    return value if value.is_finite() and value > 0 else None


def band(d):
    return bisect_right([10, 100, 1000, 2000], abs(d))


def align(a, b, rough, width):
    # Check every candidate, including when repeated bytes permit multiple placements.
    answers = []
    for lag in range(rough - 600, rough + 601):
        ia = max(0, lag) * width
        ib = max(0, -lag) * width
        n = min(len(a) - ia, len(b) - ib)
        if n < 1200 * width or a[ia : ia + 128] != b[ib : ib + 128]:
            continue
        if a[ia : ia + n] == b[ib : ib + n]:
            answers.append(lag)
    return answers[0] if len(answers) == 1 else None


def raw(root):
    path = Path(root) / "retag.csv"
    hashes = {
        name: h
        for h, name in (
            s.split()
            for s in Path(__file__).with_name("stereo.sha256").read_text().splitlines()
        )
    }
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != hashes["S19A/dswp-2014-2016-retagged-maor-2025.csv"]
    ):
        raise ValueError(path.name)
    panels = {k: defaultdict(list) for k in ["fit", "main"]}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = dict(enumerate(csv.DictReader(stream), 2))
    for i, v in rows.items():
        rec = v["REC"]
        if rec[:6] in m["FIT"]:
            key = "fit"
        elif rec[:6] in m["MAIN"]:
            key = "main"
        else:
            continue
        ts = [m["us"](v["TsTo"])]
        for k in range(1, int(v["nClicks"])):
            d = m["us"](v.get(f"ICI{k}") or 0)
            if d <= 0:
                break
            ts.append(ts[-1] + d)
        panels[key][rec].append(m["Call"](rec, i, int(v["Whale"]), tuple(ts)))
    # Sequence join from #748. No substitution of missing row ids.
    r = range(2, 220)
    recs = list(dict.fromkeys(rows[i]["REC"] for i in r))
    order = sorted(
        r, key=lambda i: (recs.index(rows[i]["REC"]), int(rows[i]["Whale"]), i)
    )
    if any(rows[i]["REC"][:6] != "sw061b" for i in order):
        raise ValueError("unexpected deployment")
    clips = dict(zip(order, (i for i in range(1204, 1423) if i != 1390), strict=True))
    return rows, panels, clips, hashes


def nearby(groups):
    for _, g in sorted(groups.items()):
        for a, b, _, _ in m["starts"](sorted(g, key=lambda c: (c.first, c.i))):
            if m["copy"](a, b):
                continue
            for x, t in enumerate(a.ts, 1):
                for y, u in enumerate(b.ts, 1):
                    if abs(t - u) < 10000:
                        yield a.i, b.i, x, y, u - t


def fingerprint(events, rows):
    print(
        "band_us total both_positive identical missing comparable exact_on_subset decoy_expected"
    )
    for ix, lo in enumerate([0, 10, 100, 1000, 2000]):
        same = valid = total = matched = 0
        decoys = []
        for i, j, x, y, d in events:
            if band(d) != ix:
                continue
            total += 1
            p, q = ipi(rows[i], x), ipi(rows[j], y)
            if p is None or q is None:
                continue
            valid += 1
            same += p == q
            others = [
                v
                for z in range(1, int(rows[j]["nClicks"]) + 1)
                if z != y and (v := ipi(rows[j], z)) is not None
            ]
            if others:
                decoys.append(mean(p == w for w in others))
                matched += p == q
        print(
            lo,
            total,
            valid,
            same,
            total - valid,
            len(decoys),
            matched,
            round(sum(decoys), 5),
        )


def load(directory, clip, hashes, v):
    name = f"{clip}.wav"
    path = Path(directory) / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes["S07/" + name]:
        raise ValueError(name)
    with wave.open(str(path)) as f:
        if f.getnchannels() != 2 or f.getframerate() != FS or f.getcomptype() != "NONE":
            raise ValueError(name)
        if abs(f.getnframes() - (Decimal(v["Duration"]) + 1) * FS) > 1:
            return None
        return f.readframes(f.getnframes()), f.getsampwidth() * 2


def stereo(directory, events, rows, clips, hashes):
    print(
        "rowA rowB clickA clickB wavA wavB table_us crop_offset_frames B_minus_A_frames same_ipi"
    )
    counts = Counter()
    offsets = {}
    addresses = []
    for i, j, x, y, d in events:
        if (i, j) not in offsets:
            a = load(directory, clips[i], hashes, rows[i])
            b = load(directory, clips[j], hashes, rows[j])
            approx = round((Decimal(rows[j]["TsTo"]) - Decimal(rows[i]["TsTo"])) * FS)
            offsets[i, j] = (
                None
                if not a or not b or a[1] != b[1]
                else align(a[0], b[0], approx, a[1])
            )
        lag = offsets[i, j]
        diff = None if lag is None else sample(rows[j], y) + lag - sample(rows[i], x)
        p, q = ipi(rows[i], x), ipi(rows[j], y)
        state = (
            "missing" if p is None or q is None else "same" if p == q else "different"
        )
        print(i, j, x, y, clips[i], clips[j], d, lag, diff, state)
        key = (
            "unresolved"
            if diff is None
            else "zero"
            if diff == 0
            else "one"
            if abs(diff) == 1
            else "larger"
        )
        counts[key, state] += 1
        if diff is not None:
            addresses.append(diff)
    print("pairs", len(offsets), "separations", len(events), sorted(counts.items()))
    print(
        "exact on shifting second address by -1,0,+1",
        *(addresses.count(-s) for s in [-1, 0, 1]),
    )


def sensitivity(root):
    store = m["panels"](root)
    lib = m["library"](c for rec in store["fit"] for c in rec)
    ps, _ = m["analyze"](store["main"], lib)
    lookup = {c.i: c.ts for rec in store["main"] for c in rec}

    def closest(p, target):
        return min(
            abs(t - u)
            for t in lookup[p.ai]
            for u in (lookup[p.bi][p.k : p.k + 1] if target else lookup[p.bi])
        )

    for threshold in [100, 2000]:
        m["report"](
            f"pair-clean-{threshold}", [p for p in ps if closest(p, False) >= threshold]
        )
    for flag in (True, False):
        m["report"](
            f"outcome-shared-{flag}",
            [p for p in ps if (closest(p, True) < 2000) == flag],
        )


def main(root, directory):
    rows, panels, clips, hashes = raw(root)
    events = {name: list(nearby(group)) for name, group in panels.items()}
    audio = [e for e in events["fit"] if e[0] in clips and e[1] in clips]
    if directory == "--list":
        for v in sorted({clips[i] for e in audio for i in e[:2]}):
            print(hashes[f"S07/{v}.wav"], f"{v}.wav", f"{URL}{v}.wav", sep="\t")
        return
    for name, entries in events.items():
        print("S19A", name)
        fingerprint(entries, rows)
    sensitivity(root)
    if directory != "--tables":
        stereo(directory, audio, rows, clips, hashes)


if __name__ == "__main__":
    main(*sys.argv[1:])
