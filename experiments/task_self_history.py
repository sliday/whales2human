"""Exploratory group-held-out self-history rival for T-1533 Map Task.

Only aggregate counts and fold losses are written. Source words and labels stay
in memory and are never printed or saved.
"""
import argparse
import csv
import hashlib
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

import numpy as np

SHA = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
PAUSE = 0.5
LONG = 30.0
K = 10


def parse_runs(raw):
    out = []
    for w in ET.fromstring(raw):
        if w.tag.rsplit("}", 1)[-1] not in ("w", "tu") or w.get("punc") == "true" or w.get("c") in (".", "CD"):
            continue
        try:
            start = float(w.get("starttime") or w.get("start"))
            end = float(w.get("endtime") or w.get("end"))
        except (TypeError, ValueError):
            continue
        word = re.sub(r"[^a-z']", "", (w.text or "").lower())
        if end < start or not word:
            continue
        if out and start - out[-1][1] < PAUSE:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end, word])
    return [(a, b, w) for a, b, w in out]


def load_groups(path):
    groups = defaultdict(lambda: defaultdict(dict))
    with zipfile.ZipFile(path) as zf:
        for member in sorted(zf.namelist()):
            parts = member.split("/")
            if len(parts) < 4 or parts[-2] != "timed-units" or not member.lower().endswith(".xml"):
                continue
            stem = parts[-1].rsplit(".", 1)[0]
            bits = stem.split(".")
            if len(bits) < 2:
                continue
            conv, speaker = bits[:2]
            runs = parse_runs(zf.read(member))
            if len(runs) >= 20:
                groups[conv[:4]][conv][speaker] = runs
    return {g: dict(ds) for g, ds in groups.items()}


def events_for_group(dialogues, labels):
    """Return encoded eligible events and counts, without retaining word strings."""
    out = []
    hist8 = old_a = 0
    for _, speakers in sorted(dialogues.items()):
        persons = sorted(speakers)
        if len(persons) != 2:
            continue
        for q, (b_name, a_name) in enumerate(((persons[0], persons[1]), (persons[1], persons[0]))):
            own, other = speakers[b_name], speakers[a_name]
            other_ends = np.asarray([r[1] for r in other], dtype=float)
            other_labels = [labels(r[2]) for r in other]
            own_labels = [labels(r[2]) for r in own]
            for k in range(1, len(own)):
                prev_end, target_start = own[k - 1][1], own[k][0]
                j = int(np.searchsorted(other_ends, target_start, side="left") - 1)
                if not (0 < target_start - prev_end <= LONG and j >= 0 and other_ends[j] > prev_end):
                    continue
                i0 = int(np.searchsorted(other_ends, prev_end, side="right"))
                old = other_labels[i0 - 1] if i0 else -1
                cue = other_labels[j]
                prev = [own_labels[k - lag] if k >= lag else -1 for lag in range(1, 9)]
                hist8 += int(k >= 8)
                old_a += int(i0 > 0)
                gap_own = np.log(target_start - prev_end + 0.05)
                gap_cue = np.log(target_start - other_ends[j] + 0.05)
                out.append((own_labels[k], prev, old, cue, (gap_own, gap_cue), q))
    return out, hist8, old_a


def onehot(idx):
    x = np.zeros(K, dtype=float)
    if idx >= 0:
        x[idx] = 1.0
    return x


def features(events, mode):
    rows = []
    for y, hist, old, cue, gaps, q in events:
        if mode == "short":
            cats = hist[:2]
        else:
            cats = hist
        parts = [onehot(i) for i in cats]
        parts += [onehot(old), np.asarray(gaps), onehot(q)]
        if mode == "cue":
            parts.append(onehot(cue))
        rows.append(np.concatenate(parts))
    return np.asarray(rows, dtype=float)


def loss(train_x, train_y, test_x, test_y):
    target = np.eye(K)[train_y]
    beta = np.linalg.solve(train_x.T @ train_x + np.eye(train_x.shape[1]), train_x.T @ target)
    pred = test_x @ beta
    return float(np.mean(np.mean((pred - np.eye(K)[test_y]) ** 2, axis=1)))


