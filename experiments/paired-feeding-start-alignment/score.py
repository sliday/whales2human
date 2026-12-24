"""T-2029: paired Norway bout-start alignment across fixed gap rules."""
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
import argparse
import csv
import hashlib
import math
from pathlib import Path
import warnings

import rdata


HASHES = {
    "mtab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
}
GROUPS = {
    "2005-199": ("sw05_199a", "sw05_199b", "S148M"),
    "2017-182": ("sw17_182a", "sw17_182b", "S148M"),
    "2017-186": ("sw17_186a", "sw17_186b", "S148M"),
    "2019-241": ("sw19_241a", "sw19_241b", "S160W"),
    "2019-244": ("sw19_244a", "sw19_245a", "S160W"),
    "2019-255": ("sw19_255b", "sw19_255c", "S160W"),
    "2019-259": ("sw19_259a", "sw19_259b", "S160W"),
}
GAPS = (1, 3, 5)
SHIFTS = (-30.0, 0.0, 30.0)


@dataclass(frozen=True)
class Row:
    tag: str
    sec: float
    positive: bool
    valid: bool
    depth: float
    source_row: int


def finite(x):
    try:
        return math.isfinite(float(x))
    except (TypeError, ValueError):
        return False


def read_source(path, old):
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda x, attrs: x}
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        data = rdata.read_rda(path, constructor_dict=classes)
    table = data["mtab"]
    selected = {tag: [] for a, b, src in GROUPS.values() if src == ("S148M" if old else "S160W") for tag in (a, b)}
    limits = {
        "sw17_182a": 1498947480.0, "sw17_182b": 1498947480.0,
        "sw17_186a": 1499314320.0, "sw17_186b": 1499314320.0,
    }
    for ix, row in enumerate(table.itertuples(index=False), 1):
        tag = row.Tag_ID if old else row.ind
        if tag not in selected:
            continue
        t = float(row.Start_UTC if old else row.datetime)
        if old and tag.startswith("sw05_199"):
            t += 7200.0
        n = row.nBUZZ if old else row.BUZZ_pres
        mask = row.Session == "Baseline" if old else bool(data["fitBool_baseline"][ix - 1])
        z = float(row.depth_first) if finite(row.depth_first) else math.nan
        if not finite(t):
            continue
        if tag in limits and t + 60.0 > limits[tag]:
            continue
        good = bool(mask) and finite(n)
        selected[tag].append(Row(tag, t, bool(finite(n) and float(n) > 0), good, z, ix))
    for tag, rows in selected.items():
        rows.sort(key=lambda r: (r.sec, r.source_row))
        if len({r.sec for r in rows}) != len(rows):
            raise ValueError(f"duplicate timestamp in {tag}")
        for a, b in zip(rows, rows[1:]):
            if abs((b.sec - a.sec) - 60.0) > 1e-5:
                # A real missing source minute is retained as a break, not interpolated.
                continue
    return selected


def bouts(rows, gap):
    result = []
    active = []
    blank = 0
    previous = None
    for row in rows:
        contiguous = previous is not None and abs(row.sec - previous.sec - 60.0) <= 1e-5
        if not row.valid or not contiguous:
            if active:
                result.append(active)
            active, blank = [], 0
        if row.valid:
            if row.positive:
                if active and blank > gap:
                    result.append(active)
                    active = []
                active.append(row)
                blank = 0
            elif active:
                blank += 1
        previous = row
    if active:
        result.append(active)
    return [b for b in result if b]


def covered(rows, anchor):
    """All valid minute rows cover [anchor-120, anchor+120] without gaps."""
    times = [r.sec for r in rows]
    left, right = anchor - 120.0, anchor + 120.0
    first = bisect_right(times, left + 1e-9) - 1
    last = bisect_left(times, right - 1e-9) - 1
    if first < 0 or last < first or last >= len(rows):
        return False
    seq = rows[first:last + 1]
    return (seq[0].sec <= left + 1e-8 and seq[-1].sec + 60.0 >= right - 1e-8
            and all(r.valid for r in seq)
            and all(abs(b.sec - a.sec - 60.0) <= 1e-5 for a, b in zip(seq, seq[1:])))


def at(rows, anchor):
    times = [r.sec for r in rows]
    i = bisect_right(times, anchor) - 1
    if i < 0 or anchor >= rows[i].sec + 60.0 - 1e-8:
        return None
    return rows[i]


def anchor_ok(a_rows, b_rows, a_row, b_bouts):
    t = a_row.sec + 30.0
    b_row = at(b_rows, t)
    if (not finite(a_row.depth) or b_row is None or not finite(b_row.depth)
            or not covered(a_rows, t) or not covered(b_rows, t)):
        return None
    hit = any(abs((start.sec + 30.0) - t) <= 120.0 + 1e-8
              for bout in b_bouts for start in (bout[0],))
    return int(hit)


