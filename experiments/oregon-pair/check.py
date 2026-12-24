"""Stream files again, check their SHA-256 against inputs.csv, and compare every value with files.csv.

check.py              six slots: three read on both hydrophones, three on 105 alone (0.35 GB, a few minutes)
check.py --files N    N more, drawn at random
check.py --all OUT    all 2,540 slots, 142 GB; writes the new values to OUT. Sound is not stored.

Each run first tests the rules for whales at once, for uneven intervals and for the knocking on made-up clicks."""

import argparse
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from pair import lone, minutes, slot, steady
from table import load

FIRST = {("2024-04-08", "04:15"), ("2024-06-16", "10:05"), ("2023-10-19", "07:50")}  # both: knocking, several whales, faint noise
FIRST |= {("2024-04-24", "17:50"), ("2024-04-30", "13:35"), ("2024-04-16", "01:50")}  # 105 alone: knocking, a whale, neither


def pins():
    """{(date, time): {hydrophone: (path, SHA-256)}}"""
    out = {}
    for r in load("inputs.csv"):
        path = f"HYDBBA{r['hydrophone']}/{r['date'].replace('-', '/')}/{r['file']}"
        out.setdefault((r["date"], r["time"]), {})[int(r["hydrophone"])] = path, r["sha256"]
    return out


def rules():
    """Made-up cases with a known answer."""

    def train(start, stop, delay, step=0.7, drift=0.0):
        t = np.arange(start, stop, step)
        return {"t": t, "delay": delay + drift * t, "score": 100.0, "whale": True}

    assert minutes([train(0, 19, 0, drift=0.001), train(35, 54, 0, drift=0.001)], 60) == [1]  # one whale in turn, its delay drifting
    assert minutes([train(0, 40, 0, drift=0.001), train(38, 60, 0, drift=0.001)], 60) == [1]  # the same with 2 s in common
    assert minutes([train(0, 50, 0), train(5.2, 55, 0.02, 0.83)], 60) == [1]  # together, one direction
    assert minutes([train(0, 50, 0), train(5.2, 55, 0.1, 0.83)], 60) == [2]  # together, two directions
    assert minutes([train(0, 25, 0), train(0.2, 58, 0.1, 0.83), train(30, 58, 0.3, 0.61)], 60) == [2]  # three, never all at once
    gaps = np.r_[np.tile([1.0, 1.01], 5), 2.0, 1.0]  # the last two changes come from a missed click
    assert abs(steady(np.cumsum(gaps)) - np.log(1.01)) < 1e-9
    assert steady(np.arange(6.0)) == 0 == steady(np.cumsum([1, 1.1, 1, 1.1, 1, 1.1]))  # no change; four changes left
    t = np.sort(np.random.default_rng(1).uniform(0, 300, 1200))
    spec = np.full((len(t), 2, 14), 100, "u1")
    spec[:, 0, :2] += 12  # 6 dB more at 2 to 6 kHz
    level = np.random.default_rng(2).normal(15, 2, len(t))
    assert [lone(t, level, spec, s)[1] for s in (300, 600)] == [True, False]  # 4 and 2 clicks a second
    spec[:, 0, 3:6] += 4  # now 4 dB more
    assert not lone(t, level, spec, 300)[1]
    print("rules: as expected")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--files", type=int, default=0)
    a.add_argument("--all")
    a = a.parse_args()
    rules()
    rows, known = load("files.csv"), pins()
    some = [r for r in rows if (r["date"], r["time"]) in FIRST]
    some += random.sample(rows, a.files)
    out, bad = [], 0
    for r in rows if a.all else some:
        key = r["date"], r["time"]
        try:
            new = slot(*key, pair=bool(r["whale"]), pins=known[key])[0]
        except (ValueError, OSError) as e:  # another file than ours, or none
            print(*key, "NOT READ:", e, flush=True)
            bad += 1
            continue
        new = {k: str(v) for k, v in new.items()}
        wrong = {k: v for k, v in new.items() if r[k] != v}
        bad += bool(wrong)
        out.append(dict.fromkeys(r, "") | {"sample": r["sample"], "date": key[0], "time": key[1], "first_rule": r["first_rule"]} | new)
        print(*key, f"DIFFERENT: {wrong}" if wrong else "same", flush=True)
    if a.all and out:
        with open(a.all, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, out[0], lineterminator="\n")
            w.writeheader()
            w.writerows(out)
    print(bad, "differences in", len(rows if a.all else some), "slots")
    return bad > 0


if __name__ == "__main__":
    sys.exit(main())
