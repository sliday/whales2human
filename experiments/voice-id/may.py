"""May transfer: first-three waveform delay vs timing and received level."""

import itertools
import runpy
import sys
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import mean, median

import numpy as np
import soundfile as sf
import xlrd

HERE = Path(__file__).resolve().parent
v = runpy.run_path(str(HERE / "voice.py"))
VIEWS = {
    "sw140b": (11, 12, 13, 14, 25),
    "sw143a": (1, 2, 3, 4, 5, 6, 7, 9),
    "sw140a": (2, 3, 15, 16),
}


def measure(audio, times):
    if len(times) != 3:
        return None
    curve = np.zeros(301)
    peaks = []
    for t in times:
        if t < 120 or t + 840 > len(audio):
            return None
        window = audio[t - 120 : t + 840]
        peaks.append(float(np.max(np.abs(window))))
        y = np.convolve(np.abs(np.diff(window)), np.ones(9), mode="same")
        ac = np.correlate(y, y, mode="full")[len(y) - 1 : len(y) + 300]
        if not np.isfinite(ac[0]) or ac[0] <= 0:
            return None
        curve += ac / ac[0]
    if min(peaks) <= 0:
        return None
    lag = int(np.argmax(curve[60:])) + 60
    return round(Decimal(lag) * 1000000 / 60), median(peaks), max(peaks) >= 0.999


def level(a, b, x):
    if a == b or x * x == a * b:
        return "="
    return "A" if (x * x < a * b) == (a < b) else "B"


@dataclass(frozen=True)
class Query:
    tag: str
    sheet: int
    ids: tuple
    truth: str
    choices: tuple
    free: bool
    clipped: bool


def table(root, stem):
    tab = xlrd.open_workbook(str(root / "may" / (stem + ".xls"))).sheet_by_name(
        "Sheet1"
    )
    cols = [str(c).strip() for c in tab.row_values(0)[:5]]
    if cols != ["Coda size", "Focal", "Intensity [V]", "IPI [ms]", "ToA [sec]"]:
        raise ValueError((stem, cols))
    audio, rate = sf.read(root / "may" / (stem + ".flac"))
    if rate != 60000 or audio.ndim != 1:
        raise ValueError(stem)
    ms = []
    features = {}
    for i in range(1, tab.nrows):
        row = tab.row_values(i)
        if not any(c != "" for c in row):
            continue
        n, f = row[:2]
        if n != int(n) or n < 1 or f not in (0, 1):
            raise ValueError((stem, i + 1, n, f))
        times = [Decimal(str(t)) for t in row[4 : 4 + min(3, int(n))]]
        ts = [round(t * 10000000) for t in times]
        g = tuple(b - a for a, b in itertools.pairwise(ts))
        ms.append(v["Mark"](i + 1, stem, ts[0], g, str(int(f))))
        ipi = Decimal(str(row[3] or 0))
        z = measure(audio, [round(t * rate) for t in times])
        if z and ipi.is_finite() and ipi > 0 and ipi != 65535:
            features[i + 1] = (*z, round(ipi * 1000000))
    return ms, features


def build(root, log=False):
    manifest = (HERE / "may.tsv").read_text().splitlines()
    names = set()
    for line in manifest:
        h, name, _ = line.split("\t")
        if name in names or sha256((root / name).read_bytes()).hexdigest() != h:
            raise ValueError(name)
        names.add(name)
    if len(names) != 54:
        raise ValueError("manifest size")
    if log:
        print(
            "files verified",
            len(names),
            "| sheet marks measured opportunities scored disjoint saturated",
        )
    rows = []
    for tag, ns in VIEWS.items():
        for number in ns:
            stem = f"{tag}_Coda_{number}"
            if not all("may/" + stem + e in names for e in (".xls", ".flac")):
                raise ValueError(stem)
            ms, data = table(root, stem)
            block = []
            opportunities = list(v["opps"](ms))
            for a, b, x, free in opportunities:
                ids = a.i, b.i, x.i
                if not all(i in data for i in ids):
                    continue
                delay, amp, clip, sheet = zip(*(data[i] for i in ids), strict=True)
                raw = v["call"](a, b, x, None, (*delay, None))
                t = raw.timing
                p, s = v["guess"](*sheet)
                choices = (
                    t,
                    level(*amp),
                    raw.local,
                    raw.safe if raw.safe != "-" else t,
                    p,
                    s if s != "-" else t,
                )
                block.append(
                    Query(tag, number, ids, raw.truth, choices, free, any(clip))
                )
            if log:
                print(
                    stem,
                    len(ms),
                    len(data),
                    len(opportunities),
                    len(block),
                    sum(r.free for r in block),
                    sum(r.clipped for r in block),
                )
            rows.extend(block)
    return rows


def report(label, rs):
    print(label, len(rs), end=" ")
    if not rs:
        print("NA")
        return None
    hits = [
        sum(0.5 if r.choices[k] == "=" else int(r.choices[k] == r.truth) for r in rs)
        for k in range(6)
    ]
    rates = [x / len(rs) for x in hits]
    print(*hits, "|", *(f"{x:.5f}" for x in rates), end=" |")
    for k in (3, 5):
        changes = [r for r in rs if r.choices[k] != r.choices[0]]
        print(
            " changes/win/loss/was-tie",
            len(changes),
            sum(r.choices[0] != "=" and r.choices[k] == r.truth for r in changes),
            sum(r.choices[0] == r.truth for r in changes),
            sum(r.choices[0] == "=" for r in changes),
            end="",
        )
    print()
    return rates


def main(root):
    rows = build(root, True)
    print(
        "view n correct (ties half) | rates: timing level raw raw+timing sheet sheet+timing | overrides"
    )
    for tag, numbers in VIEWS.items():
        for i in numbers:
            report(
                tag + ":" + str(i), [r for r in rows if r.tag == tag and r.sheet == i]
            )
    enough = True
    passed = True
    for title, select in [
        ("all", lambda r: True),
        ("disjoint", lambda r: r.free),
        ("unsaturated", lambda r: not r.clipped),
    ]:
        print(title)
        blocks = {tag: [r for r in rows if r.tag == tag and select(r)] for tag in VIEWS}
        blocks["omit25"] = [r for r in blocks["sw140b"] if r.sheet != 25]
        rates = {tag: report(tag, g) for tag, g in blocks.items()}
        for t in ("sw140b", "sw143a"):
            s = rates[t]
            if title == "all":
                enough &= len(blocks[t]) >= 20
            if title != "unsaturated":
                passed &= bool(
                    s
                    and s[3] > max(s[0], s[1])
                    and (title == "disjoint" or s[3] >= s[0] + 0.02 - 1e-12)
                )
        for t in ("sw140b", "sw140a", "omit25"):
            report("pool-" + t, blocks[t] + blocks["sw143a"])
            if rates[t] and rates["sw143a"]:
                print(
                    "equal-" + t,
                    *(
                        f"{mean(pair):.5f}"
                        for pair in zip(rates[t], rates["sw143a"], strict=True)
                    ),
                )
    print(
        "raw override challenge:",
        ("pass" if passed else "fail") if enough else "inconclusive",
    )
    for r in rows:
        if r.choices[3] != r.truth:
            print("miss/tie", r.tag, r.sheet, *r.ids, r.truth, *r.choices)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