def direction(a_rows, b_rows, gap):
    A = bouts(a_rows, gap)
    B = bouts(b_rows, gap)
    values = []
    cases = []
    dropped = Counter()
    for bout in A:
        onset = bout[0]
        later = next((r for r in bout[1:] if r.sec - onset.sec >= 120.0 - 1e-8), None)
        if later is None:
            dropped["no interior positive control"] += 1
            continue
        y0 = anchor_ok(a_rows, b_rows, onset, B)
        y1 = anchor_ok(a_rows, b_rows, later, B)
        if y0 is None or y1 is None:
            dropped["incomplete paired coverage or depth"] += 1
            continue
        values.append((y0, y1, onset.source_row, later.source_row))
        cases.append((onset.source_row, later.source_row, y0, y1))
    n = len(values)
    onset_rate = sum(v[0] for v in values) / n if n else math.nan
    control_rate = sum(v[1] for v in values) / n if n else math.nan
    return {"n": n, "onset": onset_rate, "control": control_rate,
            "delta": onset_rate - control_rate if n else math.nan,
            "drops": dict(dropped), "cases": cases}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mtab", type=Path)
    p.add_argument("supplement", type=Path)
    p.add_argument("--case-out", type=Path, help="write row-level audit outside the checkout")
    args = p.parse_args()
    paths = {"mtab.Rd": args.mtab, "Supplementary_data.Rdata": args.supplement}
    for name, path in paths.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
            raise ValueError(f"Unexpected pinned input: {name}")
    old = read_source(args.mtab, True)
    new = read_source(args.supplement, False)
    tags = {**old, **new}
    out = []
    cases_out = []
    for gap in GAPS:
        for shift in SHIFTS:
            per_group = {}
            for label, (ta, tb, source) in GROUPS.items():
                base = old if source == "S148M" else new
                A = base[ta]
                B0 = base[tb]
                # Shift the second tag of the ordered pair in each direction.
                B = [Row(r.tag, r.sec + shift, r.positive, r.valid, r.depth, r.source_row) for r in B0]
                A_shifted = [Row(r.tag, r.sec + shift, r.positive, r.valid, r.depth, r.source_row) for r in A]
                dirs = [(ta, tb, direction(A, B, gap)), (tb, ta, direction(B0, A_shifted, gap))]
                nonempty = [x[2] for x in dirs if x[2]["n"]]
                per_group[label] = {
                    "n": sum(d["n"] for _, _, d in dirs),
                    "dirs": dirs,
                    "onset": sum(d["onset"] for d in nonempty) / len(nonempty) if nonempty else math.nan,
                    "control": sum(d["control"] for d in nonempty) / len(nonempty) if nonempty else math.nan,
                    "delta": sum(d["delta"] for d in nonempty) / len(nonempty) if nonempty else math.nan,
                }
                for a, b, d in dirs:
                    out.append((gap, shift, label, a, b, d["n"], d["onset"], d["control"], d["delta"], d["drops"]))
                    for onset_row, control_row, onset_hit, control_hit in d["cases"]:
                        cases_out.append({"gap": gap, "shift_s": f"{shift:g}", "group": label,
                                          "A": a, "B": b, "A_onset_row": onset_row,
                                          "A_control_row": control_row, "B_near_A_onset": onset_hit,
                                          "B_near_A_control": control_hit})
            for panel, labels in (("2019", ["2019-241", "2019-244", "2019-255", "2019-259"]),
                                  ("earlier", ["2005-199", "2017-182", "2017-186"])):
                vals = [per_group[k] for k in labels if math.isfinite(per_group[k]["delta"])]
                n_supported = len(vals)
                d = sum(v["delta"] for v in vals) / n_supported if n_supported else math.nan
                onset = sum(v["onset"] for v in vals) / n_supported if n_supported else math.nan
                control = sum(v["control"] for v in vals) / n_supported if n_supported else math.nan
                print(f"SUMMARY,gap={gap},shift={shift:g},panel={panel},groups={n_supported},onset={onset:.6f},control={control:.6f},delta={d:.6f}")
            for label in GROUPS:
                v = per_group[label]
                print(f"GROUP,gap={gap},shift={shift:g},id={label},cases={v['n']},onset={v['onset']:.6f},control={v['control']:.6f},delta={v['delta']:.6f}")
    print("DIRECTION,gap,shift,group,A,B,n,onset,control,delta,exclusions")
    for row in out:
        gap, shift, label, a, b, n, onset, control, delta, drops = row
        print(f"DIRECTION,{gap},{shift:g},{label},{a[-4:]},{b[-4:]},{n},{onset:.6f},{control:.6f},{delta:.6f},{drops}")
    if args.case_out:
        fields = ("gap", "shift_s", "group", "A", "B", "A_onset_row", "A_control_row",
                  "B_near_A_onset", "B_near_A_control")
        with args.case_out.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(cases_out)


if __name__ == "__main__":
    main()
