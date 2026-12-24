"""Frozen stereo delay contrast around marked clicks on the sw061b tag."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
import hashlib
from itertools import combinations
import json
from pathlib import Path
import wave

import numpy as np


RATE = 120000
HALF = 6000
PAD = 600
MIN_OVERLAP = 1200
BLOCK = 240
LAGS = np.arange(-160, 161) / 4
BAND = slice(40, 91)
WINDOW = np.hanning(BLOCK)
FREQ = np.arange(40, 91) * 500
STEER = np.exp(-2j * np.pi * LAGS[:, None] * 1e-6 * FREQ)
INTERVALS = ((-50, -30), (-30, -10), (10, 30), (30, 50))
EXPECTED_CSV = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass
class Crop:
    clip: int
    line: int
    rec: str
    focal: str
    origin: Decimal
    raw: bytes
    marks: tuple
    complete: bool

    @property
    def length(self):
        return len(self.raw) // 4

    def samples(self, left, right):
        return np.frombuffer(self.raw, dtype="<i2", count=2 * (right - left),
                             offset=4 * left).reshape(-1, 2)


@dataclass
class Anchor:
    crop: Crop
    ordinal: int
    tag_time: Decimal
    center: int
    component: int
    coordinate: int
    delay_index: int = -1


def parse_num(value):
    value = Decimal(value.strip() or "NaN")
    return value if value.is_finite() else None


def load(audio, table):
    manifest = Path(__file__).resolve().parents[1] / "stereo-caller-label.sha256"
    digests = dict(line.split()[::-1] for line in manifest.read_text().splitlines())
    if hashlib.sha256(table.read_bytes()).hexdigest() != EXPECTED_CSV:
        raise ValueError("Unexpected S19A input digest")
    clip_ids = list(range(1204, 1423))
    for number in clip_ids:
        name = f"{number}.wav"
        if hashlib.sha256((audio / name).read_bytes()).hexdigest() != digests[f"S07/{name}"]:
            raise ValueError(f"Unexpected S07 input digest for {name}")

    rows = []
    same_rec = defaultdict(list)
    exclusions = Counter()
    with table.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            if line <= 219 and (row["Tag"], row["Date"]) != ("sw061b", "02-03-2015"):
                raise ValueError("Unexpected row in crop join")
            if row["Tag"] != "sw061b":
                continue
            start = parse_num(row["TsTo"])
            count = int(Decimal(row["nClicks"]))
            marks = []
            if start is None or count < 1:
                exclusions["invalid_start_or_count"] += 1
            else:
                marks.append(start)
                for step in range(1, min(count, 41)):
                    gap = parse_num(row[f"ICI{step}"])
                    if gap is None or gap <= 0:
                        break
                    marks.append(marks[-1] + gap)
            complete = len(marks) == count and count > 0
            if not complete:
                exclusions["incomplete_tag_rows"] += 1
                exclusions["unavailable_tag_marks"] += max(0, count - len(marks))
            same_rec[row["REC"]].extend(marks)
            if line <= 219:
                rows.append((line, row, start, tuple(marks), complete))

    rec_order = {rec: i for i, rec in enumerate(dict.fromkeys(row["REC"] for _, row, *_ in rows))}
    rows.sort(key=lambda r: (rec_order[r[1]["REC"]], int(Decimal(r[1]["Whale"])), r[0]))
    clip_ids.remove(1390)
    crops = []
    for number, (line, row, start, marks, complete) in zip(clip_ids, rows, strict=True):
        with wave.open(str(audio / f"{number}.wav"), "rb") as source:
            if (source.getnchannels(), source.getframerate(), source.getsampwidth()) != (2, RATE, 2):
                raise ValueError(f"Unexpected WAV format in {number}")
            length = source.getnframes()
            raw = source.readframes(length)
        if len(raw) != 4 * length:
            raise ValueError(f"Truncated WAV in {number}")
        duration = parse_num(row["Duration"])
        valid = start is not None and duration is not None and abs(length - RATE * (duration + 1)) <= 2
        if not valid:
            exclusions["invalid_crop"] += 1
            continue
        crops.append(Crop(number, line, row["REC"], row["Focal"], start - Decimal("0.5"),
                          raw, marks, complete))
    return crops, {rec: sorted(marks) for rec, marks in same_rec.items()}, exclusions


def intersection(n_a, n_b, shift):
    return max(0, shift), min(n_a, shift + n_b)


def overlaps(crops):
    adjacency = defaultdict(list)
    uncertain = defaultdict(list)
    stats = Counter()
    for a, b in combinations(crops, 2):
        nominal = round((b.origin - a.origin) * RATE)
        lo = max(nominal - PAD, MIN_OVERLAP - b.length)
        hi = min(nominal + PAD, a.length - MIN_OVERLAP)
        if lo > hi:
            continue
        stats["candidate_pairs"] += 1
        raw_a, raw_b = memoryview(a.raw), memoryview(b.raw)
        shifts = []
        for shift in range(lo, hi + 1):
            start, end = intersection(a.length, b.length, shift)
            x, y = 4 * start, 4 * (start - shift)
            if raw_a[x:x + 32] != raw_b[y:y + 32]:
                continue
            size = 4 * (end - start)
            if raw_a[x:x + size] == raw_b[y:y + size]:
                shifts.append(shift)
        if len(shifts) == 1:
            stats["verified_pairs"] += 1
            if a.rec != b.rec:
                stats["verified_cross_rec_pairs"] += 1
            adjacency[a.clip].append((b.clip, shifts[0]))
            adjacency[b.clip].append((a.clip, -shifts[0]))
        else:
            stats["ambiguous_pairs" if shifts else "no_match_pairs"] += 1
            uncertain[a.clip].append((nominal - PAD, nominal + b.length + PAD))
            uncertain[b.clip].append((-nominal - PAD, -nominal + a.length + PAD))

    coords = {}
    bad_roots = set()
    for crop in crops:
        root = crop.clip
        if root in coords:
            continue
        coords[root] = (root, 0)
        pending = [root]
        for clip in pending:
            for other, delta in adjacency[clip]:
                target = (root, coords[clip][1] + delta)
                if other not in coords:
                    coords[other] = target
                    pending.append(other)
                elif coords[other] != target:
                    bad_roots.add(root)
    stats["components"] = len({root for root, _ in coords.values()})
    stats["inconsistent_components"] = len(bad_roots)
    return coords, uncertain, bad_roots, stats


def covered_anchors(crops, marks_by_rec, overlap_result, offset):
    coords, uncertain, bad_roots, _ = overlap_result
    exclusions = Counter()
    candidates = defaultdict(list)
    for crop in crops:
        if not crop.complete:
            exclusions["incomplete_coda"] += len(crop.marks)
            continue
        root, origin = coords[crop.clip]
        known = marks_by_rec[crop.rec]
        guard = Decimal("0.055")
        for ordinal, t in enumerate(crop.marks, 1):
            center = round((t - crop.origin) * RATE) + offset
            lo, hi = center - HALF, center + HALF
            if root in bad_roots or any(lo < b and hi > a for a, b in uncertain[crop.clip]):
                exclusions["unverified_overlap"] += 1
            elif lo < 0 or hi > crop.length:
                exclusions["crop_edge"] += 1
            elif bisect_right(known, t + guard) - bisect_left(known, t - guard) != 1:
                exclusions["other_mark"] += 1
            elif np.any((samples := crop.samples(lo, hi)) >= 32735) or np.any(samples <= -32735):
                exclusions["rail"] += 1
            else:
                candidates[root].append(Anchor(crop, ordinal, t, center, root, center + origin))

    unique = []
    for group in candidates.values():
        same_pulse = []
        for anchor in sorted(group, key=lambda a: a.coordinate):
            if same_pulse and anchor.coordinate - same_pulse[-1].coordinate > 240:
                unique.append(min(same_pulse, key=lambda a: (a.crop.line, a.ordinal)))
                exclusions["duplicate"] += len(same_pulse) - 1
                same_pulse = []
            same_pulse.append(anchor)
        unique.append(min(same_pulse, key=lambda a: (a.crop.line, a.ordinal)))
        exclusions["duplicate"] += len(same_pulse) - 1
    return unique, exclusions


def spectra(samples):
    frames = np.asarray(samples, dtype=np.float64).reshape(-1, BLOCK, 2)
    frames = (frames - frames.mean(axis=1, keepdims=True)) * WINDOW[None, :, None]
    bins = np.fft.rfft(frames, axis=1)[:, BAND]
    cross = bins[:, :, 0] * bins[:, :, 1].conj()
    energy = np.sum(np.abs(bins) ** 2, axis=(1, 2))
    return cross, energy


def delay(cross, energy):
    if energy <= 0:
        return -1
    profile = 2 * (STEER @ cross).real / energy
    peak = profile.max()
    tied = np.flatnonzero(profile >= peak - 1e-12)
    best = min(tied, key=lambda j: (abs(LAGS[j]), LAGS[j]))
    if peak < .65 or best in (0, len(LAGS) - 1):
        return -1
    if np.any((np.abs(LAGS - LAGS[best]) >= 4) & (profile >= peak - .02)):
        return -1
    return int(best)


def window_spectra(anchor, lo, hi):
    c = anchor.center
    return spectra(anchor.crop.samples(c + 120 * lo, c + 120 * hi))


def contrasts(windows, current, alternate):
    sums = [float(p.sum()) for _, p in windows]
    if min(sums) <= 0:
        return None
    projection = STEER[current] - STEER[alternate]
    far, near, early, late = [float(2 * (x.sum(axis=0) @ projection).real / p)
                              for (x, _), p in zip(windows, sums, strict=True)]
    e, l = early - near, late - far
    return np.asarray(((e + l) / 2, e, l, near - far, far, near,
                       10 * np.log10((sums[2] + sums[3]) / (sums[0] + sums[1]))))


def synthetic():
    t = np.arange(BLOCK)[:, None] / RATE
    f = np.array((25000, 35000, 45000))
    def tone(d):
        return np.cos(2 * np.pi * (t - d * 1e-6) * f).sum(axis=1)
    before = np.column_stack((tone(0), tone(-8.25)))
    after = np.column_stack((tone(0), tone(8.25)))
    ncc = spectra(after)
    found = delay(ncc[0][0], ncc[1][0])
    def block(x):
        return spectra(np.tile(x, (10, 1)))
    pre, post = block(before), block(after)
    current, alternate = np.searchsorted(LAGS, (8.25, -8.25))
    copy = contrasts([pre, pre, post, post], current, alternate)[0]
    gain = contrasts([pre, pre, block(4 * before), block(4 * before)], current, alternate)[0]
    if found < 0 or abs(LAGS[found] - 8.25) > 1 or copy < .25 or abs(gain) > 1e-12:
        raise ValueError(f"Synthetic test failed, lag index {found}, copy {copy}, gain {gain}")
    return dict(lag_us=float(LAGS[found]), copy=float(copy), gain=float(gain))


def scored_anchors(anchors, exclusions):
    viable = defaultdict(list)
    for anchor in anchors:
        x, p = window_spectra(anchor, -1, 1)
        windows = [window_spectra(anchor, lo, hi) for lo, hi in INTERVALS[:2]]
        pre_median = np.median(np.concatenate([energy for _, energy in windows]))
        if pre_median <= 0 or p[0] < 4 * pre_median:
            exclusions["anchor_energy"] += 1
            continue
        anchor.delay_index = delay(x[0], p[0])
        if anchor.delay_index < 0:
            exclusions["unreliable_delay"] += 1
            continue
        viable[anchor.crop.rec].append((anchor, windows))

    scored = []
    for group in viable.values():
        group.sort(key=lambda item: (item[0].tag_time, -item[0].crop.line, -item[0].ordinal))
        for i, (anchor, pre) in enumerate(group):
            other = None
            for rival, _ in reversed(group[:i]):
                elapsed = anchor.tag_time - rival.tag_time
                if elapsed > 60:
                    break
                if elapsed > 0 and anchor.crop.line != rival.crop.line and abs(
                    LAGS[anchor.delay_index] - LAGS[rival.delay_index]
                ) >= 8:
                    other = rival
                    break
            if other is None:
                exclusions["no_alternate"] += 1
                continue
            windows = pre + [window_spectra(anchor, lo, hi) for lo, hi in INTERVALS[2:]]
            score = contrasts(windows, anchor.delay_index, other.delay_index)
            if score is None:
                exclusions["zero_window_energy"] += 1
            else:
                scored.append((anchor, other, score))
    return scored


def aggregate(scored):
    codas = defaultdict(lambda: defaultdict(list))
    for anchor, _, values in scored:
        codas[anchor.crop.rec][anchor.crop.line].append((anchor, values))
    recs = {}
    for rec, group in codas.items():
        means = [np.mean([values for _, values in clicks], axis=0) for clicks in group.values()]
        recs[rec] = dict(codas=len(group), anchors=sum(map(len, group.values())),
                         components=len({a.component for clicks in group.values() for a, _ in clicks}),
                         mean=np.mean(means, axis=0).tolist(), nonpositive=sum(bool(v[0] <= 0) for v in means))
    return codas, recs


def summarize(scored, exclusions, overlap_result):
    _, recs = aggregate(scored)
    supported = {r for r, cells in recs.items() if cells["codas"] >= 5}
    kept = [triple for triple in scored if triple[0].crop.rec in supported]
    n_codas = sum(recs[r]["codas"] for r in supported)
    means = np.mean([recs[r]["mean"] for r in sorted(supported)], axis=0).tolist() if supported else None
    deletions, components = {}, {}
    all_coords = overlap_result[0]
    rec_clip_components = overlap_result[4]
    for rec in sorted(supported):
        other_recs = sorted(supported - {rec})
        if not other_recs:
            continue
        deletions[rec] = float(np.mean([recs[r]["mean"][0] for r in other_recs]))
        touching = {all_coords[clip][0] for clip in rec_clip_components[rec]}
        other = [case for case in kept if case[0].crop.rec != rec and case[0].component not in touching]
        _, others = aggregate(other)
        components[rec] = float(np.mean([others[r]["mean"][0] for r in sorted(others)])) if others else None
    adequate = len(supported) >= 4 and n_codas >= 30
    positive = (adequate and means[0] >= .05 and means[0] > abs(means[3])
                and all(x is not None and x > 0 for x in (*deletions.values(), *components.values())))
    largest = min(supported, key=lambda r: (-recs[r]["codas"], r)) if supported else None
    return dict(codas=n_codas, anchors=len(kept), supported_recs=sorted(supported),
                components=len({a.component for a, _, _ in kept}), date_count=1 if kept else 0,
                exclusions=dict(sorted(exclusions.items())), recs=dict(sorted(recs.items())),
                other_recs=sorted(set(rec_clip_components) - set(recs)), mean=means,
                n_focal_marked=sum(a.crop.focal == "1.0" for a, _, _ in kept),
                n_other_marked=sum(a.crop.focal == "0.0" for a, _, _ in kept),
                deletions=deletions, component_deletions=components, largest_rec=largest,
                verdict="lead" if positive else "fails" if adequate else "insufficient_support")


def analyze(audio, table, detailed=False):
    synth = synthetic()
    crops, marks, input_exclusions = load(audio, table)
    clip_recs = defaultdict(list)
    for crop in crops:
        clip_recs[crop.rec].append(crop.clip)
    graph = overlaps(crops)
    offsets = {}
    audit = []
    for offset in (0, -30, 30):
        anchors, exclusions = covered_anchors(crops, marks, graph, offset)
        scored = scored_anchors(anchors, exclusions)
        offsets[str(offset)] = summarize(scored, exclusions, (*graph, clip_recs))
        if detailed and offset == 0:
            all_codas, _ = aggregate(scored)
            misses = {line for codas in all_codas.values() for line, clicks in codas.items()
                      if np.mean([v[0] for _, v in clicks]) <= 0}
            audit = [dict(row=a.crop.line, clip=a.crop.clip, mark=a.ordinal, center=a.center,
                          component=a.component, coordinate=a.coordinate, rec=a.crop.rec, focal=a.crop.focal,
                          rival_row=b.crop.line, rival_clip=b.crop.clip, rival_mark=b.ordinal,
                          rival_center=b.center, rival_lag=float(LAGS[b.delay_index]),
                          lag=float(LAGS[a.delay_index]), values=v.tolist(), nonpositive_coda=a.crop.line in misses)
                     for a, b, v in scored]
    nominal = offsets["0"]
    verdict = nominal["verdict"]
    if verdict != "insufficient_support" and any(
        row["verdict"] != "insufficient_support" and row["verdict"] != verdict
        for k, row in offsets.items() if k != "0"
    ):
        verdict = "alignment_sensitive"
    return dict(synthetic=synth, input_exclusions=dict(input_exclusions), overlap=dict(graph[3]),
                offsets=offsets, verdict=verdict), audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("table", type=Path)
    parser.add_argument("--audit", type=Path, help="Optional output path outside the public repository")
    args = parser.parse_args()
    results, audit = analyze(args.audio, args.table, detailed=args.audit is not None)
    print(json.dumps(results, indent=2, sort_keys=True))
    if args.audit is not None:
        args.audit.write_text(json.dumps(audit, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
