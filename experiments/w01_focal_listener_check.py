"""Independent recount for T-2553. Does not import the primary scorer."""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
from collections import defaultdict
from pathlib import Path

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MONTHS = {"מרץ": "03", "אפר": "04", "אפריל": "04", "מאי": "05"}
DEV = [
    "2014-04-16",
    "2014-04-24",
    "2014-04-29",
    "2015-03-02",
    "2015-03-19",
    "2015-03-26",
    "2015-03-31",
]


def day_of(text):
    day, month, year = text.strip().split("-")
    month = MONTHS.get(month, month)
    if not str(month).isdigit():
        raise SystemExit(f"bad date {text}")
    return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"


def read_table(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise SystemExit("checksum mismatch")
    table = []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        idx = {name: i for i, name in enumerate(header)}
        for n, rec in enumerate(reader, start=2):
            tag = rec[idx["Tag"]]
            if tag == "sw133b":
                continue
            clicks = int(float(rec[idx["nClicks"]]))
            gaps = []
            missing = False
            for i in range(1, clicks):
                key = f"ICI{i}"
                if key not in idx:
                    missing = True
                    break
                cell = rec[idx[key]].strip()
                if cell == "":
                    missing = True
                    break
                gaps.append(float(cell))
            t0 = float(rec[idx["TsTo"]])
            stamps = [t0]
            ok = (not missing) and all(g > 0 for g in gaps)
            if ok:
                acc = t0
                for g in gaps:
                    acc += g
                    stamps.append(acc)
            table.append(
                {
                    "line": n,
                    "tag": tag,
                    "date": day_of(rec[idx["Date"]]),
                    "focal": rec[idx["Focal"]].strip(),
                    "clicks": clicks,
                    "gaps": None if missing else gaps,
                    "ok": ok,
                    "t": stamps,
                    "start": t0,
                    "stop": stamps[-1] if ok else None,
                }
            )
    return table


def pace_ok(gaps):
    head = gaps[:8]
    if len(head) != 8:
        return None
    if min(head) < 0.015 - 1e-8 or max(head[0], head[1]) > 0.23 + 1e-7:
        return None
    pick = 1 if head[1] > head[0] else 0
    window = head[pick + 1 : pick + 7] if head[pick] >= 0.1 - 1e-10 else head[:6]
    ordered = sorted(window)
    mid = ordered[len(ordered) // 2]
    if len(ordered) % 2 == 0:
        mid = 0.5 * (ordered[len(ordered) // 2 - 1] + ordered[len(ordered) // 2])
    if 0.030 <= mid <= 0.060:
        return mid
    return None


def copy_elsewhere(call, same_day):
    if call["gaps"] is None:
        return False
    for other in same_day:
        if other["tag"] == call["tag"] or other["clicks"] != call["clicks"]:
            continue
        if other["gaps"] is None or len(other["gaps"]) != len(call["gaps"]):
            continue
        if max(abs(a - b) for a, b in zip(call["gaps"], other["gaps"])) <= 0.002:
            return True
    return False


def clicks_for(call):
    if not call["ok"] or call["clicks"] < 9:
        return []
    pace = pace_ok(call["gaps"])
    if pace is None or min(call["gaps"]) < 0.015 - 1e-8:
        return []
    first = None
    for i in range(7, len(call["gaps"])):
        if call["gaps"][i] >= 0.100:
            first = i + 2
            break
    out = []
    for click in range(9, call["clicks"] + 1):
        already = any(call["gaps"][i] >= 0.100 for i in range(7, click - 1))
        if first is not None and click == first:
            out.append((click, True, pace))
            break
        if already:
            break
        out.append((click, False, pace))
    return out


def wearer_ok(tag_rows, t0, caller_start):
    done = [
        c
        for c in tag_rows
        if c["focal"] in ("1", "1.0") and c["stop"] is not None and c["stop"] <= t0 + 1e-12
    ]
    if not done:
        return None, "no_wearer"
    done.sort(key=lambda c: (c["stop"], c["start"], c["line"]))
    last = done[-1]
    wait = t0 - last["stop"]
    if wait > 30 + 1e-12:
        return None, "inactive"
    if wait <= 0:
        return None, "recency"
    if len(done) < 2:
        return None, "history"
    gap = last["start"] - done[-2]["start"]
    if gap <= 0 or gap > 30 + 1e-12:
        return None, "history"
    mine = [c for c in tag_rows if c["focal"] in ("1", "1.0")]
    if any(
        c["stop"] is not None and c["start"] <= t0 + 1e-12 and c["stop"] > t0 + 1e-12
        for c in mine
    ):
        return None, "active"
    if any(caller_start < c["start"] <= t0 + 1e-12 for c in mine):
        return None, "already_calling"
    nxt = [c["start"] for c in mine if t0 < c["start"] <= t0 + 10 + 1e-12]
    return {"wait": wait, "gap": gap, "next": min(nxt) if nxt else None}, None


def solve(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[piv][col]) < 1e-12:
            raise SystemExit("singular")
        m[col], m[piv] = m[piv], m[col]
        div = m[col][col]
        for j in range(col, n + 1):
            m[col][j] /= div
        for r in range(n):
            if r == col:
                continue
            f = m[r][col]
            for j in range(col, n + 1):
                m[r][j] -= f * m[col][j]
    return [m[i][n] for i in range(n)]


def fit(rows, extra):
    p = 7 if extra else 6
    xtx = [[0.0] * p for _ in range(p)]
    xty = [0.0] * p
    for row in rows:
        x = [1.0, row["lw"], row["lg"], row["le"], float(row["click"]), row["pace"]]
        if extra:
            x.append(1.0 if row["trig"] else 0.0)
        for i in range(p):
            xty[i] += x[i] * row["y"]
            for j in range(p):
                xtx[i][j] += x[i] * x[j]
    return solve(xtx, xty)


def pred(coef, row, extra):
    x = [1.0, row["lw"], row["lg"], row["le"], float(row["click"]), row["pace"]]
    if extra:
        x.append(1.0 if row["trig"] else 0.0)
    return sum(c * v for c, v in zip(coef, x))


def collect(table):
    panel = [r for r in table if r["date"] in DEV]
    by_date = defaultdict(list)
    by_tag = defaultdict(list)
    for row in panel:
        by_date[row["date"]].append(row)
        by_tag[row["tag"]].append(row)
    counts = defaultdict(int)
    scored = []
    for call in panel:
        if call["focal"] not in ("0", "0.0"):
            continue
        if copy_elsewhere(call, by_date[call["date"]]):
            counts["disputed"] += 1
            continue
        ops = clicks_for(call)
        if not ops:
            counts["ineligible"] += 1
            continue
        for click, trig, pace in ops:
            kind = "trigger" if trig else "peer"
            counts[kind + "_opp"] += 1
            t0 = call["t"][click - 1]
            elapsed = t0 - call["start"]
            rec, why = wearer_ok(by_tag[call["tag"]], t0, call["start"])
            if why:
                counts[kind + "_" + why] += 1
                continue
            if elapsed <= 0:
                counts[kind + "_elapsed"] += 1
                continue
            if rec["next"] is None:
                counts[kind + "_unknown"] += 1
                continue
            latency = rec["next"] - t0
            scored.append(
                {
                    "date": call["date"],
                    "click": click,
                    "trig": trig,
                    "pace": pace,
                    "elapsed": elapsed,
                    "lw": math.log10(rec["wait"]),
                    "lg": math.log10(rec["gap"]),
                    "le": math.log10(elapsed),
                    "y": math.log10(latency),
                }
            )
            counts[kind + "_scored"] += 1
    return scored, counts


def lodo_mae(scored):
    dates = sorted({r["date"] for r in scored})
    bases = []
    fulls = []
    gains = []
    printed = []
    for held in dates:
        train = [r for r in scored if r["date"] != held]
        test = [r for r in scored if r["date"] == held]
        b = fit(train, False)
        f = fit(train, True)
        mb = sum(abs(r["y"] - pred(b, r, False)) for r in test) / len(test)
        mf = sum(abs(r["y"] - pred(f, r, True)) for r in test) / len(test)
        bases.append(mb)
        fulls.append(mf)
        gains.append(mb - mf)
        printed.append((held, mb, mf, mb - mf, f[-1]))
    return printed, sum(gains) / len(gains)


def matched_sign(scored):
    trigs = [r for r in scored if r["trig"]]
    peers = [r for r in scored if not r["trig"]]
    by_date = defaultdict(list)
    for trig in trigs:
        cand = []
        for peer in peers:
            if peer["date"] != trig["date"] or peer["click"] != trig["click"]:
                continue
            dt = abs(peer["elapsed"] - trig["elapsed"])
            dp = abs(peer["pace"] - trig["pace"])
            if dt <= 0.100 and dp <= 0.010:
                cand.append((dt + 4 * dp, peer["y"]))
        if not cand:
            continue
        near = sorted(cand, key=lambda x: x[0])[:3]
        by_date[trig["date"]].append(sum(y for _, y in near) / len(near) - trig["y"])
    means = [sum(v) / len(v) for v in by_date.values()]
    return (sum(means) / len(means)) if means else float("nan")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    scored, counts = collect(read_table(args.csv))
    print(
        "check opportunities "
        f"trigger {counts['trigger_opp']} peer {counts['peer_opp']} "
        f"disputed {counts['disputed']}"
    )
    print(
        f"check scored trigger {counts['trigger_scored']} "
        f"peer {counts['peer_scored']}"
    )
    if counts["trigger_scored"] and counts["peer_scored"]:
        printed, gain = lodo_mae(scored)
        for date, mb, mf, g, coef in printed:
            print(f"check {date}: {mb:.5f} / {mf:.5f} / {g:+.5f} / {coef:+.5f}")
        print(f"check equal-date gain {gain:+.5f}")
        sign = matched_sign(scored)
        print(f"check matched equal-date {sign:+.5f}")
    print("check done")


if __name__ == "__main__":
    main()
