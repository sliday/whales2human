"""T-1614's frozen test of a shared course on the dates whose clocks have been checked since. See plan.md.

Usage: python3 -B experiments/course-sound/course_sound.py S06_PY DATA blind|sound|seven|breaks|rivals
S06_PY is tools/s06.py of #2428. DATA as for experiments/tagged-course/course.py: the prh files of S06 and the S19A table as s19a.csv."""
import importlib.util
import re
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


s06 = load("s06", sys.argv[1])
course = load("course", HERE.parent / "tagged-course" / "course.py")
plain = course.scipy.io.loadmat
course.HERE = Path(tempfile.mkdtemp())  # its list of pairs is not wanted here
ALL, CLOCK = dict(course.TAGS), dict(course.CLOCK)
MIRROR = ("sw14_106b", "sw14_114b", "sw14_119b")
# Seconds between the starts, by attachment time. Checked with photographs in #2023: 100a/b within 5 s, 106a/b and 114a/b within 2 s
CAMERA = {"sw14_106a": 0, "sw14_106b": 12898, "sw14_114a": 0, "sw14_114b": 4286, "sw15_100a": 0, "sw15_100b": 2751}


def setup(blame, without=None, released=False):
    """blame: {tag: "acc" or "mag"}. A mirrored tag without an entry is not opened, its partner stays among the strangers.
    without: a date whose pairs do not count"""
    course.TAGS = {t: v for t, v in ALL.items() if t not in MIRROR or t in blame}
    course.CLOCK = {t: v for t, v in {**CLOCK, **CAMERA}.items() if t in course.TAGS and t[:8] != without}

    def reader(path, variable_names=None, **options):
        tag = re.match(r"sw\d\d_\d+[a-d]", Path(path).name)[0]
        if released:
            return plain(path, variable_names=variable_names, **options)
        return s06.loadmat(path, repair=("faults", "end") + (("compass",) if tag in blame else ()), blame=blame.get(tag), variable_names=variable_names, **options)
    course.scipy = SimpleNamespace(io=SimpleNamespace(loadmat=reader))


def day_time(folder):
    """Seconds of the day at which each tag went on. Hours put right as in #979 and #2023, 078 and 090 through shared calls"""
    on, _ = course.table(folder)
    t = {k: v + 3600 * (k in ("sw15_091a", "sw15_091b", "sw15_100a", "sw15_100b")) for k, v in on.items()}
    t["sw15_078a"], t["sw15_090b"] = t["sw15_078c"] - 2466.9, t["sw15_090a"] + 1449.8
    return t


def average(whales, change=lambda k, v: v):
    """Average over the counted dates, with a change of every record's windows"""
    day = {}
    for a, b in course.pairs():
        x, y = course.aligned(whales[a], whales[b])
        day.setdefault(a[:8], []).append(course.score(change(a, x), change(b, y))[0])
    return np.mean([np.mean(v) for v in day.values()])


def rivals(folder):
    setup({})
    whales, rng = course.motion(folder), np.random.default_rng(1)
    groups = [sum(a[:8] == d for a, _ in course.pairs()) for d in sorted({a[:8] for a, _ in course.pairs()})]
    clock, same = day_time(folder), []
    for a, b in course.strangers(whales):
        for minutes in range(-15, 16, 5):  # the same time of day, give or take a quarter of an hour
            v, _ = course.score(*course.aligned(whales[a], whales[b], (clock[b] - clock[a]) / 60 + minutes))
            if np.isfinite(v):
                same.append((a, b, v))
    pool = [np.array([v for x, y, v in same if (x, y) == p]) for p in sorted({(x, y) for x, y, _ in same})]
    null, real = course.draws(pool, groups, rng), average(whales)
    print(f"strangers at the same time of day: {len(pool)} pairs, mean {np.mean([p.mean() for p in pool]):+.3f}. Companions {real:+.3f}, 95% of same-time strangers below {np.quantile(null, .95):+.3f}, p {np.mean(null >= real):.4f}")
    mean = {}
    for k in whales:
        v = np.concatenate([course.windows(w) for j, w in whales.items() if w["date"] != whales[k]["date"]])
        mean[k] = np.nanmean(v, 0)
    m = np.mean(list(mean.values()), 0)
    print(f"direction shared by all: {np.degrees(np.arctan2(m[1], m[0])) % 360:.0f} degrees from magnetic north, length {np.hypot(*m):.2f}")
    for w, k in ((w, k) for k, w in whales.items()):
        w["v"] = w["v"] - mean[k]
    null, real = course.draws(course.chance(whales), groups, rng), average(whales)
    print(f"with that direction taken away: companions {real:+.3f}, strangers {null.mean():+.3f}, 95% below {np.quantile(null, .95):+.3f}, p {np.mean(null >= real):.4f}")


if __name__ == "__main__":
    folder, what = sys.argv[2:4]
    if what == "blind":  # strangers only
        setup({})
        course.blind(folder)
    elif what == "sound":  # the vote
        setup({})
        course.final(folder)
    elif what == "seven":
        for word, blame in (("accelerometer on all three", ("acc", "acc", "acc")), ("106b by the magnetometer", ("mag", "acc", "acc")), ("119b by the magnetometer", ("acc", "acc", "mag")),
                            ("106b and 119b by the magnetometer", ("mag", "acc", "mag")), ("magnetometer on all three", ("mag", "mag", "mag"))):
            print(f"== seven dates, {word}", flush=True)
            setup(dict(zip(MIRROR, blame)))
            course.final(folder, 4000)
    elif what == "rivals":
        rivals(folder)
    elif what == "breaks":
        print("== four dates, files as released")
        setup({}, released=True)
        course.final(folder)
        for d in ("sw15_078", "sw15_090", "sw15_091", "sw15_100"):
            print(f"== without {d}", flush=True)
            setup({}, without=d)
            course.final(folder, 4000)