def signflip_p(values):
    total = 0
    n = len(values)
    observed = abs(float(np.mean(values)))
    for mask in range(1 << n):
        t = sum((v if (mask >> i) & 1 else -v) for i, v in enumerate(values)) / n
        total += abs(t) >= observed - 1e-15
    return total / (1 << n)


def summarize(path, folds, reps, seed):
    a = np.asarray(folds, dtype=float)
    dcue = a[:, 4] - a[:, 5]
    dself = a[:, 3] - a[:, 4]
    rng = np.random.default_rng(seed)
    draw = rng.integers(0, len(dcue), size=(reps, len(dcue)))
    boot = dcue[draw].mean(axis=1)
    lo, hi = np.quantile(boot, [0.025, 0.975])
    p = signflip_p(dcue)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("fold", "events", "history8_available", "older_A_available", "short_loss", "long_loss", "long_plus_cue_loss", "self_history_gain", "cue_gain"))
        for i, row in enumerate(folds):
            w.writerow((i, *row, row[3] - row[4], row[4] - row[5]))
    print("groups=16 events=%d" % int(a[:, 0].sum()))
    print("equal_group_short_loss=%.9f long_loss=%.9f long_plus_cue_loss=%.9f" % (a[:, 3].mean(), a[:, 4].mean(), a[:, 5].mean()))
    print("self_history_gain=%.9f cue_gain=%.9f signflip_p=%.9f bootstrap95=[%.9f,%.9f]" % (dself.mean(), dcue.mean(), p, lo, hi))
    print("criterion=%s" % ("cue increment survives" if dcue.mean() > 0 and p <= 0.05 and lo > 0 else "cue increment does not survive"))
    print("folds:")
    for i, row in enumerate(folds):
        print("%02d events=%d history8=%d older_A=%d short=%.9f long=%.9f plus=%.9f self_gain=%.9f cue_gain=%.9f" % (i, *row, row[3] - row[4], row[4] - row[5]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", required=True)
    ap.add_argument("--folds", type=int, default=16)
    ap.add_argument("--bootstrap", type=int, default=100000)
    ap.add_argument("--seed", type=int, default=1533084)
    ap.add_argument("--scores", default="experiments/task-self-history-fold-scores.csv")
    args = ap.parse_args()
    digest = hashlib.sha256(open(args.archive, "rb").read()).hexdigest()
    if digest != SHA:
        raise SystemExit("archive checksum mismatch")
    raw_groups = load_groups(args.archive)
    names = sorted(raw_groups)
    if len(names) != args.folds:
        raise SystemExit("expected exactly %d participant groups" % args.folds)
    folds = []
    for held in names:
        train_groups = [g for g in names if g != held]
        counts = Counter(r[2] for g in train_groups for d in raw_groups[g].values() for s in d.values() for r in s)
        top = sorted(counts, key=lambda w: (-counts[w], w))[:K - 1]
        mapping = {w: i for i, w in enumerate(top)}
        label = lambda w: mapping.get(w, K - 1)
        tr, _, _ = [], 0, 0
        te, hist8, olda = events_for_group(raw_groups[held], label)
        for g in train_groups:
            e, _, _ = events_for_group(raw_groups[g], label)
            tr.extend(e)
        if not tr or not te:
            raise SystemExit("empty train or held-out group")
        ty = np.asarray([x[0] for x in tr], dtype=int)
        ey = np.asarray([x[0] for x in te], dtype=int)
        short = loss(features(tr, "short"), ty, features(te, "short"), ey)
        long = loss(features(tr, "long"), ty, features(te, "long"), ey)
        plus = loss(features(tr, "cue"), ty, features(te, "cue"), ey)
        folds.append((len(te), hist8, olda, short, long, plus))
    # File column order is fold, events, history8, olderA, short, long, plus, gains.
    # Build summary rows in the compact internal order expected by summarize.
    compact = [(r[0], r[1], r[2], r[3], r[4], r[5]) for r in folds]
    # summarize writes event, history8, olderA, then three losses.
    summarize(args.scores, compact, args.bootstrap, args.seed)


if __name__ == "__main__":
    main()
