"""Independent aggregate recount for task_self_history.py; never emits text."""
import argparse
from bisect import bisect_left, bisect_right
import csv
import hashlib
import itertools
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

import numpy as np

SHA = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"


def sequence_bounds(blob):
    """Independent timing-only scan; return no words or labels."""
    seq = []
    root = ET.fromstring(blob)
    for node in list(root):
        if node.tag.rsplit("}", 1)[-1] not in {"tu", "w"}:
            continue
        if node.attrib.get("punc") == "true" or node.attrib.get("c") in {".", "CD"}:
            continue
        try:
            left = float(node.attrib.get("starttime", node.attrib.get("start")))
            right = float(node.attrib.get("endtime", node.attrib.get("end")))
        except (TypeError, ValueError):
            continue
        if right < left or not re.search("[a-z]", (node.text or "").lower()):
            continue
        if seq and left - seq[-1][1] < 0.5:
            seq[-1][1] = max(seq[-1][1], right)
        else:
            seq.append([left, right])
    return seq


def recount_groups(path):
    groups = defaultdict(lambda: defaultdict(dict))
    with zipfile.ZipFile(path) as zf:
        members = (m for m in zf.namelist() if m.lower().endswith(".xml") and m.split("/")[-2:-1] == ["timed-units"])
        for member in members:
            stem = member.rsplit("/", 1)[-1].rsplit(".", 1)[0].split(".")
            if len(stem) < 2:
                continue
            conv, speaker = stem[:2]
            bounds = sequence_bounds(zf.read(member))
            if len(bounds) >= 20:
                groups[conv[:4]][conv][speaker] = bounds
    names = sorted(groups)
    rows = []
    for held in names:
        events = history8 = old_a = 0
        for _, speakers in groups[held].items():
            sides = sorted(speakers)
            if len(sides) != 2:
                continue
            for bname, aname in ((sides[0], sides[1]), (sides[1], sides[0])):
                own, other = speakers[bname], speakers[aname]
                ends = [r[1] for r in other]
                for i in range(1, len(own)):
                    previous, target = own[i - 1][1], own[i][0]
                    j = 0
                    while j < len(ends) and ends[j] < target:
                        j += 1
                    cue = j - 1
                    if not (0 < target - previous <= 30.0 and cue >= 0 and ends[cue] > previous):
                        continue
                    old_idx = 0
                    while old_idx < len(ends) and ends[old_idx] <= previous:
                        old_idx += 1
                    events += 1
                    history8 += int(i >= 8)
                    old_a += int(old_idx > 0)
        rows.append((events, history8, old_a))
    return names, rows, sum(len(ds) for ds in groups.values())


def labeled_runs(blob):
    """Separate source reader for the independent ridge refit."""
    chunks = []
    for x in ET.fromstring(blob):
        if x.tag.rsplit("}", 1)[-1] not in ("tu", "w") or x.get("punc") == "true" or x.get("c") in (".", "CD"):
            continue
        try:
            a = float(x.get("starttime") or x.get("start"))
            b = float(x.get("endtime") or x.get("end"))
        except (TypeError, ValueError):
            continue
        label = "".join(c for c in (x.text or "").lower() if c.isascii() and (c.isalpha() or c == "'"))
        if b < a or not label:
            continue
        if chunks and a - chunks[-1][1] < 0.5:
            chunks[-1][1] = max(chunks[-1][1], b)
        else:
            chunks.append([a, b, label])
    return [(x[0], x[1], x[2]) for x in chunks]


def labeled_group_data(path):
    groups = defaultdict(lambda: defaultdict(dict))
    with zipfile.ZipFile(path) as zf:
        for member in zf.namelist():
            if not member.lower().endswith(".xml") or member.split("/")[-2:-1] != ["timed-units"]:
                continue
            parts = member.rsplit("/", 1)[-1].rsplit(".", 1)[0].split(".")
            if len(parts) < 2:
                continue
            convo, speaker = parts[:2]
            seq = labeled_runs(zf.read(member))
            if len(seq) >= 20:
                groups[convo[:4]][convo][speaker] = seq
    return {g: dict(ds) for g, ds in groups.items()}


def refit_events(dialogues, category):
    rows = []
    for speakers in dialogues.values():
        sides = sorted(speakers)
        if len(sides) != 2:
            continue
        for q, (bside, aside) in enumerate(((sides[0], sides[1]), (sides[1], sides[0]))):
            own, other = speakers[bside], speakers[aside]
            ends = [r[1] for r in other]
            own_cat = [category(r[2]) for r in own]
            other_cat = [category(r[2]) for r in other]
            for k in range(1, len(own)):
                before, decision = own[k - 1][1], own[k][0]
                cue_index = bisect_left(ends, decision) - 1
                if decision - before <= 0 or decision - before > 30 or cue_index < 0 or ends[cue_index] <= before:
                    continue
                prior_a = bisect_right(ends, before) - 1
                self_history = [own_cat[k - lag] if k >= lag else -1 for lag in range(1, 9)]
                rows.append((own_cat[k], self_history, other_cat[prior_a] if prior_a >= 0 else -1,
                             other_cat[cue_index], np.log(decision - before + 0.05),
                             np.log(decision - ends[cue_index] + 0.05), q))
    return rows


