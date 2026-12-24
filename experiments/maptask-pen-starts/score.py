"""Replay the frozen Map Task drawing forecast. All times are decimal seconds."""

import argparse
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import json
from math import ceil, floor, log1p
import os
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np


DIGEST = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
ROOT = "maptaskv2-2/Data/"
QUADS = ("q3", "q4", "q7", "q8")
DIRECTIONS = {"left", "right", "up", "down", "straight"}
HALF = Decimal("0.5")
RIDGE = 0.001
MODELS = ("baseline", "recent", "older")


def times(element):
    try:
        start = Decimal(element.get("start", ""))
        end = Decimal(element.get("end", ""))
    except InvalidOperation:
        return None
    if start.is_finite() and end.is_finite() and start <= end:
        return start, end
    return None


@dataclass(frozen=True)
class Speech:
    start: Decimal
    end: Decimal
    words: tuple
    directions: tuple


@dataclass(frozen=True)
class Dialogue:
    name: str
    eye: int
    pen: tuple
    giver: Speech
    follower: Speech


@dataclass(frozen=True)
class Row:
    name: str
    time: int
    target: int
    baseline: tuple
    current: int
    older: int


def parse_speech(xml, counts):
    bounds, words, directions = [], [], []
    for element in xml:
        tag = element.tag.rsplit("}", 1)[-1]
        if tag not in ("tu", "sil", "noi"):
            continue
        interval = times(element)
        if interval is not None and interval[0] >= 0:
            bounds.append(interval)
        if tag != "tu":
            continue
        token = re.sub(r"^[^A-Za-z']+|[^A-Za-z']+$", "", element.text or "")
        token = token.translate(str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"))
        if (
            interval is None or not 0 <= interval[0] < interval[1]
            or element.get("punc") == "true" or element.get("c") in (".", "CD")
            or re.fullmatch(r"[a-z]+(?:'[a-z]+)*", token) is None
        ):
            counts["unusable_tokens"] += 1
            continue
        words.append(interval[1])
        if token in DIRECTIONS:
            directions.append(interval[1])
    if not bounds:
        raise ValueError("empty timed-unit coverage")
    return Speech(
        min(start for start, _ in bounds), max(end for _, end in bounds),
        tuple(sorted(words)), tuple(sorted(directions)),
    )


def parse_pen(xml):
    raw = []
    for element in xml.findall("pen"):
        interval = times(element)
        links = [child.get("href", "") for child in element if child.get("role") == "type"]
        if interval is None or interval[0] == interval[1] or len(links) != 1:
            raise ValueError("invalid pen interval or state pointer")
        state = links[0].rsplit("#", 1)[-1]
        if "#" not in links[0] or state not in ("id(atype_draw)", "id(atype_nodraw)"):
            raise ValueError("invalid pen state")
        raw.append((*interval, state == "id(atype_draw)"))
    if not raw:
        raise ValueError("empty pen track")
    merged = []
    for start, end, drawing in sorted(raw):
        if merged and start != merged[-1][1]:
            raise ValueError("pen gap or overlap")
        if merged and drawing == merged[-1][2]:
            start = merged.pop()[0]
        merged.append((start, end, drawing))
    return tuple(merged)


def load(input_path):
    with input_path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != DIGEST:
        raise ValueError(f"unexpected ZIP SHA-256: {actual}")
    dialogues, exclusions, counts = [], Counter(), Counter()
    with ZipFile(input_path) as archive:
        def read(path):
            return ET.fromstring(archive.read(ROOT + path))

        corpus = read("corpus-resources/maptask-corpus.xml")
        metadata = {}
        for conv in corpus.findall("conv"):
            name = conv.get("id")
            metadata.setdefault(name, []).append(conv.get("eyecontact"))
        drawing = sorted(path.removeprefix(ROOT) for path in archive.namelist()
                         if path.startswith(ROOT + "drawing/") and path.endswith(".drawing.xml"))
        counts["drawing_files"] = len(drawing)
        for path in drawing:
            name = Path(path).name.removesuffix(".drawing.xml")
            try:
                eyes = metadata.get(name, [])
                if len(eyes) != 1 or eyes[0] not in ("yes", "no"):
                    raise ValueError("invalid or duplicate eye-contact metadata")
                pen = parse_pen(read(path))
                giver = parse_speech(read(f"timed-units/{name}.g.timed-units.xml"), counts)
                follower = parse_speech(read(f"timed-units/{name}.f.timed-units.xml"), counts)
            except KeyError:
                exclusions["missing timed-unit file"] += 1
                continue
            except (ValueError, ET.ParseError) as error:
                exclusions[str(error)] += 1
                continue
            dialogues.append(Dialogue(name, int(eyes[0] == "yes"), pen, giver, follower))
    return dialogues, dict(exclusions), dict(counts)


def count(marks, left, right):
    return bisect_right(marks, right) - bisect_right(marks, left)


def speech_features(speech, t):
    cols = [log1p(count(speech.words, t - width, t)) for width in (2, 5, 20)]
    cols.append(log1p(count(speech.words, t - 6, t - 4)))
    index = bisect_right(speech.words, t)
    cols.append(float(min(t - speech.words[index - 1], 20)) / 20 if index else 1.0)
    return cols


def features(pen, starts, onsets, completed, dialogue, t):
    active = bisect_right(starts, t) - 1
    elapsed = float(min(20, t - starts[active])) / 20
    recent = [log1p(count(onsets, t - span, t)) for span in (2, 5, 20)]
    completed_index = bisect_right(completed, (t, len(pen))) - 1
    has_duration = completed_index >= 0 and completed[completed_index][0] > t - 20
    duration = 0.0
    if has_duration:
        last = pen[completed[completed_index][1]]
        duration = float(min(last[1] - last[0], 5)) / 5
    fractions = []
    for width in (5, 20):
        first = max(0, bisect_right(starts, t - width) - 1)
        marked = sum(min(t, end) - max(t - width, start)
                     for start, end, drawing in pen[first:active + 1] if drawing)
        fractions.append(float(marked) / width)
    giver = speech_features(dialogue.giver, t)
    follower = speech_features(dialogue.follower, t)
    elapsed_task = log1p(t / 60)
    return (
        1.0, elapsed, *recent, duration, int(has_duration), *fractions, *giver, *follower,
        elapsed_task, elapsed_task**2, dialogue.eye, giver[0] * elapsed, giver[0] * follower[0],
    )


def pen_index(pen):
    return (
        tuple(start for start, _, _ in pen),
        tuple(start for start, _, drawing in pen[1:] if drawing),
        tuple((end, i) for i, (_, end, drawing) in enumerate(pen) if drawing and i),
    )


def opportunities(dialogue, shift=Decimal(0)):
    pen = tuple((start + shift, end + shift, drawing) for start, end, drawing in dialogue.pen)
    starts, onsets, completed = pen_index(pen)
    first = ceil(max(starts[0], dialogue.giver.start, dialogue.follower.start) + 20)
    last = floor(min(pen[-1][1] - 1, dialogue.giver.end, dialogue.follower.end))
    for t in range(first, last + 1):
        index = bisect_right(starts, t) - 1
        start, _, drawing = pen[index]
        if drawing or start > t - HALF:
            continue
        yield Row(
            dialogue.name, t, int(count(onsets, t, t + 1) > 0),
            features(pen, starts, onsets, completed, dialogue, t),
            int(count(dialogue.giver.directions, t - 2, t) > 0),
            int(count(dialogue.giver.directions, t - 6, t - 4) > 0),
        )


def prefix_check(dialogue, row):
    t = Decimal(row.time)
    pen = tuple((start, min(end, t), drawing) for start, end, drawing in dialogue.pen if start <= t)
    def crop(speech):
        return Speech(speech.start, t, tuple(end for end in speech.words if end <= t),
                      tuple(end for end in speech.directions if end <= t))
    prefix = Dialogue(dialogue.name, dialogue.eye, pen, crop(dialogue.giver), crop(dialogue.follower))
    observed = features(pen, *pen_index(pen), prefix, row.time)
    expected_lexical = (
        int(count(prefix.giver.directions, t - 2, t) > 0),
        int(count(prefix.giver.directions, t - 6, t - 4) > 0),
    )
    if observed != row.baseline or expected_lexical != (row.current, row.older):
        raise AssertionError("future data change a predictor")


def synthetic_checks():
    pen = tuple((Decimal(start), Decimal(end), drawing) for start, end, drawing in (
        ("0", "21.5", False), ("21.5", "24.5", True), ("24.5", "26", False),
        ("26", "26.7", True), ("26.7", "30", False),
    ))
    words = tuple(map(Decimal, ("20.0", "20.5", "21.0", "21.00001", "25.00001", "26.0")))
    speech = Speech(Decimal(0), Decimal(30), words, words)
    data = Dialogue("synthetic", 0, pen, speech, speech)
    rows = {row.time: row for row in opportunities(data)}
    assert (rows[21].target, rows[21].current, rows[25].target, rows[25].current) == (1, 1, 1, 0)
    assert 26 not in rows and 27 not in rows
    for row in rows.values():
        prefix_check(data, row)


def sigmoid(logit):
    return np.exp(-np.logaddexp(0, -logit))


def fit(design, target):
    beta = np.zeros(design.shape[1])
    n = len(target)
    ridge = np.full(len(beta), RIDGE)
    ridge[0] = 0
    penalty_matrix = np.diag(ridge)

    def objective(coef):
        logits = design @ coef
        return np.logaddexp(0, (1 - 2 * target) * logits).mean() + (ridge * coef**2).sum() / 2

    for _ in range(100):
        p = sigmoid(design @ beta)
        grad = design.T @ (p - target) / n + ridge * beta
        if np.max(np.abs(grad)) <= 1e-8:
            return beta
        curvature = p * (1 - p)
        hessian = design.T @ (design * curvature[:, None]) / n + penalty_matrix
        step = np.linalg.solve(hessian, grad)
        if not np.all(np.isfinite(step)):
            raise RuntimeError("nonfinite Newton step")
        old = objective(beta)
        for halving in range(41):
            trial = beta - step * (0.5 ** halving)
            if objective(trial) < old:
                beta = trial
                break
        else:
            raise RuntimeError("Newton step did not improve objective")
    raise RuntimeError("Newton iteration did not converge")


def matrix(rows):
    return np.asarray([(*row.baseline, row.current, row.older) for row in rows], dtype=float)


def evaluate(rows):
    values = matrix(rows)
    target = np.array([row.target for row in rows], dtype=float)
    names = np.array([row.name for row in rows])
    predictions = np.empty((len(rows), len(MODELS)))
    baseline = values[:, :-2]
    designs = (baseline, np.column_stack((baseline, values[:, -2])),
               np.column_stack((baseline, values[:, -1])))
    fold_rows = {quad: np.char.startswith(names, quad) for quad in QUADS}
    cue_slopes = {}
    for quad, held in fold_rows.items():
        cue_slopes[quad] = {}
        for i, (model, design) in enumerate(zip(MODELS, designs)):
            beta = fit(design[~held], target[~held])
            predictions[held, i] = design[held] @ beta
            if i:
                cue_slopes[quad][model] = float(beta[-1])
    loss = np.logaddexp(0, (1 - 2 * target[:, None]) * predictions) / np.log(2)
    return target, names, predictions, loss, fold_rows, cue_slopes


def summary(rows, values):
    target, names, logits, loss, fold_rows, cue_slopes = values
    recent = np.array([row.current for row in rows], dtype=bool)
    older = np.array([row.older for row in rows], dtype=bool)
    gains = loss[:, :1] - loss[:, 1:]

    def describe(mask):
        pos = target[mask] == 1
        this_recent = recent[mask]
        return {
            "rows": int(mask.sum()), "starts": int(pos.sum()),
            "cue_rows": int(this_recent.sum()), "cue_starts": int((this_recent & pos).sum()),
            "no_cue_rows": int((~this_recent).sum()), "no_cue_starts": int((~this_recent & pos).sum()),
            "older_rows": int(older[mask].sum()),
            "older_starts": int((older[mask] & pos).sum()),
            "cue_dialogues": len(set(names[mask][this_recent])),
            "loss": loss[mask].mean(axis=0).tolist(),
            "gains": gains[mask].mean(axis=0).tolist(),
            "missed": ((logits[mask] < 0) & pos[:, None]).sum(axis=0).tolist(),
            "false_alarms": ((logits[mask] >= 0) & (~pos)[:, None]).sum(axis=0).tolist(),
        }

    by_quad = {quad: describe(held) for quad, held in fold_rows.items()}
    largest = min(Counter(names).items(), key=lambda item: (-item[1], item[0]))[0]
    equal_quad = np.mean([v["gains"] for v in by_quad.values()], axis=0)
    omitted = np.mean([gains[held & (names != largest)].mean(axis=0) for held in fold_rows.values()], axis=0)
    support = all(v["starts"] >= 30 and v["rows"] - v["starts"] >= 30 and v["cue_rows"] >= 30
                  and v["cue_dialogues"] >= 5 for v in by_quad.values())
    pass_gate = (equal_quad[0] >= 0.01 and sum(v["gains"][0] > 0 for v in by_quad.values()) >= 3
                 and equal_quad[0] > equal_quad[1] and omitted[0] > 0)
    return {
        "by_quad": by_quad, "cue_slopes": cue_slopes, "rows": len(rows), "starts": int(target.sum()),
        "equal_quad_gains": equal_quad.tolist(), "without_largest_gains": omitted.tolist(),
        "largest_rows": int((names == largest).sum()),
        "verdict": ("inconclusive" if not support else "pass" if pass_gate else "did not pass"),
        "by_dialogue": [
            {"quad": name[:2], **describe(names == name)} for name in sorted(set(names))
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--misses", type=Path, help="optional private path for annotation-time misses")
    args = parser.parse_args()
    synthetic_checks()
    dialogues, exclusions, counts = load(args.input)
    output = {"counts": counts, "exclusions": exclusions, "models": MODELS, "replays": {}}
    for shift in map(Decimal, ("0", "-0.10", "+0.10")):
        rows = []
        for dialogue in dialogues:
            drows = list(opportunities(dialogue, shift))
            if shift == 0 and drows:
                prefix_check(dialogue, drows[0])
            rows.extend(drows)
        values = evaluate(rows)
        result = summary(rows, values)
        output["replays"][str(shift)] = result
        if shift == 0 and args.misses is not None:
            args.misses.write_text(
                "dialogue,time,model,target,probability\n" + "".join(
                    f"{row.name},{row.time},{model},{row.target},{sigmoid(logit):.12f}\n"
                    for row, logits in zip(rows, values[2]) for model, logit in zip(MODELS, logits)
                    if int(logit >= 0) != row.target
                ), encoding="utf-8", newline="\n",
            )
    if output["replays"]["0"]["verdict"] == "pass" and any(
        output["replays"][key]["equal_quad_gains"][0] <= 0 for key in ("-0.10", "0.10")
    ):
        output["replays"]["0"]["verdict"] = "pass, clock-sensitive"
    print(json.dumps(output, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
