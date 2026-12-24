"""Independent row-sequence reconstruction for T-2029 aggregate results."""
import argparse
import csv
import hashlib
import math
from pathlib import Path
import warnings

import rdata


PINNED = {
    "mtab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
}
PAIRS = [
    ("2005-199", ("sw05_199a", "sw05_199b"), False),
    ("2017-182", ("sw17_182a", "sw17_182b"), False),
    ("2017-186", ("sw17_186a", "sw17_186b"), False),
    ("2019-241", ("sw19_241a", "sw19_241b"), True),
    ("2019-244", ("sw19_244a", "sw19_245a"), True),
    ("2019-255", ("sw19_255b", "sw19_255c"), True),
    ("2019-259", ("sw19_259a", "sw19_259b"), True),
]
GAP_RULES = (1, 3, 5)
CLOCKS = (-30.0, 0.0, 30.0)
END_LIMIT = {"sw17_182a": 1498947480.0, "sw17_182b": 1498947480.0,
             "sw17_186a": 1499314320.0, "sw17_186b": 1499314320.0}


def numeric(x):
    try:
        value = float(x)
        return value if math.isfinite(value) else None
    except (TypeError, ValueError):
        return None


def load(path, modern):
    default = rdata.conversion.DEFAULT_CLASS_MAP
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        obj = rdata.read_rda(path, constructor_dict={**default, "POSIXct": lambda x, attrs: x})
    frame = obj["mtab"]
    wanted = {tag for _, tags, is_modern in PAIRS if is_modern == modern for tag in tags}
    starts = {tag: [] for tag in wanted}
    for position, record in enumerate(frame.itertuples(index=False), start=1):
        tag = record.ind if modern else record.Tag_ID
        if tag not in wanted:
            continue
        stamp = numeric(record.datetime if modern else record.Start_UTC)
        count = numeric(record.BUZZ_pres if modern else record.nBUZZ)
        depth = numeric(record.depth_first)
        active = bool(obj["fitBool_baseline"][position - 1]) if modern else record.Session == "Baseline"
        if stamp is None:
            continue
        if not modern and tag.startswith("sw05_199"):
            stamp += 7200.0
        if tag in END_LIMIT and stamp + 60 > END_LIMIT[tag]:
            continue
        starts[tag].append({"t": stamp, "p": count is not None and count > 0,
                            "ok": bool(active) and count is not None,
                            "z": depth, "row": position})
    for tag, seq in starts.items():
        seq.sort(key=lambda x: (x["t"], x["row"]))
        if any(y["t"] <= x["t"] for x, y in zip(seq, seq[1:])):
            raise ValueError("duplicate or reversed minute grid: " + tag)
    return starts


def split_bouts(sequence, max_silence):
    # First isolate runs with known one-minute observations, then bridge only
    # a bounded count of explicit negative rows within each run.
    bouts = []
    run = []
    for row in sequence:
        if row["ok"] and (not run or abs(row["t"] - run[-1]["t"] - 60) < 1e-5):
            run.append(row)
        else:
            if run:
                bouts.extend(split_valid_run(run, max_silence))
            run = [row] if row["ok"] else []
    if run:
        bouts.extend(split_valid_run(run, max_silence))
    return bouts


def split_valid_run(run, max_silence):
    positives = [i for i, row in enumerate(run) if row["p"]]
    out, current = [], []
    for ix in positives:
        if current and ix - current[-1] - 1 > max_silence:
            out.append([run[j] for j in current])
            current = []
        current.append(ix)
    if current:
        out.append([run[j] for j in current])
    return out


def window_valid(rows, center):
    lo, hi = center - 120.0, center + 120.0
    relevant = [r for r in rows if r["t"] < hi - 1e-9 and r["t"] + 60 > lo + 1e-9]
    if not relevant or relevant[0]["t"] > lo + 1e-8 or relevant[-1]["t"] + 60 < hi - 1e-8:
        return False
    return all(r["ok"] for r in relevant) and all(
        abs(right["t"] - left["t"] - 60) <= 1e-5 for left, right in zip(relevant, relevant[1:]))


def depth_at(rows, center):
    hits = [r for r in rows if r["t"] <= center < r["t"] + 60]
    return hits[0] if len(hits) == 1 and hits[0]["z"] is not None else None


def event(a_rows, b_rows, target, b_start_times):
    point = target["t"] + 30
    if (target["z"] is None or not window_valid(a_rows, point)
            or not window_valid(b_rows, point)):
        return None
    if depth_at(b_rows, point) is None:
        return None
    return int(any(abs(t - point) <= 120 + 1e-8 for t in b_start_times))