def refit_matrix(rows, mode):
    history_n = 2 if mode == "short" else 8
    extra_cue = mode == "cue"
    width = history_n * 10 + 10 + 2 + 2 + (10 if extra_cue else 0)
    x = np.zeros((len(rows), width), dtype=float)
    y = np.empty(len(rows), dtype=int)
    for i, row in enumerate(rows):
        target, history, prior_a, cue, gap1, gap2, side = row
        y[i] = target
        for j, lab in enumerate(history[:history_n]):
            if lab >= 0:
                x[i, 10 * j + lab] = 1.0
        offset = history_n * 10
        if prior_a >= 0:
            x[i, offset + prior_a] = 1.0
        offset += 10
        x[i, offset:offset + 2] = (gap1, gap2)
        offset += 2
        x[i, offset + side] = 1.0
        offset += 2
        if extra_cue:
            x[i, offset + cue] = 1.0
    return x, y


def least_squares_ridge(train_x, train_y, test_x, test_y):
    # Augmented least squares is algebraically ridge(alpha=1), independent of
    # the primary program's normal-equation solve.
    penalty = np.eye(train_x.shape[1])
    design = np.vstack((train_x, penalty))
    targets = np.vstack((np.eye(10)[train_y], np.zeros((train_x.shape[1], 10))))
    coefficients, _, _, _ = np.linalg.lstsq(design, targets, rcond=None)
    prediction = test_x @ coefficients
    return float(np.mean(np.mean((prediction - np.eye(10)[test_y]) ** 2, axis=1)))


def independent_refit(path):
    groups = labeled_group_data(path)
    names = sorted(groups)
    results = []
    for held in names:
        train_names = [g for g in names if g != held]
        counts = Counter(r[2] for g in train_names for d in groups[g].values() for s in d.values() for r in s)
        vocabulary = sorted(counts, key=lambda word: (-counts[word], word))[:9]
        ids = {word: i for i, word in enumerate(vocabulary)}
        to_category = lambda word: ids.get(word, 9)
        train = [row for g in train_names for row in refit_events(groups[g], to_category)]
        test = refit_events(groups[held], to_category)
        losses = []
        ty = np.asarray([r[0] for r in train], dtype=int)
        ey = np.asarray([r[0] for r in test], dtype=int)
        for mode in ("short", "long", "cue"):
            tx, _ = refit_matrix(train, mode)
            vx, _ = refit_matrix(test, mode)
            losses.append(least_squares_ridge(tx, ty, vx, ey))
        results.append((len(test), *losses))
    return names, results


def exact_signflip(values):
    observed = abs(sum(values) / len(values))
    hit = 0
    for signs in itertools.product((-1.0, 1.0), repeat=len(values)):
        statistic = abs(sum(s * v for s, v in zip(signs, values)) / len(values))
        if statistic >= observed - 1e-15:
            hit += 1
    return hit / (2 ** len(values))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scores", required=True)
    ap.add_argument("--archive", required=True)
    ap.add_argument("--bootstrap", type=int, default=100000)
    ap.add_argument("--seed", type=int, default=1533084)
    args = ap.parse_args()
    if hashlib.sha256(open(args.archive, "rb").read()).hexdigest() != SHA:
        raise SystemExit("archive checksum mismatch")
    names, recount, dialogue_count = recount_groups(args.archive)
    with open(args.scores, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if len(names) != 16 or len(rows) != 16 or dialogue_count != 128:
        raise SystemExit("expected 16 distinct participant groups and score folds")
    event_counts, h8_counts, old_counts = [], [], []
    losses = [[], [], []]
    for i, (raw, checked) in enumerate(zip(rows, recount)):
        if int(raw["fold"]) != i:
            raise SystemExit("fold index mismatch")
        got = tuple(int(raw[k]) for k in ("events", "history8_available", "older_A_available"))
        if got != checked:
            raise SystemExit("independent event/feature availability recount mismatch")
        event_counts.append(got[0]); h8_counts.append(got[1]); old_counts.append(got[2])
        losses[0].append(float(raw["short_loss"]))
        losses[1].append(float(raw["long_loss"]))
        losses[2].append(float(raw["long_plus_cue_loss"]))
    refit_names, refits = independent_refit(args.archive)
    if refit_names != names:
        raise SystemExit("independent ridge refit group order mismatch")
    max_loss_diff = 0.0
    for raw, (events, *fitlosses) in zip(rows, refits):
        if events != int(raw["events"]):
            raise SystemExit("independent ridge refit opportunity mismatch")
        for key, value in zip(("short_loss", "long_loss", "long_plus_cue_loss"), fitlosses):
            max_loss_diff = max(max_loss_diff, abs(value - float(raw[key])))
    if max_loss_diff > 1e-10:
        raise SystemExit("independent ridge refit differs from primary losses")
    gain_self = np.asarray(losses[0]) - np.asarray(losses[1])
    gain_cue = np.asarray(losses[1]) - np.asarray(losses[2])
    p = exact_signflip(gain_cue.tolist())
    rng = np.random.default_rng(args.seed)
    draws = rng.integers(0, 16, size=(args.bootstrap, 16))
    boot = gain_cue[draws].mean(axis=1)
    lo, hi = np.quantile(boot, [0.025, 0.975])
    print("independent_groups=%d dialogues=%d events=%d history8_available=%d older_A_available=%d" % (len(names), dialogue_count, sum(event_counts), sum(h8_counts), sum(old_counts)))
    print("short_loss=%.9f long_loss=%.9f plus_cue_loss=%.9f" % (np.mean(losses[0]), np.mean(losses[1]), np.mean(losses[2])))
    print("self_history_gain=%.9f cue_gain=%.9f exact_signflip_p=%.9f bootstrap95=[%.9f,%.9f]" % (gain_self.mean(), gain_cue.mean(), p, lo, hi))
    print("fold_cue_gains=" + ",".join("%.9f" % x for x in gain_cue))
    print("independent_augmented_lstsq_max_fold_loss_difference=%.3g" % max_loss_diff)


if __name__ == "__main__":
    main()
