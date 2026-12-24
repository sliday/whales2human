"""Replay the frozen S02 local-repertoire and predecessor-type forecasts."""
import csv
import argparse
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


EXPECTED = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
SEED = 180514
BOOTSTRAPS = 10_000
STREAM_FIELDS = ("date", "clan_name", "grpvar")


def load(path):
    path = Path(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise SystemExit(f"S02 v2 SHA-256 mismatch: {digest}")
    streams, labels = defaultdict(list), defaultdict(set)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            date = row["date"]
            clan = row["clan_name"]
            ctype = row["coda_type"]
            number = str(row["coda_number"])
            m = re.search(r"(\d+)$", number)
            if (len(date) != 10 or clan in ("", "#N/A") or
                    ctype in ("", "#N/A") or m is None):
                continue
            prefix, suffix = number[:m.start()], int(m.group(1))
            key = (date, clan, row["grpvar"], prefix)
            streams[key].append((suffix, ctype))
            labels[(date, clan)].add(ctype)
    sequences = []
    duplicate_streams = 0
    for key, rows in sorted(streams.items()):
        rows.sort(key=lambda x: x[0])
        suffixes = [x[0] for x in rows]
        if len(suffixes) != len(set(suffixes)):
            duplicate_streams += 1
            continue
        part = []
        for i, (suffix, ctype) in enumerate(rows):
            if i and suffix != rows[i - 1][0] + 1:
                if part:
                    sequences.append((key, part))
                part = []
            if not part or ctype != part[-1][1]:
                part.append((suffix, ctype))
        if part:
            sequences.append((key, part))
    return digest, sequences, labels, duplicate_streams, len(streams)


def examples(sequences):
    by_date = defaultdict(list)
    for key, seq in sequences:
        date, clan = key[:2]
        for i in range(10, len(seq)):
            by_date[date].append({
                "key": key, "clan": clan, "prefix": [x[1] for x in seq[i - 10:i]],
                "previous": seq[i - 1][1], "target": seq[i][1],
                "suffix": seq[i][0],
            })
    return by_date


def dist(counts, classes, alpha=1):
    den = sum(counts.get(c, 0) for c in classes) + alpha * len(classes)
    return {c: (counts.get(c, 0) + alpha) / den for c in classes}


def geometric(a, b, classes):
    raw = {c: math.sqrt(a[c] * b[c]) for c in classes}
    den = sum(raw.values())
    return {c: raw[c] / den for c in classes}


def score(source):
    digest, sequences, all_labels, duplicates, raw_streams = load(source)
    by_date = examples(sequences)
    date_streams = defaultdict(set)
    for key, _ in sequences:
        date_streams[key[0]].add(key)
    dates = sorted(by_date)
    rows, date_scores = [], {}
    for heldout in dates:
        train_by_clan = defaultdict(list)
        train_labels = defaultdict(set)
        for date, targets in by_date.items():
            if date == heldout:
                continue
            for e in targets:
                train_by_clan[e["clan"]].append(e)
        for (date, clan), types in all_labels.items():
            if date != heldout:
                train_labels[clan].update(types)
        local = defaultdict(list)
        for e in by_date[heldout]:
            clan, prefix, prev, target = e["clan"], e["prefix"], e["previous"], e["target"]
            vocab = sorted(train_labels[clan] | set(prefix))
            classes = vocab + ["\0OTHER"]
            actual = target if target in train_labels[clan] or target in prefix else "\0OTHER"
            pcounts = Counter(prefix)
            p0 = dist(pcounts, classes)
            qcounts = Counter((x["previous"], x["target"]) for x in train_by_clan[clan])
            q = dist(Counter({t: qcounts[(prev, t)] for t in classes}), classes)
            p1 = geometric(p0, q, classes)

            # The support-removed check compares a shared local mix against
            # predecessor-conditioned and predecessor-independent clan priors.
            support = [c for c in classes if c != prev]
            p0s0 = sum(p0[c] for c in support)
            p0s = {c: p0[c] / p0s0 for c in support}
            qs0 = sum(q[c] for c in support)
            qs = {c: q[c] / qs0 for c in support}
            gcounts = Counter(x["target"] for x in train_by_clan[clan])
            g = dist(gcounts, classes)
            gs0 = sum(g[c] for c in support)
            gs = {c: g[c] / gs0 for c in support}
            rtrans = geometric(p0s, qs, support)
            rclan = geometric(p0s, gs, support)
            score1 = math.log2(p1[actual] / p0[actual])
            score2 = math.log2(rtrans[actual] / rclan[actual])
            local[(heldout, e["key"])].append((score1, score2, p1, rtrans, actual, e))
        for (date, key), vals in local.items():
            rows.extend(vals)
    grouped = defaultdict(lambda: defaultdict(list))
    by_stream = defaultdict(list)
    for score1, score2, p1, rt, actual, e in rows:
        grouped[e["key"][0]][e["key"]].append((score1, score2))
        by_stream[e["key"]].append((score1, score2))
    for date in dates:
        vals = [x for key, scores in grouped[date].items()
                for x in [(sum(s[0] for s in scores) / len(scores),
                           sum(s[1] for s in scores) / len(scores))]]
        if vals:
            date_scores[date] = (sum(x[0] for x in vals) / len(vals),
                                 sum(x[1] for x in vals) / len(vals), len(vals),
                                 sum(len(grouped[date][k]) for k in grouped[date]))
    return digest, rows, date_scores, dates, sequences, duplicates, raw_streams


def interval(values):
    n = len(values)
    draws = np.random.default_rng(SEED).choice(np.asarray(values),
                                                size=(BOOTSTRAPS, n), replace=True).mean(axis=1)
    return [float(np.quantile(draws, .025)), float(np.quantile(draws, .975))]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", help="path to hash-checked S02 v2 CSV")
    parser.add_argument("--misses", type=Path, help="optional private destination for negative transition contributions")
    args = parser.parse_args()
    digest, rows, ds, all_dates, sequences, duplicates, raw_streams = score(args.source)
    if not ds:
        raise SystemExit("No scoreable transitions")
    ordered = sorted(ds)
    primary = [ds[d][0] for d in ordered]
    fair = [ds[d][1] for d in ordered]
    largest = max(ordered, key=lambda d: ds[d][3])
    clan_dates = defaultdict(set)
    clan_transitions = Counter()
    for _, _, _, _, _, e in rows:
        clan_dates[e["clan"]].add(e["key"][0])
        clan_transitions[e["clan"]] += 1
    result = {
        "sha256": digest, "eligible_stream_keys": raw_streams - duplicates,
        "continuous_sequence_runs": len(sequences), "raw_stream_keys": raw_streams,
        "duplicate_suffix_streams": duplicates, "scoreable_dates": len(ordered),
        "scoreable_transitions": len(rows), "scoreable_streams": sum(ds[d][2] for d in ordered),
        "primary_gain_bits": float(np.mean(primary)), "primary_ci95_bits": interval(primary),
        "primary_largest_date_omitted": largest,
        "primary_without_largest_date_bits": float(np.mean([ds[d][0] for d in ordered if d != largest])),
        "fair_gain_bits": float(np.mean(fair)), "fair_ci95_bits": interval(fair),
        "fair_largest_date_omitted": largest,
        "fair_without_largest_date_bits": float(np.mean([ds[d][1] for d in ordered if d != largest])),
        "primary_negative_transition_gains": sum(score1 < 0 for score1, *_ in rows),
        "fair_negative_transition_gains": sum(score2 < 0 for _, score2, *_ in rows),
        "scoreable_dates_by_clan": {c: len(clan_dates[c]) for c in sorted(clan_dates)},
        "scoreable_transitions_by_clan": dict(sorted(clan_transitions.items())),
        "bootstrap_seed": SEED, "bootstrap_draws": BOOTSTRAPS,
        "date_scores": [{"date": d, "primary_bits": ds[d][0], "fair_bits": ds[d][1],
                         "streams": ds[d][2], "transitions": ds[d][3]} for d in ordered],
    }
    out = Path("experiments/call-entropy-local/results")
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    with (out / "date_scores.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=("date", "primary_bits", "fair_bits", "streams", "transitions"), lineterminator="\n")
        w.writeheader(); w.writerows(result["date_scores"])
    if args.misses:
        args.misses.parent.mkdir(parents=True, exist_ok=True)
        with args.misses.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(("model", "date", "grpvar", "suffix", "target_type", "actual_class", "log_gain_bits"))
            for score1, score2, p1, rt, actual, e in rows:
                if score1 < 0:
                    w.writerow(("P1_vs_P0", e["key"][0], e["key"][2], e["suffix"], e["target"], actual, score1))
                if score2 < 0:
                    w.writerow(("Rtrans_vs_Rclan", e["key"][0], e["key"][2], e["suffix"], e["target"], actual, score2))
    print(json.dumps({k: v for k, v in result.items() if k != "date_scores"}, sort_keys=True))


if __name__ == "__main__":
    main()
