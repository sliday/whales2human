"""Independent recount for T-463. Does not import the primary scorer."""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
from pathlib import Path

PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
PRIMARY = {
    "sw106a": "2014-04-16",
    "sw114b": "2014-04-24",
    "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090b": "2015-03-31",
}
SAME_DAY = {
    "2014-04-16": ["sw106a", "sw106b"],
    "2014-04-24": ["sw114a", "sw114b"],
    "2014-04-29": ["sw119a", "sw119b"],
    "2015-03-02": ["sw061b"],
    "2015-03-19": ["sw078a", "sw078b", "sw078c"],
    "2015-03-26": ["sw085a"],
    "2015-03-31": ["sw090a", "sw090b"],
}


def read_table(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise SystemExit("checksum mismatch")
    table = []
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        idx = {name: i for i, name in enumerate(header)}
        for n, rec in enumerate(reader, start=2):
            clicks = int(rec[idx["nClicks"]])
            gaps = [float(rec[idx[f"ICI{i}"]]) for i in range(1, clicks)]
            t0 = float(rec[idx["TsTo"]])
            stamps = [t0]
            acc = t0
            for g in gaps:
                acc += g
                stamps.append(acc)
            table.append(
                {
                    "line": n,
                    "rec": rec[idx["REC"]],
                    "tag": rec[idx["REC"]][:6],
                    "who": rec[idx["Whale"]],
                    "clicks": clicks,
                    "gaps": gaps,
                    "t": stamps,
                    "start": t0,
                    "stop": stamps[-1],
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


def clone_elsewhere(call, pool):
    for other in pool:
        if other["tag"] == call["tag"] or other["clicks"] != call["clicks"]:
            continue
        if call["clicks"] < 2:
            continue
        delta = 0.0
        for a, b in zip(call["gaps"], other["gaps"]):
            delta = max(delta, abs(a - b))
        if delta < 0.002:
            return True
    return False


def first_slow_click(gaps):
    click = 9
    gi = 7
    while gi < len(gaps):
        if gaps[gi] >= 0.100:
            return click
        gi += 1
        click += 1
    return None


def lstsq(xs, ys):
    p = len(xs[0])
    ata = [[0.0] * p for _ in range(p)]
    aty = [0.0] * p
    for x, y in zip(xs, ys):
        for i in range(p):
            aty[i] += x[i] * y
            for j in range(p):
                ata[i][j] += x[i] * x[j]
    # Gauss-Jordan
    m = [ata[i][:] + [aty[i]] for i in range(p)]
    for i in range(p):
        piv = i
        for r in range(i + 1, p):
            if abs(m[r][i]) > abs(m[piv][i]):
                piv = r
        m[i], m[piv] = m[piv], m[i]
        div = m[i][i]
        for c in range(i, p + 1):
            m[i][c] /= div
        for r in range(p):
            if r == i:
                continue
            f = m[r][i]
            for c in range(i, p + 1):
                m[r][c] -= f * m[i][c]
    return [m[i][p] for i in range(p)]


def xrow(item, trigger):
    row = [1.0, item["lr"], item["li"], item["le"], float(item["click"]), item["pace"]]
    if trigger:
        row.append(1.0 if item["trig"] else 0.0)
    return row


def collect(path):
    table = read_table(path)
    by_date_tag = {}
    for row in table:
        for date, tags in SAME_DAY.items():
            if row["tag"] in tags:
                by_date_tag.setdefault((date, row["tag"]), []).append(row)
    primary = [r for r in table if r["tag"] in PRIMARY]
    recs = {}
    for row in primary:
        recs.setdefault(row["rec"], []).append(row)

    stats = {
        "disputed": 0,
        "ineligible": 0,
        "trigger_opp": 0,
        "peer_opp": 0,
        "trigger_scored": 0,
        "peer_scored": 0,
        "trigger_unknown": 0,
        "peer_unknown": 0,
    }
    scored = []
    for call in primary:
        date = PRIMARY[call["tag"]]
        pool = []
        for tag in SAME_DAY[date]:
            pool.extend(by_date_tag.get((date, tag), []))
        if clone_elsewhere(call, pool):
            stats["disputed"] += 1
            continue
        pace = pace_ok(call["gaps"])
        if call["clicks"] < 9 or pace is None or min(call["gaps"]) < 0.015 - 1e-8:
            stats["ineligible"] += 1
            continue
        slow = first_slow_click(call["gaps"])
        clicks = []
        for click in range(9, call["clicks"] + 1):
            already = False
            for gi in range(7, click - 1):
                if call["gaps"][gi] >= 0.100:
                    already = True
                    break
            if slow is not None and click == slow:
                clicks.append((click, True))
                break
            if already:
                break
            clicks.append((click, False))
        for click, trig in clicks:
            stats["trigger_opp" if trig else "peer_opp"] += 1
            t0 = call["t"][click - 1]
            # recipient: other role whose latest finished coda ended last
            role_done = {}
            roles = sorted({c["who"] for c in recs[call["rec"]] if c["who"] != call["who"]})
            if not roles:
                continue
            for role in roles:
                done = [c for c in recs[call["rec"]] if c["who"] == role and c["stop"] <= t0 + 1e-12]
                if done:
                    role_done[role] = done
            if not role_done:
                continue
            best_role = None
            best_end = -1e99
            for role, done in role_done.items():
                end = max(c["stop"] for c in done)
                if end > best_end:
                    best_end = end
                    best_role = role
            done = sorted(role_done[best_role], key=lambda c: (c["stop"], c["start"], c["line"]))
            last = done[-1]
            recency = t0 - last["stop"]
            if recency > 10 + 1e-12 or recency <= 0 or len(done) < 2:
                continue
            isi = last["start"] - done[-2]["start"]
            if isi <= 0 or isi > 30 + 1e-12:
                continue
            role_calls = [c for c in recs[call["rec"]] if c["who"] == best_role]
            if any(c["start"] <= t0 + 1e-12 and c["stop"] > t0 + 1e-12 for c in role_calls):
                continue
            if any(call["start"] < c["start"] <= t0 + 1e-12 for c in role_calls):
                continue
            nxt = [c["start"] for c in role_calls if t0 < c["start"] <= t0 + 10 + 1e-12]
            elapsed = t0 - call["start"]
            if elapsed <= 0:
                continue
            item = {
                "date": date,
                "click": click,
                "trig": trig,
                "pace": pace,
                "elapsed": elapsed,
                "lr": math.log10(recency),
                "li": math.log10(isi),
                "le": math.log10(elapsed),
            }
            if not nxt:
                stats["trigger_unknown" if trig else "peer_unknown"] += 1
                continue
            latency = min(nxt) - t0
            item["y"] = math.log10(latency)
            item["within_2s"] = latency <= 2 + 1e-12
            scored.append(item)
            stats["trigger_scored" if trig else "peer_scored"] += 1
    return scored, stats


def lodo_mae(scored):
    dates = sorted({r["date"] for r in scored})
    out = {}
    for held in dates:
        train = [r for r in scored if r["date"] != held]
        test = [r for r in scored if r["date"] == held]
        b = lstsq([xrow(r, False) for r in train], [r["y"] for r in train])
        f = lstsq([xrow(r, True) for r in train], [r["y"] for r in train])
        mb = sum(abs(r["y"] - sum(ci * xi for ci, xi in zip(b, xrow(r, False)))) for r in test) / len(test)
        mf = sum(abs(r["y"] - sum(ci * xi for ci, xi in zip(f, xrow(r, True)))) for r in test) / len(test)
        out[held] = (mb, mf, mb - mf, f[-1])
    return out


def matched_sign(scored):
    trigs = [r for r in scored if r["trig"]]
    peers = [r for r in scored if not r["trig"]]
    by_date = {}
    unmatched = 0
    n = 0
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
            unmatched += 1
            continue
        near = sorted(cand, key=lambda z: z[0])[:3]
        diff = sum(y for _, y in near) / len(near) - trig["y"]
        by_date.setdefault(trig["date"], []).append(diff)
        n += 1
    date_means = [sum(v) / len(v) for v in by_date.values()]
    equal = sum(date_means) / len(date_means) if date_means else float("nan")
    return n, unmatched, equal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    scored, stats = collect(args.csv)
    print("check disputed", stats["disputed"], "ineligible", stats["ineligible"])
    print(
        "check opportunities",
        stats["trigger_opp"],
        stats["peer_opp"],
        "scored",
        stats["trigger_scored"],
        stats["peer_scored"],
        "unknown",
        stats["trigger_unknown"],
        stats["peer_unknown"],
    )
    fit = lodo_mae(scored)
    gains = []
    for date in sorted(fit):
        mb, mf, gain, coef = fit[date]
        gains.append(gain)
        print(f"check {date}: {mb:.5f} / {mf:.5f} / {gain:+.5f} / {coef:+.5f}")
    print(f"check equal-date gain {sum(gains)/len(gains):+.5f}")
    n, unmatched, equal = matched_sign(scored)
    print(f"check matched {n} unmatched {unmatched} equal-date {equal:+.5f}")
    dates = sorted({r["date"] for r in scored})
    pooled_base = []
    pooled_full = []
    date_base = []
    date_full = []
    for held in dates:
        train = [r for r in scored if r["date"] != held]
        test = [r for r in scored if r["date"] == held]
        p_all = sum(r["within_2s"] for r in train) / len(train)
        trig = [r for r in train if r["trig"]]
        peer = [r for r in train if not r["trig"]]
        p_t = (sum(r["within_2s"] for r in trig) / len(trig)) if trig else p_all
        p_p = (sum(r["within_2s"] for r in peer) / len(peer)) if peer else p_all
        bb = []
        bf = []
        for row in test:
            y = 1.0 if row["within_2s"] else 0.0
            p = p_t if row["trig"] else p_p
            bb.append((p_all - y) ** 2)
            bf.append((p - y) ** 2)
        pooled_base.extend(bb)
        pooled_full.extend(bf)
        date_base.append(sum(bb) / len(bb))
        date_full.append(sum(bf) / len(bf))
    print(
        "check Brier within 2s pooled "
        f"{sum(pooled_base)/len(pooled_base):.5f} -> {sum(pooled_full)/len(pooled_full):.5f}; "
        f"equal-date {sum(date_base)/len(date_base):.5f} -> {sum(date_full)/len(date_full):.5f}"
    )


if __name__ == "__main__":
    main()
