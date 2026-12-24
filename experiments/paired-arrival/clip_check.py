"""T-2608. Search S04 and check S07 coverage, with the T-749 detector unchanged."""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from marks import verify
import two_tag_labels as detector
from arrival import ROUNDING, corroborate, locate

OFFSETS = {("a15", "b19"): 1.190, ("a16", "b21"): -18.280}
OFFSETS.update({(b, a): -dt for (a, b), dt in OFFSETS.items()})


def read(folder, prefix="sw140"):
    names = set()
    for manifest in ("inputs.sha256", "may-audio.sha256", "sensor-shape.sha256"):
        for line in (HERE.parent / manifest).read_text(encoding="utf-8").splitlines():
            if prefix in line:
                digest, rel = line.split()
                path = folder / Path(rel).name
                verify(path, digest)
                if path.suffix == ".flac":
                    names.add(path)
    if len(names) != {"sw140": 21, "sw143": 9}[prefix]:
        raise ValueError("Incomplete clip list")
    clips, queries = {}, []
    tally = Counter()
    for path in sorted(names):
        tag = path.stem[5] + path.stem.split("_")[-1]
        info = detector.sf.info(path)
        if info.channels != 1 or info.samplerate != 60_000:
            raise ValueError("Expected 60 kHz mono")
        clips[tag] = detector.clicks_of(path)
        for row in detector.read_rows(path.with_suffix(".xls")):
            q = np.array(row["toa"][:6])
            if len(q) < 6:
                tally["short"] += 1
            elif np.min(np.diff(q)) <= 0.004:
                tally["close"] += 1
            else:
                tally["used"] += 1
                queries.append((tag, q))
    print(
        "clips, seconds, detections, clipped",
        len(clips),
        round(sum(c["dur"] for c in clips.values()), 2),
        sum(len(c["onset"]) for c in clips.values()),
        sum(int(c["clip"].sum()) for c in clips.values()),
    )
    print(prefix, "worksheets", dict(tally), "source clips", len({src for src, q in queries}))
    return clips, queries


def placements(q, c, key, rev):
    q = np.asarray(q)
    if rev:
        q = q[-1] - q[::-1]
    return locate(q, c[key], c["clip"])


def controls(clips, queries, key, rev):
    stats = defaultdict(Counter)
    by_source = defaultdict(Counter)
    for src, q in queries:
        for dst, c in clips.items():
            found = placements(q, c, key, rev)
            offset = OFFSETS.get((src, dst))
            if src == dst:
                label, offset, tol = "own", 0.0, 0.002
            elif offset is not None:
                label = "partner" if 0 <= q[0] + offset and q[-1] + offset < c["dur"] else "outside"
                tol = 0.040
            else:
                label = "same-tag wrong" if src[0] == dst[0] else "other-tag wrong"
            out = stats[label]
            out["checks"] += 1
            out["hits"] += bool(found)
            out["placements"] += len(found)
            if offset is not None:
                close = [flag for t, flag in found if abs(t - (q[0] + offset)) <= tol + ROUNDING]
                out["correct"] += bool(close)
                out["wrong locations"] += len(found) - len(close)
                out["clean unique"] += len(found) == 1 and close == [False]
                if label != "outside":
                    by_source[src][label] += bool(close)
                    by_source[src][label + " n"] += 1
    for label, count in sorted(stats.items()):
        print("  ", label, dict(count))
    if not rev:
        print("  by query clip", {k: dict(v) for k, v in by_source.items()})


def search(clips, may, key, rev):
    stat = Counter()
    for pair in may:
        choices = []
        for side, q in zip("ab", pair):
            found = [
                (name, t, flag)
                for name, c in clips.items()
                if name[0] == side
                for t, flag in placements(q, c, key, rev)
            ]
            stat[side + " hits"] += bool(found)
            stat[side + " locations"] += len(found)
            stat[side + " flagged"] += sum(flag for name, t, flag in found)
            stat[side + " multiple"] += len(found) > 1
            if len(found) == 1 and not found[0][2]:
                choices.append(found[0])
        if len(choices) == 2:
            (a, t, _), (b, u, _) = choices
            if (a, b) in OFFSETS and abs(u - t - OFFSETS[a, b]) <= 0.040 + ROUNDING:
                stat["both"] += 1
    print("  May candidate starts", len(may), dict(stat))


def inspect_late(folder, src, clip, q, t, hits):
    """Look behind the context decision on the transfer recording."""
    path = folder / f"sw143a_Coda_{src[1:]}.flac"
    x, fs = detector.sf.read(path)
    times = clip["onset"]
    near = np.abs(times[None, :] - q[:, None]) <= 0.002 + ROUNDING
    chosen = times[np.abs(times[None, :] - (q - q[0] + t)[:, None]).argmin(axis=1)]
    print(
        "  missed on",
        src,
        "had placement",
        any(name == src and abs(p - q[0]) <= 0.002 + ROUNDING for name, p, _ in hits),
        "detected / flagged",
        near.any(axis=1).sum(),
        (near & clip["clip"]).any(axis=1).sum(),
    )
    for label, marks in [("annotated", q), ("returned", chosen)]:
        peaks = [np.max(np.abs(x[max(0, j - 300) : j + 301])) for j in np.rint(marks * fs).astype(int)]
        print(
            "    ",
            label,
            "clipped",
            sum(v >= 0.999 for v in peaks),
            "range",
            round(min(peaks), 5),
            round(max(peaks), 5),
        )


