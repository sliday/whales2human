"""T-2553. Score whether a non-wearer W01 cue forecasts a sooner wearer start.

Reads the pinned S19A retagged CSV. Uses only the standard library.
The plan is experiments/w01-focal-listener-plan.md.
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

HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
HEBREW = {"מרץ": "03", "אפר": "04", "אפריל": "04", "מאי": "05"}
PRIMARY = (
    "2014-04-16",
    "2014-04-24",
    "2014-04-29",
    "2015-03-02",
    "2015-03-19",
    "2015-03-26",
    "2015-03-31",
)
LATER = (
    "2015-04-01",
    "2015-04-07",
    "2015-04-10",
    "2016-04-12",
    "2016-04-24",
    "2016-05-12",
    "2016-05-13",
)
SEED = 20261224
SHUFFLES = 1000


def iso_date(raw):
    parts = raw.strip().split("-")
    if len(parts) != 3:
        raise ValueError(f"unreadable Date {raw!r}")
    day, month, year = parts
    month = HEBREW.get(month, month)
    if not month.isdigit():
        raise ValueError(f"unreadable Date {raw!r}")
    return f"{year}-{month.zfill(2)}-{day.zfill(2)}"


def opening_pace(gaps):
    q = gaps[:8]
    if len(q) < 8 or min(q) < 0.015 - 1e-8 or max(q[:2]) > 0.23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    pace = median(q[k + 1 : k + 7] if q[k] >= 0.1 - 1e-10 else q[:6])
    return pace if 0.030 <= pace <= 0.060 else None


def parse_gaps(raw, n):
    gaps = []
    for i in range(1, n):
        text = (raw.get(f"ICI{i}") or "").strip()
        if text == "":
            return None
        gaps.append(float(text))
    return gaps


def load_rows(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != HASH:
        raise ValueError(f"{path.name} differs from the S19A release in SOURCES.md")
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, raw in enumerate(csv.DictReader(stream), start=2):
            tag = raw["Tag"]
            if tag == "sw133b":
                continue
            n = int(float(raw["nClicks"]))
            gaps = parse_gaps(raw, n) if n <= 41 else None
            start = float(raw["TsTo"])
            end = None
            times = [start]
            if gaps is not None and all(g > 0 for g in gaps):
                for gap in gaps:
                    times.append(times[-1] + gap)
                end = times[-1]
            focal = (raw.get("Focal") or "").strip()
            rows.append(
                {
                    "line": line,
                    "tag": tag,
                    "date": iso_date(raw["Date"]),
                    "focal": focal,
                    "n": n,
                    "gaps": gaps,
                    "start": start,
                    "times": times,
                    "end": end,
                }
            )
    return rows


def disputed(call, others):
    if call["gaps"] is None:
        return False
    for other in others:
        if other["tag"] == call["tag"] or other["n"] != call["n"]:
            continue
        if other["gaps"] is None or len(other["gaps"]) != len(call["gaps"]):
            continue
        if max(abs(a - b) for a, b in zip(call["gaps"], other["gaps"])) <= 0.002:
            return True
    return False


def trigger_click(gaps):
    for i in range(7, len(gaps)):
        if gaps[i] >= 0.100:
            return i + 2
    return None


def opportunities(call):
    if call["gaps"] is None or call["n"] < 9:
        return []
    if any(g <= 0 for g in call["gaps"]):
        return []
    pace = opening_pace(call["gaps"])
    if pace is None or min(call["gaps"]) < 0.015 - 1e-8:
        return []
    trig = trigger_click(call["gaps"])
    out = []
    for click in range(9, call["n"] + 1):
        crossed = any(call["gaps"][i] >= 0.100 for i in range(7, click - 1))
        if trig is not None and click == trig:
            out.append((click, True, pace))
            break
        if not crossed:
            out.append((click, False, pace))
        else:
            break
    return out


def wearer_state(tag_rows, t0, caller_start):
    finished = [
        c
        for c in tag_rows
        if c["focal"] in ("1", "1.0") and c["end"] is not None and c["end"] <= t0 + 1e-12
    ]
    if not finished:
        return None, "no_wearer"
    finished.sort(key=lambda c: (c["end"], c["start"], c["line"]))
    last = finished[-1]
    recency = t0 - last["end"]
    if recency > 30 + 1e-12:
        return None, "inactive"
    if recency <= 0:
        return None, "recency"
    if len(finished) < 2:
        return None, "history"
    prev = finished[-2]
    isi = last["start"] - prev["start"]
    if isi <= 0 or isi > 30 + 1e-12:
        return None, "history"
    wearers = [c for c in tag_rows if c["focal"] in ("1", "1.0")]
    if any(
        c["end"] is not None and c["start"] <= t0 + 1e-12 and c["end"] > t0 + 1e-12
        for c in wearers
    ):
        return None, "active"
    if any(caller_start < c["start"] <= t0 + 1e-12 for c in wearers):
        return None, "already_calling"
    later = [c["start"] for c in wearers if t0 < c["start"] <= t0 + 10 + 1e-12]
    return {
        "recency": recency,
        "isi": isi,
        "next": min(later) if later else None,
    }, None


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
        if not test or not train:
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


def collect(path, dates, *, screen_wearers=False, bounds=None):
    rows = load_rows(path)
    wanted = set(dates)
    panel = [r for r in rows if r["date"] in wanted]
    by_date = defaultdict(list)
    by_tag = defaultdict(list)
    for row in panel:
        by_date[row["date"]].append(row)
    counts = defaultdict(int)
    for row in panel:
        if bounds is not None:
            on, off = bounds[row["tag"]]
            if not on <= row["start"] < off:
                continue
        # Post-review sensitivity only. Always compare against the complete day.
        if (screen_wearers and row["focal"] in ("1", "1.0")
                and disputed(row, by_date[row["date"]])):
            counts["disputed_wearer"] += 1
            continue
        by_tag[row["tag"]].append(row)
    scored = []
    unknown = []
    trigger_dates = defaultdict(int)
    for call in panel:
        if call["focal"] not in ("0", "0.0"):
            continue
        if disputed(call, by_date[call["date"]]):
            counts["disputed"] += 1
            continue
        ops = opportunities(call)
        if not ops:
            counts["ineligible"] += 1
            continue
        for click, is_trigger, pace in ops:
            kind = "trigger" if is_trigger else "peer"
            t0 = call["times"][click - 1]
            if bounds is not None:
                on, off = bounds[call["tag"]]
                if call["start"] < on or t0 + 10 >= off:
                    continue
            counts[f"{kind}_opp"] += 1
            elapsed = t0 - call["start"]
            recip, reason = wearer_state(by_tag[call["tag"]], t0, call["start"])
            if reason:
                counts[f"{kind}_{reason}"] += 1
                continue
            item = {
                "line": call["line"],
                "date": call["date"],
                "tag": call["tag"],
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
            item["target"] = (call["tag"], recip["next"])
            item["latency"] = latency
            item["y"] = math.log10(latency)
            item["within_2s"] = latency <= 2 + 1e-12
            item["before_end"] = recip["next"] < call["end"] - 1e-12
            scored.append(item)
            counts[f"{kind}_scored"] += 1
            if is_trigger:
                trigger_dates[call["date"]] += 1
    return scored, unknown, counts, trigger_dates


def brier_within_2s(scored):
    dates = sorted({r["date"] for r in scored})
    pooled_base = []
    pooled_full = []
    date_base = {}
    date_full = {}
    for held in dates:
        train = [r for r in scored if r["date"] != held]
        test = [r for r in scored if r["date"] == held]
        if not train or not test:
            continue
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
        "pooled_base": mean(pooled_base) if pooled_base else float("nan"),
        "pooled_full": mean(pooled_full) if pooled_full else float("nan"),
        "equal_base": mean(date_base.values()) if date_base else float("nan"),
        "equal_full": mean(date_full.values()) if date_full else float("nan"),
    }


def match_sets(scored):
    triggers = [r for r in scored if r["trigger"]]
    peers = [r for r in scored if not r["trigger"]]
    for trig in triggers:
        cand = []
        for peer in peers:
            if peer["date"] != trig["date"] or peer["click"] != trig["click"]:
                continue
            dt = abs(peer["elapsed"] - trig["elapsed"])
            dp = abs(peer["pace"] - trig["pace"])
            if dt <= 0.100 and dp <= 0.010:
                cand.append((dt + 4 * dp, peer))
        near = sorted(cand, key=lambda x: x[0])[:3]
        yield trig, [peer for _, peer in near]


def matched(scored, *, omit=None):
    diffs = defaultdict(list)
    unmatched = 0
    for trig, near in match_sets(scored):
        # Omit a start only AFTER selecting the original peers. No rematching.
        if trig["target"] == omit:
            continue
        ys = [p["y"] for p in near if p["target"] != omit]
        if not ys:
            unmatched += 1
            continue
        diffs[trig["date"]].append(mean(ys) - trig["y"])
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
        groups[row["date"], row["tag"]].append(i)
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


def ceil_two_thirds(n):
    return math.ceil(2 * n / 3)


def verdict(scored, dates, fit, match, shuf, drop):
    n_trig = sum(1 for r in scored if r["trigger"])
    dates_ok = sum(
        1 for d in dates if sum(1 for r in scored if r["trigger"] and r["date"] == d) >= 3
    )
    if n_trig < 24 or dates_ok < 3:
        return "evidence gap"
    scored_dates = len(fit["gains"])
    a = fit["mean_gain"] > 0 and fit["mean_gain"] > shuf["p95"]
    b = fit["pos_dates"] >= ceil_two_thirds(scored_dates)
    c = fit["neg_coefs"] >= ceil_two_thirds(len(fit["coefs"]))
    d = drop["mean_gain"] > 0 and drop["mean_gain"] > drop["p95"]
    e = match["equal_date"] > 0
    if fit["mean_gain"] <= 0 or shuf["p"] > 0.20:
        return "failed"
    if a and b and c and d and e:
        return "supported"
    return "inconclusive"


def print_panel(name, scored, unknown, counts, trigger_dates, dates, fit_rows=None):
    print(f"panel {name}")
    print(
        "opportunities: "
        f"trigger {counts['trigger_opp']} peer {counts['peer_opp']}; "
        f"disputed calls {counts['disputed']}; ineligible calls {counts['ineligible']}"
    )
    for kind in ("trigger", "peer"):
        print(
            f"{kind} abstain: "
            f"no_wearer {counts[f'{kind}_no_wearer']}, "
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
        return None
    use_dates = [d for d in dates if any(r["date"] == d for r in scored)]
    if fit_rows is None:
        fit = lodo(scored, dates)
    else:
        base = ols(fit_rows, False)
        full = ols(fit_rows, True)
        date_mae_base = {}
        date_mae_full = {}
        coefs = {}
        for held in use_dates:
            test = [r for r in scored if r["date"] == held]
            date_mae_base[held] = mae(base, test, False)
            date_mae_full[held] = mae(full, test, True)
            coefs[held] = full[-1]
        gains = {d: date_mae_base[d] - date_mae_full[d] for d in date_mae_base}
        fit = {
            "base": date_mae_base,
            "full": date_mae_full,
            "gains": gains,
            "mean_gain": mean(gains.values()) if gains else float("nan"),
            "coefs": coefs,
            "neg_coefs": sum(1 for v in coefs.values() if v < 0),
            "pos_dates": sum(1 for v in gains.values() if v > 0),
        }
    print("date MAE baseline / full / gain / trigger coef")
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
    return fit


def report(path):
    print(f"S19A {path.name}")
    scored, unknown, counts, trigger_dates = collect(path, PRIMARY)
    fit = print_panel("primary", scored, unknown, counts, trigger_dates, PRIMARY)
    if fit is None:
        later_scored, later_unknown, later_counts, later_trig = collect(path, LATER)
        print_panel("later", later_scored, later_unknown, later_counts, later_trig, LATER)
        return
    match = matched(scored)
    print(
        f"matched triggers {match['matched_triggers']} unmatched {match['unmatched']}; "
        f"equal-date peer-minus-trigger log latency {match['equal_date']:+.5f}"
    )
    for date, value in sorted(match["date_means"].items()):
        print(f"  matched {date}: {value:+.5f}")
    shuf = shuffle_gains(scored, PRIMARY, fit["mean_gain"])
    print(
        f"shuffle median {shuf['median']:+.5f} p95 {shuf['p95']:+.5f} "
        f"p {shuf['p']:.3f}"
    )
    remain = [r for r in scored if r["date"] != "2015-03-02"]
    drop_dates = [d for d in PRIMARY if d != "2015-03-02"]
    drop_fit = lodo(remain, drop_dates)
    drop_shuf = shuffle_gains(remain, drop_dates, drop_fit["mean_gain"])
    print(
        f"without 2015-03-02 equal-date gain {drop_fit['mean_gain']:+.5f}; "
        f"shuffle p95 {drop_shuf['p95']:+.5f} p {drop_shuf['p']:.3f}"
    )
    drop = {"mean_gain": drop_fit["mean_gain"], "p95": drop_shuf["p95"]}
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
    bound_fit = lodo(bound, PRIMARY)
    print(
        f"bound equal-date gain {bound_fit['mean_gain']:+.5f}; "
        f"positive dates {bound_fit['pos_dates']}/{len(bound_fit['gains'])}; "
        f"negative coefs {bound_fit['neg_coefs']}/{len(bound_fit['coefs'])}"
    )
    print("verdict:", verdict(scored, PRIMARY, fit, match, shuf, drop))
    later_scored, later_unknown, later_counts, later_trig = collect(path, LATER)
    n_later = later_counts["trigger_scored"]
    if n_later < 8:
        print(f"later scored triggers {n_later}: coverage only")
        print_panel(
            "later", later_scored, later_unknown, later_counts, later_trig, LATER
        )
        return
    print_panel(
        "later frozen development fit",
        later_scored,
        later_unknown,
        later_counts,
        later_trig,
        LATER,
        fit_rows=scored,
    )


def attachment_check(path):
    """Keep the complete day for the duplicate screen, then restrict usable times."""
    table = Path(__file__).with_name("behaviour-labels") / "deployments.csv"
    with table.open(encoding="utf-8-sig", newline="") as stream:
        bounds = {"sw" + r["tag"].split("_")[1]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
                  for r in csv.DictReader(stream)}
    on, original = bounds["sw106a"]
    for end in (original, 30625, 30720):
        bounds["sw106a"] = (on, end)
        for both in (False, True):
            rows, _, counts, _ = collect(path, PRIMARY, screen_wearers=both, bounds=bounds)
            fit = lodo(rows, PRIMARY)
            match = matched(rows)
            print(f"106a end {end}, both roles {both}: "
                  f"opportunities {counts['trigger_opp']}/{counts['peer_opp']}, "
                  f"scored {counts['trigger_scored']}/{counts['peer_scored']}, "
                  f"gain {fit['mean_gain']:+.5f}, "
                  f"matched triggers {match['matched_triggers']}, dates {len(match['date_means'])}, "
                  f"contrast {match['equal_date']:+.5f}")
            if end == original:
                for day in sorted(fit["gains"]):
                    nt = sum(r["trigger"] for r in rows if r["date"] == day)
                    nm = sum(t["date"] == day and bool(ps) for t, ps in match_sets(rows))
                    print(f"  {day}: triggers {nt}, matched {nm}, gain {fit['gains'][day]:+.5f}")


def review(path):
    """Reproduce post-score checks on the primary dates only."""
    scored, _, _, _ = collect(path, PRIMARY)
    triggers = {r["target"] for r in scored if r["trigger"]}
    peers = {r["target"] for r in scored if not r["trigger"]}
    print(f"distinct starts: triggers {len(triggers)}, peers {len(peers)}, "
          f"shared {len(triggers & peers)}")
    for row in scored:
        if row["trigger"] and row["tag"] == "sw106a":
            print(f"sw106a line {row['line']}: trigger {row['t0']:.4f}, "
                  f"next start {row['target'][1]:.4f} s")
    pairs = [(t["target"], p["target"]) for t, group in match_sets(scored) for p in group]
    starts = {s for pair in pairs for s in pair}
    print(f"matched pairs {len(pairs)}, distinct starts {len(starts)}, "
          f"same-start pairs {sum(t == p for t, p in pairs)}")
    for start in sorted(starts):
        result = matched(scored, omit=start)
        print(f"omit {start[0]} {start[1]:.4f}: triggers {result['matched_triggers']}, "
              f"dates {len(result['date_means'])}, contrast {result['equal_date']:+.5f}")
    strict, _, counts, _ = collect(path, PRIMARY, screen_wearers=True)
    fit = lodo(strict, PRIMARY)
    print(f"both roles: disputed wearer calls {counts['disputed_wearer']}, "
          f"scored {counts['trigger_scored']}/{counts['peer_scored']}, "
          f"equal-date gain {fit['mean_gain']:+.5f}")
    attachment_check(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--review", action="store_true", help="post-score checks on primary dates")
    args = parser.parse_args()
    if args.review:
        review(args.csv)
    else:
        report(args.csv)


if __name__ == "__main__":
    main()
