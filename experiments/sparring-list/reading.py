"""Check the source versions, optical links and time origin before any list score."""
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import file_digest
from math import lcm
from pathlib import Path
from statistics import median
from typing import NamedTuple

from forecast import Clock, NAMES


class Panel(NamedTuple):
    session: int
    ids: tuple
    counts: tuple
    page: int
    columns: tuple   # half-column units
    ticks: tuple     # milliseconds
    scene: tuple     # Table S2, milliseconds
    total: int

    @property
    def w(self):
        return F(2 * (self.ticks[1] - self.ticks[0]), self.columns[1] - self.columns[0])


PANELS = {
    3: Panel(81356, (3, 4), (102, 95), 37, (183, 1669), (34000, 48000), (33130, 46050), 835),
    8: Panel(85452, (8, 9), (82, 53), 16, (77, 1600), (0, 22000), (80, 22880), 458),
}
OPTICS = "01_data/ground_truth_optical/localization_optical_dataset.csv"


class Mark(NamedTuple):
    t: F
    loc: F | None
    agrees: bool


def verify(root):
    for line in Path(__file__).with_name("sources.sha256").read_text().splitlines():
        expected, name = line.split()
        with (root / name).open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError("Wrong input version for " + name)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def number(value):
    try:
        return F(value)
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def linked(key, optical, marks, name, scene, track):
    rows = optical.get(key, ())
    if len(rows) != 1:
        return "key", None, False
    row, t = rows[0], key[1]
    if (row["scene_id"] != f"scene{scene}" or number(row["track"]) != track
            or row["final_ID"] != name or row["optical_subset"] != "1"):
        return "label", None, False
    loc = number(row["T_H0_loc"])
    if loc is None or abs(loc * 1000 - t) > 1:
        return "offset", None, False
    if bisect_right(marks, t+3) - bisect_left(marks, t-3) != 1:
        return "isolation", None, False
    x, y = number(row["acoustic_x_fov"]), number(row["ref_anat_x_fov"])
    return "linked", loc * 1000, x is not None and y is not None and abs(x-y) <= 10


def listed(root):
    optical = defaultdict(list)
    for row in read_csv(root / OPTICS):
        if row["T_H0_clust"]:
            optical[F(row["session_id"]), F(row["T_H0_clust"]) * 1000].append(row)
    data, tally = {}, {}
    totals = Counter()
    for scene, spec in PANELS.items():
        path = root / f"01_data/ground_truth_acoustic/20230504_{spec.session:06d}_validated_clicks.csv"
        kept, marks = defaultdict(list), []
        for n, row in enumerate(read_csv(path), 2):
            t = F(row["T_H0"]) * 1000
            if not 0 <= t < F(24714720, 256) or F(row["session_id"]) != spec.session:
                raise ValueError("File/session mismatch or invalid time")
            marks.append(t)
            who = number(row["track"])
            if number(row["scene_id"].removeprefix("scene")) == scene and who in spec.ids:
                kept[who].append((t, n))
        marks.sort()
        assert len(marks) == spec.total
        tally[scene] = dict(rows=len(marks), outside=len(marks) - sum(spec.counts))
        pair = []
        for name, track, expected in zip(NAMES, spec.ids, spec.counts):
            selected, reasons = [], Counter()
            for t, _ in sorted(kept[track]):
                reason, loc, ok = linked((spec.session, t), optical, marks, name, scene, track)
                selected.append(Mark(t, loc, ok))
                reasons[reason] += 1
                totals[reason] += 1
            assert len(selected) == expected and all(a.t < b.t for a, b in zip(selected, selected[1:]))
            pair.append(tuple(selected))
            tally[scene][name] = dict(reasons, all=len(selected), horizontal=sum(m.agrees for m in selected))
        data[scene] = tuple(pair)
    assert totals == Counter(key=71, label=3, offset=11, linked=247)
    return data, tally


def plots(root):
    """Read columns as in T-137 by @vezmenov, with T-130's colour equations."""
    from pypdf import PdfReader
    from scipy.signal import find_peaks

    doc = PdfReader(root / "2609.12593v1.pdf")
    out = {}
    for scene, p in PANELS.items():
        assets = doc.pages[p.page - 1]["/Resources"]["/XObject"]
        img, = [z.get_object() for z in assets.values() if z.get_object()["/Subtype"] == "/Image"]
        assert (img["/Width"], img["/Height"]) == (1946, 2149)
        buf = img.get_data()
        assert len(buf) == 1946 * 2149 * 3
        channels = [], []
        for x in range(35, 836):
            i = 3 * (420 * 1946 + 964 + x)
            r, g, b = buf[i:i+3]
            channels[0].append((14 * (r-g) + 51 * (g-b)) / 2062)
            channels[1].append((38 * (g-b) - 30 * (r-g)) / 2062)
        out[scene] = tuple(tuple(35 + int(x) for x in find_peaks(
            v, height=.16, prominence=.10, wlen=5)[0]) for v in channels)
        assert tuple(map(len, out[scene])) == p.counts
    return out


def compare_clocks(p, data, cols):
    aligned, plotted = {}, []
    for name, track, peaks in zip(NAMES, data, cols):
        xs = tuple(p.ticks[0] + p.w * (x - F(p.columns[0], 2)) for x in peaks)
        assert len(track) == len(xs) and len(xs) >= 3
        delta = [(m.t - t) / p.w for m, t in zip(track, xs)]
        errors = list(map(abs, delta))
        third = len(xs) // 3
        a, b = median(delta[:third]), median(delta[-third:])
        one = sum(d <= 1 for d in errors)
        two = sum(d <= 2 for d in errors)
        left, right = p.ticks
        assert 20 * two >= 19 * len(xs) and all(m.t != right for m in track)
        aligned[name] = dict(
            n=len(xs), within_two=two, within_one=one, over_half=sum(2*d > 1 for d in errors),
            signed_median=median(delta), signed_min=min(delta), signed_max=max(delta),
            first_third=a, last_third=b, worst_ms=max(errors) * p.w,
            tight_ok=20*one >= 19*len(xs) and 2*abs(median(delta)) <= 1 and 2*abs(a-b) < 1,
            omitted_left=sum(m.t < left for m in track), omitted_right=sum(m.t > right for m in track),
            plot_left=sum(t < left for t in xs), plot_right=sum(t > right for t in xs),
            outside_S2=sum(not p.scene[0] <= m.t <= p.scene[1] for m in track))
        plotted.append(xs)
    return tuple(plotted), aligned


def times(pair, span, margin=0):
    """Clip inclusively and move to an exact integer scale, including all 100 rotations."""
    a, b = span
    inside = tuple(tuple(t-a for t in xs if a <= t <= b) for xs in pair)
    u = lcm(100, F(margin).denominator, *(F(t).denominator for row in inside for t in row))
    tracks = tuple(tuple(int(t*u) for t in row) for row in inside)
    return tracks, Clock(u, (b-a)*u, int(margin*u))