def withhold(clips, queries, key, known=True, transfer_folder=None):
    """Compare unique placements with and without the true clip and prior context."""
    matches = []
    for src, q in queries:
        matches.append(
            [
                (name, t, flag)
                for name, c in clips.items()
                if src[0] == name[0]
                for t, flag in placements(q, c, key, False)
            ]
        )
    results = defaultdict(Counter)
    gain = Counter()
    errors = defaultdict(list)
    for (src, q), hits in zip(queries, matches):
        previous = [k for k, (s, p) in enumerate(queries) if s == src and p[5] < q[0] - 3]
        settings = {"alone": hits}
        if previous:
            gain[src] += 0
            k = max(previous, key=lambda k: queries[k][1][0])
            gap = q[0] - queries[k][1][0]
            settings["comparable"] = hits
            settings["context"] = corroborate(hits, matches[k], gap, veto=False)
            settings["veto"] = corroborate(hits, matches[k], gap)
        for label, found in settings.items():
            for remove in [False, True] if known else [False]:
                available = [h for h in found if not remove or h[0] != src]
                counts = results[label, remove]
                counts["issued"] += 0
                counts["queries"] += 1
                if len(available) == 1 and not available[0][2]:
                    name, t, _ = available[0]
                    counts["issued"] += 1
                    if known:
                        correct = int(name == src and abs(t - q[0]) <= 0.002 + ROUNDING)
                        counts["correct"] += correct
                        counts["wrong file"] += int(name != src)
                        if name == src and not correct:
                            errors[label].append(round(float((t - q[0]) * 1000), 3))
                            if transfer_folder and label == "context" and key == "onset":
                                inspect_late(transfer_folder, src, clips[src], q, t, hits)
                        if not remove and label in ("comparable", "context"):
                            gain[src] += correct if label == "context" else -correct
    for label, counts in results.items():
        print("  retrieval", "controls" if known else queries[0][0], label, dict(counts))
    if known:
        print("  wrong-time errors ms", dict(errors))
        print(
            "  correct gain by clip",
            dict(gain),
            "omit-one gains",
            [sum(gain.values()) - v for v in gain.values()],
        )


def check_audio(folder, may):
    clips, queries = read(folder)
    for key in ("onset", "peak"):
        for rev in [False, True]:
            print(key, "reversed" if rev else "forward")
            search(clips, may, key, rev)
            controls(clips, queries, key, rev)
        withhold(clips, queries, key)
        for k, side in enumerate("ab"):
            withhold(clips, sorted((side, x[k]) for x in may), key, known=False)


def check_stereo(root, march):
    """One stereo recorder on 061b. Count coverage, preserving all views."""
    from audio_ipi import sequence_map

    for line in (HERE.parent / "stereo-caller-label.sha256").read_text(encoding="utf-8").splitlines():
        digest, rel = line.split()
        verify(root / rel, digest)
        if rel.startswith("S19A/"):
            with (root / rel).open(encoding="utf-8-sig") as handle:
                rows = [r for r in csv.DictReader(handle) if r["Tag"] == "sw061b"]
    assert len(rows) == 1270
    print("S19A positions beyond ICI40", sum(max(int(r["nClicks"]) - 41, 0) for r in rows))

    def times(row):
        return 0.5 + np.cumsum([0.0] + [float(row[f"ICI{k}"]) for k in range(1, min(41, int(row["nClicks"])))])

    all_clicks = np.concatenate([float(r["TsTo"]) - 0.5 + times(r) for r in rows])
    for num, line in sequence_map(root / "S07", rows[:218]):
        if line is None:
            print("unplaced", num)
            continue
        row = rows[line - 2]
        lo = float(row["TsTo"]) - 0.5
        hi = lo + float(row["Duration"]) + 1
        for side, patterns in march.items():
            covered = {u for p in patterns for u in p if lo <= u < hi}
            if not covered:
                continue
            x, fs = detector.sf.read(root / "S07" / f"{num}.wav", always_2d=True)
            assert x.shape[1] == 2 and fs == 120000
            marks = times(row)
            print(
                "clip",
                num,
                "A",
                side,
                "distinct marks",
                len(covered),
                "starts",
                sum(bool(covered.intersection(p)) for p in patterns),
                "full",
                sum(covered.issuperset(p) for p in patterns),
            )
            for u in sorted(covered):
                t = u - lo
                print(
                    "nearest in clip / table ms",
                    round(1000 * min(abs(t - marks)), 3),
                    round(1000 * min(abs(u - all_clicks)), 3),
                )
                for wave in x.T:
                    detected = detector.detect(wave, fs)
                    on = detected["onset"]

                    def near(v, detections=on):
                        return abs(detections - v) <= 0.002 + ROUNDING

                    print(
                        "  counts at 0,-100,+100 ms",
                        *[near(t + d).sum() for d in [0, -0.1, 0.1]],
                        "clipped",
                        (near(t) & detected["clip"]).sum(),
                        "coda hits",
                        sum(near(v).any() for v in marks),
                        "nearest also coda",
                        bool(len(on) and min(abs(on[abs(on - t).argmin()] - marks)) <= 0.002 + ROUNDING),
                    )


def transfer(folder):
    clips, queries = read(folder, "sw143")
    for key in ("onset", "peak"):
        print("23 May", key)
        withhold(clips, queries, key, transfer_folder=folder)


if __name__ == "__main__":
    transfer(Path(sys.argv[1]))
