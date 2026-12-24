"""T-1822. Screen duration support without querying any return."""

import hashlib
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import combinations, pairwise, product
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd

PANELS = {
    "140b": (11, 12, 13, 14, 25),
    "143a": (*range(1, 8), 9),
    "140a": (2, 3, 15, 16),
}
US = 1_000_000


@dataclass(frozen=True)
class Mark:
    clip: str
    row: int
    focal: int
    times: tuple
    audio: tuple

    @property
    def start(self):
        return self.times[0]

    @property
    def end(self):
        return self.times[-1]

    @property
    def duration(self):
        return self.end - self.start

    @property
    def margin(self):
        return 5 * self.times[2] - 2 * self.start - 3 * self.end

    def matches(self, other):
        return len(self.times) == len(other.times) and all(
            abs((b - a) - (d - c)) <= 2000
            for (a, b), (c, d) in zip(pairwise(self.times), pairwise(other.times))
        )


def peak(wave, i):
    if i < 1200 or i + 60 >= len(wave):
        return False, False
    maximum = np.max(np.abs(wave[i - 60 : i + 61]))
    noise = np.sqrt(np.mean(wave[i - 1200 : i - 300] ** 2))
    return bool(maximum > 0 and maximum >= 5 * noise), bool(maximum >= 0.99)


def read(folder):
    pins = {}
    for manifest in ("inputs", "may-audio"):
        for line in (
            (Path(__file__).resolve().parents[1] / (manifest + ".sha256"))
            .read_text()
            .splitlines()
        ):
            if " S04/" in line:
                digest, path = line.split()
                pins[Path(path).name] = digest
    clips = {}
    for tag, nums in PANELS.items():
        for num in nums:
            clip = f"{tag}.{num}"
            stem = folder / f"sw{tag}_Coda_{num}"
            book, flac = stem.with_suffix(".xls"), stem.with_suffix(".flac")
            for path in book, flac:
                if hashlib.sha256(path.read_bytes()).hexdigest() != pins[path.name]:
                    raise ValueError(f"Hash mismatch {path.name}")
            sheet = xlrd.open_workbook(str(book)).sheet_by_name("Sheet1")
            wave, rate = sf.read(flac)
            if wave.ndim != 1 or rate != 60000:
                raise ValueError(clip)
            calls = []
            for i in range(1, sheet.nrows):
                size, role, _, _, *rest = sheet.row_values(i)
                raw = [t for t in rest if t != ""]
                ticks = tuple(round(t * US) for t in raw)
                if (
                    size != len(ticks)
                    or size < 2
                    or role not in (0, 1)
                    or any(a >= b for a, b in pairwise(ticks))
                ):
                    print(clip, "invalid sheet", i + 1)
                    break
                audio = ()
                if role == 0 and size == 5:
                    centers = [round(t * rate) for t in raw]
                    audio = tuple(peak(wave, j + s) for s in (0, 1800) for j in centers)
                calls.append(Mark(clip, i + 1, int(role), ticks, audio))
            else:
                clips[clip] = sorted(calls, key=lambda a: (a.start, a.row)), len(wave)
    return clips


def issue(calls, samples, p, totals):
    options = sorted(
        (
            a
            for a in calls
            if not a.focal and a.start > p.start and p.end < a.end <= p.end + 10 * US
        ),
        key=lambda a: a.end,
    )
    if not options:
        totals["no A"] += 1
        return
    a = options[0]
    at = a.end + 250000
    if len(options) > 1 and options[1].end == a.end:
        totals["tie"] += 1
    elif len(a.times) != 5:
        totals["other count"] += 1
    elif at * 60000 >= samples * US:
        totals["end"] += 1
    elif any(x.focal and x != p and p.start <= x.start <= at for x in calls):
        totals["B start"] += 1
    elif any(not x.focal and x != a and a.start <= x.start <= at for x in calls):
        totals["A start"] += 1
    else:
        return a


def verify_prefix(calls, p, a):
    at = a.end + 250000
    starts = [(x.row, x.focal, x.start) for x in calls if x.start <= at]
    done = [x for x in calls if x.start <= at and x.end <= at]
    choices = [
        (x.end, x)
        for x in done
        if not x.focal and x.start > p.start and p.end < x.end <= p.end + 10 * US
    ]
    assert p in done and [x for t, x in choices if t <= a.end] == [a]
    assert [r for r, b, t in starts if b and t >= p.start] == [p.row]
    assert [r for r, b, t in starts if not b and t >= a.start] == [a.row]