def score_direction(a_rows, b_rows, gap):
    a_bouts = split_bouts(a_rows, gap)
    b_starts = [bout[0]["t"] + 30 for bout in split_bouts(b_rows, gap)]
    yes, no, cases = [], [], []
    for bout in a_bouts:
        first = bout[0]
        later_rows = [r for r in bout[1:] if r["t"] - first["t"] >= 120 - 1e-8]
        if not later_rows:
            continue
        later = later_rows[0]
        y_first = event(a_rows, b_rows, first, b_starts)
        y_later = event(a_rows, b_rows, later, b_starts)
        if y_first is not None and y_later is not None:
            yes.append(y_first)
            no.append(y_later)
            cases.append((first["row"], later["row"], y_first, y_later))
    if not yes:
        return None
    return sum(yes) / len(yes), sum(no) / len(no), len(yes), cases


def fmt(x):
    return "nan" if x is None else f"{x:.6f}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mtab", type=Path)
    parser.add_argument("supplement", type=Path)
    parser.add_argument("--case-out", type=Path, help="write source-locator recount for private audit")
    parser.add_argument("--score-output", type=Path, help="compare recomputed aggregates with scorer output")
    args = parser.parse_args()
    for path in (args.mtab, args.supplement):
        if hashlib.sha256(path.read_bytes()).hexdigest() != PINNED[path.name]:
            raise ValueError("pinned input mismatch: " + path.name)
    old, new = load(args.mtab, False), load(args.supplement, True)
    data = {**old, **new}
    case_rows = []
    aggregate_rows = []
    for gap in GAP_RULES:
        for shift in CLOCKS:
            per_pair = {}
            directions = {}
            for label, (left, right), modern in PAIRS:
                a, b = data[left], data[right]
                shifted_a = [{**r, "t": r["t"] + shift} for r in a]
                shifted_b = [{**r, "t": r["t"] + shift} for r in b]
                vals = []
                for src, dst, x, y in ((left, right, a, shifted_b), (right, left, b, shifted_a)):
                    result = score_direction(x, y, gap)
                    directions[(label, src, dst)] = result
                    if result:
                        vals.append(result)
                        for row_a, row_c, hit_a, hit_c in result[3]:
                            case_rows.append({"gap": gap, "shift_s": f"{shift:g}", "group": label,
                                              "A": src, "B": dst, "A_onset_row": row_a,
                                              "A_control_row": row_c, "B_near_A_onset": hit_a,
                                              "B_near_A_control": hit_c})
                per_pair[label] = None if not vals else tuple(sum(x[i] for x in vals) / len(vals) for i in (0, 1))
            for panel, labels in (("2019", [x[0] for x in PAIRS if x[2]]),
                                  ("earlier", [x[0] for x in PAIRS if not x[2]])):
                values = [per_pair[key] for key in labels if per_pair[key] is not None]
                onset = sum(x[0] for x in values) / len(values) if values else None
                control = sum(x[1] for x in values) / len(values) if values else None
                delta = onset - control if values else None
                aggregate_rows.append(f"SUMMARY,gap={gap},shift={shift:g},panel={panel},groups={len(values)},onset={fmt(onset)},control={fmt(control)},delta={fmt(delta)}")
            for label, _, _ in PAIRS:
                pair = per_pair[label]
                n = sum(result[2] for (g, _, _), result in directions.items()
                        if g == label and result is not None)
                if pair is None:
                    onset = control = delta = None
                else:
                    onset, control = pair
                    delta = onset - control
                aggregate_rows.append(f"GROUP,gap={gap},shift={shift:g},id={label},cases={n},onset={fmt(onset)},control={fmt(control)},delta={fmt(delta)}")
    if args.score_output:
        observed = [line.strip() for line in args.score_output.read_text(encoding="utf-8-sig").splitlines()
                    if line.startswith(("SUMMARY,", "GROUP,"))]
        if observed != aggregate_rows:
            raise AssertionError("independent aggregate reconstruction differs from scorer output")
        print(f"verified {len(aggregate_rows)} independent aggregate lines")
    for line in aggregate_rows:
        print(line)
    if args.case_out:
        fields = ("gap", "shift_s", "group", "A", "B", "A_onset_row", "A_control_row",
                  "B_near_A_onset", "B_near_A_control")
        with args.case_out.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(case_rows)


if __name__ == "__main__":
    main()
