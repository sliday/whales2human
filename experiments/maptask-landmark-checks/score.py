"""Replay the registered Map Task listener-question forecasts."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from math import log, sqrt
import os
from pathlib import Path
import re
from statistics import mean, stdev
from xml.etree import ElementTree as ET
from zipfile import ZipFile

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np


PREFIX = "maptaskv2-2/Data/"
DIGEST = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
NS = "{http://nite.sourceforge.net/}"
LINK = re.compile(r"([^#]+)#id\(([^()]+)\)(?:\.\.id\(([^()]+)\))?")
D = Decimal
HORIZON = D("2.5")
GAP = D("0.10")
QUESTIONS = {"check", "query_yn", "query_w"}


@dataclass
class Stream:
    words: dict
    starts: list
    ends: list
    coverage: list
    references: dict
    moves: dict


@dataclass(frozen=True)
class Row:
    dialogue: str
    group: int
    time: Decimal
    landmark: str
    missing: int
    question: int
    spoken: int
    denials: int
    features: tuple


def read_xml(archive, filename):
    return ET.fromstring(archive.read(PREFIX + filename))


def decode_children(node, filename, word_positions, speech, counts):
    spans = node.findall(NS + "child")
    covered = set()
    if not spans:
        counts["invalid_child_links"] += 1
        return covered
    for child in spans:
        match = LINK.fullmatch(child.get("href", ""))
        if match and match[1] == filename:
            lo = word_positions.get(match[2])
            hi = word_positions.get(match[3] or match[2])
            if lo is not None and hi is not None and lo <= hi:
                covered.update(i for i in range(lo, hi + 1) if i in speech)
                continue
        counts["invalid_child_links"] += 1
        return set()
    if not covered:
        counts["child_spans_without_speech"] += 1
    return covered


def load_stream(archive, dialogue, role, shift, landmarks, counts):
    filename = f"{dialogue}.{role}.timed-units.xml"
    elements = list(read_xml(archive, f"timed-units/{filename}"))
    positions = {element.attrib["id"]: i for i, element in enumerate(elements)}
    if len(positions) != len(elements):
        raise ValueError("Duplicate timed-unit IDs")
    bounds = []
    speech = {}
    for index, element in enumerate(elements):
        if element.tag not in {"tu", "sil", "noi"}:
            continue
        lexical = element.tag == "tu" and any(c.isalpha() for c in element.text or "")
        try:
            start, end = (D(element.get(a, "")) for a in ("start", "end"))
            valid = start.is_finite() and end.is_finite() and 0 <= start <= end
        except InvalidOperation:
            valid = False
        if not valid:
            if lexical:
                raise ValueError("Invalid lexical unit bounds")
            counts["invalid_nonspeech_times"] += 1
            continue
        if start == end:
            if lexical:
                counts["zero_lexical_times"] += 1
            continue
        start, end = start + shift, end + shift
        bounds.append((start, end))
        if lexical:
            speech[index] = (start, end)
    coverage = []
    for start, end in sorted(bounds):
        if coverage and start <= coverage[-1][1] + GAP:
            coverage[-1] = (coverage[-1][0], max(end, coverage[-1][1]))
        else:
            coverage.append((start, end))
    references = defaultdict(list)
    denials = []
    for node in read_xml(archive, f"landmark-refs/{dialogue}.{role}.landmark-refs.xml"):
        if node.tag == "landmark_denial" and role == "f":
            indices = decode_children(node, filename, positions, speech, counts)
            if indices:
                denials.append(indices)
        if node.tag != "landmark_reference":
            continue
        links = [p for p in node.findall(NS + "pointer") if p.get("role") == "landmark"]
        match = LINK.fullmatch(links[0].get("href", "")) if len(links) == 1 else None
        if not match or match[1] != "maptask-landmarks.xml" or match[3] or match[2] not in landmarks:
            counts["unresolved_map_links"] += 1
            continue
        indices = decode_children(node, filename, positions, speech, counts)
        if indices:
            references[match[2]].append((
                min(speech[i][0] for i in indices), max(speech[i][1] for i in indices)
            ))
    moves = defaultdict(list)
    if role == "f":
        for move in read_xml(archive, f"moves/{dialogue}.f.moves.xml").iter("move"):
            indices = decode_children(move, filename, positions, speech, counts)
            if indices:
                onset = min(speech[i][0] for i in indices)
                flags = move.get("aban") == "true_aban" or move.get("meta") == "true_meta"
                label = move.get("label")
                corroboration = sum(bool(indices & span) for span in denials)
                for i in indices:
                    moves[i].append((onset, flags, label, corroboration))
    return Stream(speech, sorted((s, i) for i, (s, e) in speech.items()),
                  sorted(e for s, e in speech.values()), coverage, references, moves)


def issue_candidates(giver, follower, map_table, counts):
    candidates = defaultdict(list)
    for landmark, references in giver.references.items():
        attr = map_table[landmark]
        design = (attr["sim"], attr["giver_map_appears"], attr["follower_map_appears"])
        if attr["name"] in {"start", "finish"} or design not in {("same", "1", "1"), ("dif_f01", "1", "0")}:
            continue
        timed = [(e, s) for s, e in references]
        if not timed:
            continue
        (t, s), *later = sorted(timed)
        counts["candidate_ids"] += 1
        if later and later[0][0] == t:
            counts["within_id_tie"] += 1
        elif any(e <= t for _, e in follower.references.get(landmark, [])):
            counts["follower_already_referred"] += 1
        elif t < 10:
            counts["short_history"] += 1
        elif any(start <= t < end for start, end in follower.words.values()):
            counts["follower_already_speaking"] += 1
        else:
            candidates[t].append((landmark, t - s, int(design[0] == "dif_f01")))
    scheduled = []
    for t, cues in sorted(candidates.items()):
        if len(cues) != 1:
            counts["dialogue_ties"] += len(cues)
        elif scheduled and t - scheduled[-1][0] < HORIZON:
            counts["too_close"] += 1
        else:
            scheduled.append((t, *cues[0]))
    return scheduled


def prefix(stream, t):
    # The only fact retained about a word crossing t is that it has not ended.
    return replace(
        stream,
        words={i: (s, e if e <= t else D("Infinity"))
               for i, (s, e) in stream.words.items() if s <= t},
        starts=[pair for pair in stream.starts if pair[0] <= t],
        ends=[end for end in stream.ends if end <= t],
        references={key: [(s, e) for s, e in intervals if e <= t]
                    for key, intervals in stream.references.items()},
        moves={},
        coverage=[],
    )


def timing_features(eye, t, duration, streams, prefix_only=False):
    features = [eye, float(min(t, 600) / 600), float(min(duration, 10) / 10)]
    for stream in streams:
        if prefix_only:
            # Keep observed starts. A word crossing the issue has no observed end.
            starts = [s for s, _ in stream.starts if s <= t]
            ends = [e for e in stream.ends if e <= t]
            k = len(ends)
            counts = [sum(s > t - width for s in starts) for width in (2, 10)]
        else:
            k = bisect_right(stream.ends, t)
            ends = stream.ends
            limit = bisect_right(stream.starts, (t, float("inf")))
            counts = [limit - bisect_right(stream.starts, (t - width, float("inf"))) for width in (2, 10)]
        features.append(float(min(t - ends[k - 1], 10) / 10) if k else 1.0)
        features.extend(min(n, 20) / 20 for n in counts)
    return tuple(features)


def analyze(archive, shift):
    counts = Counter()
    rejected = []
    rows = []
    designs = {
        node.attrib["id"]: {entry.attrib["id"]: entry.attrib for entry in node}
        for node in read_xml(archive, "corpus-resources/maptask-landmarks.xml").iter("map")
    }
    speakers = {
        node.attrib["id"] for node in read_xml(archive, "corpus-resources/maptask-participants.xml").iter("speaker")
    }
    schema = read_xml(archive, "maptask.xml")
    vocabulary = {
        item.text.strip() for code in schema.iter("code") if code.get("name") == "move"
        for attribute in code if attribute.get("name") == "label" for item in attribute
    }
    assert QUESTIONS <= vocabulary
    groups, maps = defaultdict(set), defaultdict(set)
    corpus = read_xml(archive, "corpus-resources/maptask-corpus.xml")
    for dialogue in sorted(corpus.iter("conv"), key=lambda node: node.attrib["id"]):
        name, map_id = dialogue.attrib["id"], dialogue.attrib["map"]
        group = (int(dialogue.attrib["quad"]) - 1) % 4 + 1
        participants = {
            entry.attrib["role"]: LINK.fullmatch(entry.attrib["href"]) for entry in dialogue
        }
        if set(participants) != {"g", "f"} or any(
            not m or m[1] != "maptask-participants.xml" or m[2] not in speakers or m[3]
            for m in participants.values()
        ):
            raise ValueError("Unresolvable local role")
        groups[group].update(m[2] for m in participants.values())
        maps[group].add(map_id)
        map_table = designs[map_id]
        giver = load_stream(archive, name, "g", D(0), map_table, counts)
        follower = load_stream(archive, name, "f", shift, map_table, counts)
        eye = {"yes": 1, "no": 0}[dialogue.attrib["eyecontact"]]
        scheduled = issue_candidates(giver, follower, map_table, counts)
        for i, (t, landmark, duration, missing) in enumerate(scheduled):
            counts["issued"] += 1
            # Guard the schedule independently of coverage and outcome for every issue.
            past = (prefix(giver, t), prefix(follower, t))
            assert issue_candidates(*past, map_table, Counter()) == scheduled[: i + 1]
            features = timing_features(eye, t, duration, (giver, follower))
            assert timing_features(eye, t, duration, past, prefix_only=True) == features
            problem = None
            question = spoken = denial_count = 0
            if not all(any(lo <= t - 10 and t + HORIZON <= hi for lo, hi in stream.coverage)
                       for stream in (giver, follower)):
                problem = "coverage"
            else:
                lo = bisect_right(follower.starts, (t, float("inf")))
                hi = bisect_right(follower.starts, (t + HORIZON, float("inf")))
                if lo < hi:
                    onset, unit = follower.starts[lo]
                    matches = follower.moves.get(unit, [])
                    if lo + 1 < hi and follower.starts[lo + 1][0] == onset:
                        problem = "follower_onset_tie"
                    elif len(matches) != 1 or matches[0][0] != onset:
                        problem = "not_unique_move_start"
                    else:
                        _, flags, label, denial_count = matches[0]
                        if flags or label == "uncodable" or label not in vocabulary:
                            problem = "excluded_move"
                        else:
                            spoken, question = 1, int(label in QUESTIONS)
            if problem:
                counts[problem] += 1
                rejected.append((name, str(t), landmark, missing, problem))
            else:
                rows.append(Row(name, group, t, landmark, missing, question, spoken, denial_count, features))
    for lookup in (groups, maps):
        if set(lookup) != {1, 2, 3, 4} or sum(map(len, lookup.values())) != len(set.union(*lookup.values())):
            raise ValueError("Components share participants or maps")
    return rows, counts, rejected


def fit(x, y, weights):
    penalty = np.r_[0, np.repeat(0.01, x.shape[1] - 1)]
    beta = np.zeros(x.shape[1])
    for _ in range(100):
        z = x @ beta
        p = np.exp(-np.logaddexp(0, -z))
        gradient = x.T @ (weights * (p - y)) + penalty * beta
        if np.max(np.abs(gradient)) < 1e-12:
            return beta
        curvature = weights * p * (1 - p)
        hessian = x.T @ (curvature[:, None] * x) + np.diag(penalty)
        beta -= np.linalg.solve(hessian, gradient)
    raise RuntimeError("Newton fit did not converge")


def summarize(rows):
    strata = defaultdict(list)
    class_rates = Counter()
    support = Counter()
    for row in rows:
        class_rates[row.group, row.missing, "rows"] += 1
        class_rates[row.group, row.missing, "spoken"] += row.spoken
        class_rates[row.group, row.missing, "question"] += row.question
        class_rates[row.group, row.missing, "denials"] += row.denials
        support[row.group, row.question] += 1
        if row.spoken:
            strata[row.group, row.dialogue, row.time // 120, row.missing].append(row.question)
    dialogues = defaultdict(list)
    for (group, dialogue, phase, missing), questions in sorted(strata.items()):
        if missing and (group, dialogue, phase, 0) in strata:
            dialogues[group, dialogue].append(mean(questions) - mean(strata[group, dialogue, phase, 0]))
    matched = {}
    counts = {}
    by_class = {}
    for group in range(1, 5):
        bins = [effects for (g, _), effects in dialogues.items() if g == group]
        matched[group] = mean(map(mean, bins)) if bins else None
        counts[group] = [len(bins), sum(map(len, bins))]
        by_class[group] = [
            [class_rates[group, missing, k] for k in ("rows", "spoken", "question", "denials")]
            for missing in (0, 1)
        ]
    meets_floor = all(
        min(by_class[g][0][0], by_class[g][1][0]) >= 20 and min(support[g, 0], support[g, 1]) >= 5
        for g in range(1, 5)
    )
    return dict(by_class=by_class, matched=matched, matched_counts=counts, meets_floor=meets_floor)


def score(rows, metrics):
    if not metrics["meets_floor"]:
        return
    x = np.array([(1, *row.features, row.missing) for row in rows])
    y = np.array([row.question for row in rows])
    g = np.array([row.group for row in rows])
    folds = np.zeros((4, 3))
    predictions = np.empty((len(rows), 3))
    for held in range(1, 5):
        test = g == held
        train = ~test
        group_counts = np.bincount(g)
        weights = 1 / (3 * group_counts[g[train]])
        for col, size in enumerate((3, x.shape[1] - 1, x.shape[1])):
            model = x[:, :size]
            z = model[test] @ fit(model[train], y[train], weights)
            folds[held - 1, col] = np.mean(np.logaddexp(0, z) - y[test] * z) / log(2)
            predictions[test, col] = np.exp(-np.logaddexp(0, -z))
    metrics["losses"] = folds.tolist()
    for name, difference in (("cue", folds[:, 1] - folds[:, 2]), ("timing", folds[:, 0] - folds[:, 1])):
        m, se = mean(difference), stdev(map(float, difference)) / sqrt(4)
        metrics[name] = dict(gain=m, interval=[m - 3.182446 * se, m + 3.182446 * se],
                             omissions=[mean(np.delete(difference, i)) for i in range(4)])
    return predictions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--audit", type=Path, help="Optional private JSON with event-level errors and exclusions.")
    args = parser.parse_args()
    if sha256(args.archive.read_bytes()).hexdigest() != DIGEST:
        raise SystemExit("Unexpected Map Task archive digest")
    details = {}
    with ZipFile(args.archive) as archive:
        if not archive.read("maptaskv2-2/00LICENSE.txt").startswith(b"Attribution-ShareAlike 4.0 International"):
            raise SystemExit("Unexpected archive license")
        for offset in map(D, ("0", "-0.10", "+0.10")):
            rows, counts, rejected = analyze(archive, offset)
            metrics = summarize(rows)
            predicted = score(rows, metrics)
            print(json.dumps({"shift": str(offset), "audit": counts, **metrics}, sort_keys=True))
            if args.audit:
                errors = []
                if predicted is not None:
                    for row, probabilities in zip(rows, predicted):
                        wrong = [int(p >= 0.5) != row.question for p in probabilities]
                        if any(wrong):
                            errors.append((row.dialogue, str(row.time), row.landmark, row.question,
                                           probabilities.tolist(), wrong))
                details[str(offset)] = {"errors_at_half": errors, "rejected_after_issue": rejected}
    if args.audit:
        args.audit.write_bytes((json.dumps(details, indent=2) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
