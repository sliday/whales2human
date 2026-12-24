"""T-463. Score whether a W01 closing cue forecasts another voice's next start.

Reads the pinned S01 dialogue CSV. Uses only the standard library.
The plan is experiments/w01-listener-start-plan.md.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = {
    "sw106a": "2014-04-16",
    "sw114b": "2014-04-24",
    "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090b": "2015-03-31",
}
DAY_TAGS = {
    "2014-04-16": ("sw106a", "sw106b"),
    "2014-04-24": ("sw114a", "sw114b"),
    "2014-04-29": ("sw119a", "sw119b"),
    "2015-03-02": ("sw061b",),
    "2015-03-19": ("sw078a", "sw078b", "sw078c"),
    "2015-03-26": ("sw085a",),
    "2015-03-31": ("sw090a", "sw090b"),
}
SEED = 20261221
SHUFFLES = 1000


def opening_pace(gaps):
    q = gaps[:8]
    if len(q) < 8 or min(q) < 0.015 - 1e-8 or max(q[:2]) > 0.23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    pace = median(q[k + 1 : k + 7] if q[k] >= 0.1 - 1e-10 else q[:6])
    return pace if 0.030 <= pace <= 0.060 else None


def load_rows(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != HASH:
        raise ValueError(f"{path.name} differs from the S01 release in SOURCES.md")
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, raw in enumerate(csv.DictReader(stream), start=2):
            tag = raw["REC"][:6]
            n = int(raw["nClicks"])
            gaps = [float(raw[f"ICI{i}"]) for i in range(1, n)]
            start = float(raw["TsTo"])
            times = [start]
            for gap in gaps:
                times.append(times[-1] + gap)
            rows.append(
                {
                    "line": line,
                    "rec": raw["REC"],
                    "tag": tag,
                    "role": raw["Whale"],
                    "n": n,
                    "gaps": gaps,
                    "start": start,
                    "times": times,
                    "end": times[-1],
                }
            )
    return rows


def disputed(call, others):
    for other in others:
        if other["n"] != call["n"] or other["tag"] == call["tag"]:
            continue
        if other["n"] < 2:
            continue
        if max(abs(a - b) for a, b in zip(call["gaps"], other["gaps"])) < 0.002:
            return True
    return False


def trigger_click(gaps):
    for i in range(7, len(gaps)):
        if gaps[i] >= 0.100:
            return i + 2  # click number
    return None


def opportunities(call):
    pace = opening_pace(call["gaps"])
    if call["n"] < 9 or pace is None or min(call["gaps"]) < 0.015 - 1e-8:
        return []
    trig = trigger_click(call["gaps"])
    last_click = call["n"]
    out = []
    for click in range(9, last_click + 1):
        crossed = any(call["gaps"][i] >= 0.100 for i in range(7, click - 1))
        if trig is not None and click == trig:
            out.append((click, True, pace))
            break
        if not crossed:
            out.append((click, False, pace))
        else:
            break
    return out


def solve(matrix, rhs):
    n = len(rhs)
    a = [row[:] + [rhs[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) < 1e-12:
            raise ValueError("singular design")
        a[col], a[pivot] = a[pivot], a[col]
        scale = a[col][col]
        for j in range(col, n + 1):
            a[col][j] /= scale
        for r in range(n):
            if r == col:
                continue
            factor = a[r][col]
            for j in range(col, n + 1):
                a[r][j] -= factor * a[col][j]
    return [a[i][n] for i in range(n)]


def ols(rows, use_trigger):
    p = 7 if use_trigger else 6
    xtx = [[0.0] * p for _ in range(p)]
    xty = [0.0] * p
    for row in rows:
        x = features(row, use_trigger)
        y = row["y"]
        for i in range(p):
            xty[i] += x[i] * y
            for j in range(p):
                xtx[i][j] += x[i] * x[j]
    return solve(xtx, xty)


def features(row, use_trigger):
    x = [
        1.0,
        row["log_recency"],
        row["log_isi"],
        row["log_elapsed"],
        float(row["click"]),
        row["pace"],
    ]
    if use_trigger:
        x.append(1.0 if row["trigger"] else 0.0)
    return x


def predict(coef, row, use_trigger):
    return sum(c * v for c, v in zip(coef, features(row, use_trigger)))


def mae(coef, rows, use_trigger):
    return mean(abs(row["y"] - predict(coef, row, use_trigger)) for row in rows)


def lodo(rows, dates):
    date_mae_base = {}
    date_mae_full = {}
    coefs = {}
    for held in dates:
        train = [r for r in rows if r["date"] != held]
        test = [r for r in rows if r["date"] == held]
        if not test:
            continue
        base = ols(train, False)
        full = ols(train, True)
        date_mae_base[held] = mae(base, test, False)
        date_mae_full[held] = mae(full, test, True)
        coefs[held] = full[-1]
    gains = {d: date_mae_base[d] - date_mae_full[d] for d in date_mae_base}
    return {
        "base": date_mae_base,
        "full": date_mae_full,
        "gains": gains,
        "mean_gain": mean(gains.values()) if gains else float("nan"),
        "coefs": coefs,
        "neg_coefs": sum(1 for v in coefs.values() if v < 0),
        "pos_dates": sum(1 for v in gains.values() if v > 0),
    }


def assign_recipient(call, t0, by_rec):
    others = defaultdict(list)
    for other in by_rec[call["rec"]]:
        if other["role"] != call["role"]:
            others[other["role"]].append(other)
    if not others:
        return None, "no_recipient"
    finished = {}
    for role, calls in others.items():
        done = [c for c in calls if c["end"] <= t0 + 1e-12]
        if done:
            finished[role] = done
    if not finished:
        return None, "no_recipient"
    role = max(finished, key=lambda r: max(c["end"] for c in finished[r]))
    done = sorted(finished[role], key=lambda c: (c["end"], c["start"], c["line"]))
    last = done[-1]
    recency = t0 - last["end"]
    if recency > 10 + 1e-12:
        return None, "inactive"
    if recency <= 0:
        return None, "recency"
    if len(done) < 2:
        return None, "history"
    prev = done[-2]
    isi = last["start"] - prev["start"]
    if isi <= 0 or isi > 30 + 1e-12:
        return None, "history"
    role_calls = others[role]
    if any(c["start"] <= t0 + 1e-12 and c["end"] > t0 + 1e-12 for c in role_calls):
        return None, "active"
    if any(call["start"] < c["start"] <= t0 + 1e-12 for c in role_calls):
        return None, "already_calling"
    later = [c["start"] for c in role_calls if t0 < c["start"] <= t0 + 10 + 1e-12]
    return {
        "role": role,
        "recency": recency,
        "isi": isi,
        "next": min(later) if later else None,
    }, None


def build(path):
    rows = load_rows(path)
    by_day_tag = defaultdict(list)
    for row in rows:
        day = None
        for date, tags in DAY_TAGS.items():
            if row["tag"] in tags:
                day = date
                break
        if day:
            by_day_tag[day, row["tag"]].append(row)
    primary = [r for r in rows if r["tag"] in DATES]
    by_rec = defaultdict(list)
    for row in primary:
        by_rec[row["rec"]].append(row)

    counts = defaultdict(int)
    scored = []
    unknown = []
    trigger_dates = defaultdict(int)
    for call in primary:
        date = DATES[call["tag"]]
        others = []
        for tag in DAY_TAGS[date]:
            others.extend(by_day_tag[date, tag])
        if disputed(call, others):
            counts["disputed"] += 1
            continue
        ops = opportunities(call)
        if not ops:
            counts["ineligible"] += 1
            continue
        for click, is_trigger, pace in ops:
            kind = "trigger" if is_trigger else "peer"
            counts[f"{kind}_opp"] += 1
            t0 = call["times"][click - 1]
            elapsed = t0 - call["start"]
            recip, reason = assign_recipient(call, t0, by_rec)
            if reason:
                counts[f"{kind}_{reason}"] += 1
                continue
            item = {
                "line": call["line"],
                "date": date,
                "tag": call["tag"],
                "rec": call["rec"],
                "role": call["role"],
                "recip": recip["role"],
                "click": click,
                "trigger": is_trigger,
                "pace": pace,
                "t0": t0,
                "elapsed": elapsed,
                "end": call["end"],
                "log_recency": math.log10(recip["recency"]),
                "log_isi": math.log10(recip["isi"]),
                "log_elapsed": math.log10(elapsed) if elapsed > 0 else None,
            }
            if item["log_elapsed"] is None:
                counts[f"{kind}_elapsed"] += 1
                continue
            if recip["next"] is None:
                counts[f"{kind}_unknown"] += 1
                unknown.append(item)
                continue
            latency = recip["next"] - t0
            item["latency"] = latency
            item["y"] = math.log10(latency)
            item["within_2s"] = latency <= 2 + 1e-12
            item["before_end"] = recip["next"] < call["end"] - 1e-12
            scored.append(item)
            counts[f"{kind}_scored"] += 1
            if is_trigger:
                trigger_dates[date] += 1
    return scored, unknown, counts, trigger_dates


def brier_within_2s(scored):
    """Secondary Brier score for a start within 2 s.

    Leave one scored date out. The baseline probability is the training-set
    share of starts within 2 s. The full probability is that share among
    triggers or among peers. This uses only the trigger flag, not the history
    features of the primary latency model. Report both a pooled mean over
    held-out rows and an equal average of the scored dates.
    """
    dates = sorted({r["date"] for r in scored})
    pooled_base = []
    pooled_full = []
    date_base = {}
    date_full = {}
    for held in dates:
        train = [r for r in scored if r["date"] != held]
        test = [r for r in scored if r["date"] == held]
        p_all = mean(r["within_2s"] for r in train)
        trig_train = [r for r in train if r["trigger"]]
        peer_train = [r for r in train if not r["trigger"]]
        p_t = mean(r["within_2s"] for r in trig_train) if trig_train else p_all
        p_p = mean(r["within_2s"] for r in peer_train) if peer_train else p_all
        base_err = []
        full_err = []
        for row in test:
            y = 1.0 if row["within_2s"] else 0.0
            p = p_t if row["trigger"] else p_p
            base_err.append((p_all - y) ** 2)
            full_err.append((p - y) ** 2)
        date_base[held] = mean(base_err)
        date_full[held] = mean(full_err)
        pooled_base.extend(base_err)
        pooled_full.extend(full_err)
    return {
        "pooled_base": mean(pooled_base),
        "pooled_full": mean(pooled_full),
        "equal_base": mean(date_base.values()),
        "equal_full": mean(date_full.values()),
    }


def matched(scored):
    triggers = [r for r in scored if r["trigger"]]
    peers = [r for r in scored if not r["trigger"]]
    diffs = defaultdict(list)
    unmatched = 0
    for trig in triggers:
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
        near = sorted(cand, key=lambda x: x[0])[:3]
        diffs[trig["date"]].append(mean(y for _, y in near) - trig["y"])
    date_means = {d: mean(v) for d, v in diffs.items()}
    return {
        "matched_triggers": sum(len(v) for v in diffs.values()),
        "unmatched": unmatched,
        "date_means": date_means,
        "equal_date": mean(date_means.values()) if date_means else float("nan"),
    }


def shuffle_gains(scored, dates, observed):
    rng = random.Random(SEED)
    groups = defaultdict(list)
    for i, row in enumerate(scored):
        groups[row["date"], row["rec"]].append(i)
    labels = [row["trigger"] for row in scored]
    gains = []
    extreme = 0
    for _ in range(SHUFFLES):
        perm = labels[:]
        for idxs in groups.values():
            vals = [perm[i] for i in idxs]
            rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                perm[i] = v
        fake = []
        for row, flag in zip(scored, perm):
            item = dict(row)
            item["trigger"] = flag
            fake.append(item)
        gain = lodo(fake, dates)["mean_gain"]
        gains.append(gain)
        if gain >= observed - 1e-15:
            extreme += 1
    gains.sort()
    p95 = gains[int(0.95 * SHUFFLES) - 1]
    return {"p95": p95, "p": extreme / SHUFFLES, "median": gains[SHUFFLES // 2]}


def verdict(scored, dates, fit, match, shuf, drop):
    n_trig = sum(1 for r in scored if r["trigger"])
    dates_ok = sum(1 for d in dates if sum(1 for r in scored if r["trigger"] and r["date"] == d) >= 3)
    if n_trig < 30 or dates_ok < 4:
        return "evidence gap"
    a = fit["mean_gain"] > 0 and fit["mean_gain"] > shuf["p95"]
    b = fit["pos_dates"] >= 5
    c = fit["neg_coefs"] >= 5
    d = drop["mean_gain"] > 0 and drop["mean_gain"] > drop["p95"]
    e = match["equal_date"] > 0
    if fit["mean_gain"] <= 0 or shuf["p"] > 0.20:
        return "failed"
    if a and b and c and d and e:
        return "supported"
    return "inconclusive"


def report(path):
    scored, unknown, counts, trigger_dates = build(path)
    dates = sorted(set(DATES.values()))
    print(f"S01 {path.name}")
    print(
        "opportunities: "
        f"trigger {counts['trigger_opp']} peer {counts['peer_opp']}; "
        f"disputed calls {counts['disputed']}; ineligible calls {counts['ineligible']}"
    )
    for kind in ("trigger", "peer"):
        print(
            f"{kind} abstain: "
            f"no_recipient {counts[f'{kind}_no_recipient']}, "
            f"inactive {counts[f'{kind}_inactive']}, "
            f"history {counts[f'{kind}_history']}, "
            f"already_calling {counts[f'{kind}_already_calling']}, "
            f"active {counts[f'{kind}_active']}, "
            f"unknown {counts[f'{kind}_unknown']}, "
            f"scored {counts[f'{kind}_scored']}"
        )
    print("scored triggers by date:", dict(sorted(trigger_dates.items())))
    if counts["trigger_scored"] < 1 or counts["peer_scored"] < 1:
        print("verdict: evidence gap")
        return
    fit = lodo(scored, dates)
    print("LODO date MAE baseline / full / gain / trigger coef")
    for date in dates:
        if date not in fit["gains"]:
            print(f"  {date}: no scored rows")
            continue
        print(
            f"  {date}: {fit['base'][date]:.5f} / {fit['full'][date]:.5f} / "
            f"{fit['gains'][date]:+.5f} / {fit['coefs'][date]:+.5f}"
        )
    print(
        f"equal-date gain {fit['mean_gain']:+.5f}; "
        f"positive dates {fit['pos_dates']}/{len(fit['gains'])} scored dates; "
        f"negative coefs {fit['neg_coefs']}/{len(fit['coefs'])}"
    )
    match = matched(scored)
    print(
        f"matched triggers {match['matched_triggers']} unmatched {match['unmatched']}; "
        f"equal-date peer-minus-trigger log latency {match['equal_date']:+.5f}"
    )
    for date, value in sorted(match["date_means"].items()):
        print(f"  matched {date}: {value:+.5f}")
    shuf = shuffle_gains(scored, dates, fit["mean_gain"])
    print(
        f"shuffle median {shuf['median']:+.5f} p95 {shuf['p95']:+.5f} "
        f"p {shuf['p']:.3f}"
    )
    remain = [r for r in scored if r["tag"] != "sw061b"]
    drop_dates = [d for d in dates if d != "2015-03-02"]
    drop_fit = lodo(remain, drop_dates)
    drop_shuf = shuffle_gains(remain, drop_dates, drop_fit["mean_gain"])
    print(
        f"without sw061b equal-date gain {drop_fit['mean_gain']:+.5f}; "
        f"shuffle p95 {drop_shuf['p95']:+.5f} p {drop_shuf['p']:.3f}"
    )
    drop = {"mean_gain": drop_fit["mean_gain"], "p95": drop_shuf["p95"]}
    # Secondary summaries.
    for kind, flag in (("trigger", True), ("peer", False)):
        rows = [r for r in scored if r["trigger"] is flag]
        if not rows:
            continue
        print(
            f"{kind} secondary: within 2s {sum(r['within_2s'] for r in rows)}/{len(rows)}; "
            f"before caller end {sum(r['before_end'] for r in rows)}/{len(rows)}; "
            f"median latency {median(r['latency'] for r in rows):.3f}s"
        )
    brier = brier_within_2s(scored)
    print(
        "secondary Brier within 2s, leave-one-date-out rate model: "
        f"pooled {brier['pooled_base']:.5f} -> {brier['pooled_full']:.5f}; "
        f"equal-date {brier['equal_base']:.5f} -> {brier['equal_full']:.5f}"
    )
    print(
        f"unknown triggers {counts['trigger_unknown']} peers {counts['peer_unknown']}; "
        f"bound uses L=10s only as a bound, not scored"
    )
    bound = list(scored)
    for row in unknown:
        item = dict(row)
        item["latency"] = 10.0
        item["y"] = math.log10(10.0)
        bound.append(item)
    bound_fit = lodo(bound, dates)
    print(
        f"bound equal-date gain {bound_fit['mean_gain']:+.5f}; "
        f"positive dates {bound_fit['pos_dates']}/{len(bound_fit['gains'])}; "
        f"negative coefs {bound_fit['neg_coefs']}/{len(bound_fit['coefs'])}"
    )
    print("verdict:", verdict(scored, dates, fit, match, shuf, drop))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    report(args.csv)


if __name__ == "__main__":
    main()