def support(group, rows):
    c = [a for a in rows if a.margin >= 0]
    o = [a for a in rows if a.margin < 0]
    diffs = sorted(
        (x.duration - y.duration, x.clip, x.row, y.clip, y.row)
        for x, y in product(c, o)
    )
    print(
        group,
        "C/O",
        len(c),
        len(o),
        "pairs",
        len(diffs),
        "inverted/ties",
        sum(d[0] < 0 for d in diffs),
        sum(d[0] == 0 for d in diffs),
        "min us and rows",
        diffs[:1],
        "separation/4 us",
        diffs[0][0] / 4 if diffs and diffs[0][0] > 0 else None,
        "margin/10 us",
        min((abs(a.margin) / 10 for a in rows), default=None),
    )
    return len(diffs)


def choose(rows):
    ordered = sorted(rows, key=lambda x: (x.duration, x.row))
    sets = [
        (x, y)
        for x, y in combinations(ordered, 2)
        if x.duration == y.duration and (x.margin >= 0) != (y.margin >= 0)
    ]
    sets += [
        (x, y, z)
        for x, y, z in combinations(ordered, 3)
        if x.duration < y.duration < z.duration
        and (x.margin >= 0) == (z.margin >= 0) != (y.margin >= 0)
    ]
    taken = set()
    for s in sorted(
        sets,
        key=lambda s: (len(s), s[-1].duration - s[0].duration, tuple(x.row for x in s)),
    ):
        if taken.isdisjoint(s):
            taken.update(s)
            yield s


def main(folder):
    clips = read(folder)
    sibling = [
        x
        for k, (calls, _) in clips.items()
        if k.startswith("140a")
        for x in calls
        if x.focal
    ]
    chosen = []
    for tag in PANELS:
        totals = Counter()
        stages = {"all": [], "issued": []}
        if tag != "140a":
            stages["screened"] = []
        for clip, (calls, samples) in clips.items():
            if not clip.startswith(tag):
                continue
            totals.update(
                rows=len(calls),
                clicks=sum(len(x.times) for x in calls),
                B=sum(x.focal for x in calls),
            )
            stages["all"].extend(x for x in calls if not x.focal and len(x.times) == 5)
            for p in calls:
                if not p.focal or len(p.times) != 5:
                    continue
                totals["P"] += 1
                a = issue(calls, samples, p, totals)
                if not a:
                    continue
                verify_prefix(calls, p, a)
                stages["issued"].append(a)
                mask = "ok"
                if tag == "140b" and any(p.matches(b) for b in sibling):
                    mask = "sibling"
                elif tag != "140a" and a.matches(p):
                    mask = "P copy"
                elif tag != "140a":
                    stages["screened"].append(a)
                totals[mask] += 1
                print(clip, "P/A", p.row, a.row, "C" if a.margin >= 0 else "O", mask)
        print(tag, totals)
        for stage, rows in stages.items():
            assert len(set(rows)) == len(rows)
            print(
                tag,
                stage,
                "marks/peaks/decoys/clipped",
                5 * len(rows),
                sum(v for a in rows for v, _ in a.audio[:5]),
                sum(v for a in rows for v, _ in a.audio[5:]),
                sum(v for a in rows for _, v in a.audio[:5]),
                "decoy fives",
                sum(all(v for v, _ in a.audio[5:]) for a in rows),
            )
            for audio in (False, True):
                subset = [
                    a for a in rows if not audio or all(v for v, _ in a.audio[:5])
                ]
                support((tag, stage, audio, "pooled"), subset)
                local = 0
                for clip in clips:
                    if clip.startswith(tag):
                        here = [a for a in subset if a.clip == clip]
                        local += support(clip, here)
                        if stage == "screened" and not audio:
                            chosen.extend(choose(here))
                print("within pairs", local)
    print("disjoint comparison sets", len(chosen))
    for group in chosen:
        print(group[0].clip, [a.row for a in group])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
