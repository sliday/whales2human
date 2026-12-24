"""Independently replay Map Task labels with DOM, rational clocks and IRLS."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from math import log
import os
from pathlib import Path
from statistics import mean
from xml.dom import minidom
from zipfile import ZipFile

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np


def children(node, tag=None):
    return [x for x in node.childNodes if x.nodeType == x.ELEMENT_NODE and (tag is None or x.localName == tag)]


def attrs(node, *names):
    return tuple(node.getAttribute(name) for name in names)


def decode_link(value):
    if "#" not in value:
        return "", []
    file, location = value.split("#", 1)
    pieces = location.split("..")
    if not 1 <= len(pieces) <= 2 or not all(p.startswith("id(") and p.endswith(")") for p in pieces):
        return file, []
    return file, [p[3:-1] for p in pieces]


def span(node, file, ordered, spoken):
    out = set()
    for child in children(node, "child"):
        filename, endpoints = decode_link(child.getAttribute("href"))
        if filename != file or not endpoints or not all(e in ordered for e in endpoints):
            return set()
        a, b = [ordered.index(e) for e in (endpoints[0], endpoints[-1])]
        if b < a:
            return set()
        out |= set(ordered[a:b + 1]) & spoken.keys()
    return out


def annotation(xml, dialog, role, offset, allowed):
    stem = f"{dialog}.{role}"
    file = stem + ".timed-units.xml"
    ordered, spoken, cover = [], {}, []
    for token in children(xml("timed-units/" + file)):
        key, start, stop = attrs(token, "id", "start", "end")
        ordered.append(key)
        if token.localName not in {"sil", "noi", "tu"}:
            continue
        lexical = token.localName == "tu" and any(
            ch.isalpha() for x in token.childNodes if x.nodeType == token.TEXT_NODE for ch in x.data
        )
        try:
            begin, end = F(start), F(stop)
            valid = 0 <= begin <= end
        except (ValueError, ZeroDivisionError):
            valid = False
        if not valid:
            if lexical:
                raise ValueError("Invalid lexical unit clock")
            continue
        if begin < end:
            bounds = (begin + offset, end + offset)
            cover.append(bounds)
            if lexical:
                spoken[key] = bounds
    references = []
    denial_spans = []
    for ref in children(xml(f"landmark-refs/{stem}.landmark-refs.xml")):
        if role == "f" and ref.localName == "landmark_denial":
            s = span(ref, file, ordered, spoken)
            if s:
                denial_spans.append(s)
        if ref.localName != "landmark_reference":
            continue
        link = [p for p in children(ref, "pointer") if p.getAttribute("role") == "landmark"]
        if len(link) != 1:
            continue
        target, ids = decode_link(link[0].getAttribute("href"))
        if target != "maptask-landmarks.xml" or len(ids) != 1 or ids[0] not in allowed:
            continue
        s = span(ref, file, ordered, spoken)
        if s:
            references.append((max(spoken[k][1] for k in s), min(spoken[k][0] for k in s), ids[0]))
    moves = []
    if role == "f":
        for move in children(xml(f"moves/{stem}.moves.xml"), "move"):
            members = span(move, file, ordered, spoken)
            if members:
                first = min(spoken[k][0] for k in members)
                moves.append((members, first, *attrs(move, "label", "aban", "meta"),
                              sum(bool(members & d) for d in denial_spans)))
    return spoken, sorted(cover), sorted(references), moves


def covers(segments, low, high):
    origin = edge = None
    for begin, end in segments:
        if edge is None or begin > edge + F(1, 10):
            origin, edge = begin, end
        else:
            edge = max(edge, end)
        if origin <= low and high <= edge:
            return True
    return False


def feature_history(speech, t):
    spoken = list(speech.values())
    endings = [e for _, e in spoken if t - 10 <= e <= t]
    return [
        (t - max(endings)) / 10 if endings else 1,
        *(F(min(20, sum(t - width < s <= t for s, _ in spoken)), 20) for width in (2, 10)),
    ]


def reconstruct(archive, offset):
    def xml(name):
        return minidom.parseString(archive.read("maptaskv2-2/Data/" + name)).documentElement

    maps = {}
    for node in children(xml("corpus-resources/maptask-landmarks.xml"), "map"):
        designs = {}
        for mark in children(node, "landmark"):
            ident, name, similarity, left, right = attrs(
                mark, "id", "name", "sim", "giver_map_appears", "follower_map_appears"
            )
            if name in {"start", "finish"}:
                continue
            if (similarity, left, right) == ("dif_f01", "1", "0"):
                designs[ident] = 1
            elif (similarity, left, right) == ("same", "1", "1"):
                designs[ident] = 0
        maps[node.getAttribute("id")] = designs
    vocabulary = next(
        {v.firstChild.data.strip() for v in children(a, "value")}
        for code in xml("maptask.xml").getElementsByTagName("code") if code.getAttribute("name") == "move"
        for a in children(code, "attribute") if a.getAttribute("name") == "label"
    )
    result = []
    dependencies = {}
    for conv in children(xml("corpus-resources/maptask-corpus.xml"), "conv"):
        dialogue, quad, map_id, eye = attrs(conv, "id", "quad", "map", "eyecontact")
        group = (int(quad) - 1) % 4 + 1
        for key in [map_id, *(p.getAttribute("href") for p in children(conv, "pointer"))]:
            old_group = dependencies.setdefault(key, group)
            assert old_group == group
        design = maps[map_id]
        gs, gc, gr, _ = annotation(xml, dialogue, "g", F(0), design)
        fs, fc, fr, fm = annotation(xml, dialogue, "f", offset, design)
        first = {}
        ties = Counter()
        for end, start, landmark in gr:
            first.setdefault(landmark, (end, start))
            ties[(landmark, end)] += 1
        clocks = defaultdict(list)
        for landmark, (end, start) in first.items():
            if end < 10 or ties[landmark, end] != 1 or any(s <= end < e for s, e in fs.values()):
                continue
            if any(l == landmark and e <= end for e, _, l in fr):
                continue
            clocks[end].append((start, landmark))
        previous = F(-100)
        for t, candidates in sorted(clocks.items()):
            if len(candidates) != 1 or t - previous < F(5, 2):
                continue
            previous = t
            start, landmark = candidates[0]
            hi = t + F(5, 2)
            if not covers(gc, t - 10, hi) or not covers(fc, t - 10, hi):
                continue
            eligible = [(s, key) for key, (s, _) in fs.items() if t < s <= hi]
            y = spoke = denial = 0
            if eligible:
                onset, key = min(eligible)
                memberships = [m for m in fm if key in m[0]]
                if sum(s == onset for s, _ in eligible) != 1 or len(memberships) != 1:
                    continue
                _, first_start, label, abandoned, meta, denial = memberships[0]
                if first_start != onset or label not in vocabulary or label == "uncodable":
                    continue
                if abandoned == "true_aban" or meta == "true_meta":
                    continue
                spoke = 1
                y = int(label in {"check", "query_yn", "query_w"})
            xs = [1, int(eye == "yes"), min(t, 600) / 600, min(t - start, 10) / 10]
            xs += feature_history(gs, t) + feature_history(fs, t)
            missing = design[landmark]
            xs.append(missing)
            result.append((group, dialogue, t, missing, y, spoke, denial, xs))
    return result


def irls(x, y, w):
    slopes = np.eye(x.shape[1]) * 0.1
    slopes[0, 0] = 0
    beta = np.zeros(x.shape[1])
    for _ in range(100):
        predicted_logit = x @ beta
        p = 1 / (1 + np.exp(-predicted_logit))
        variance = p * (1 - p)
        multiplier = np.sqrt(w * variance)
        corrected = predicted_logit + (y - p) / variance
        update = np.linalg.lstsq(
            np.vstack((multiplier[:, None] * x, slopes)),
            np.r_[multiplier * corrected, np.zeros(len(beta))], rcond=None
        )[0]
        if np.max(np.abs(beta - update)) < 1e-10:
            return update
        beta = update
    raise RuntimeError("IRLS did not converge")


def calculate(rows):
    by_class = {}
    paired = {}
    for g in range(1, 5):
        totals = []
        for missing in (0, 1):
            group_rows = [r for r in rows if r[0] == g and r[3] == missing]
            totals.append([len(group_rows), sum(r[5] for r in group_rows),
                           sum(r[4] for r in group_rows), sum(r[6] for r in group_rows)])
        by_class[g] = totals
        cells = defaultdict(lambda: ([], []))
        for group, dialogue, t, m, y, spoke, _, _ in rows:
            if g == group and spoke:
                cells[dialogue, t // 120][m].append(y)
        contrasts = defaultdict(list)
        for (dialogue, _), (shared, absent) in cells.items():
            if shared and absent:
                contrasts[dialogue].append(mean(absent) - mean(shared))
        paired[g] = mean(map(mean, contrasts.values())) if contrasts else None
    report = {"by_class": by_class, "matched": paired}
    if any(
        min(a[0], b[0], 20) < 20 or a[2] + b[2] < 5 or a[0] + b[0] - a[2] - b[2] < 5
        for a, b in by_class.values()
    ):
        return report
    losses = []
    groups = np.array([r[0] for r in rows])
    ds = np.array([r[7] for r in rows], dtype=float)
    y = np.array([r[4] for r in rows])
    for held in range(1, 5):
        fit = groups != held
        weight = 1 / (3 * np.bincount(groups)[groups[fit]])
        values = []
        for n in (3, ds.shape[1] - 1, ds.shape[1]):
            design = ds[:, :n]
            beta = irls(design[fit], y[fit], weight)
            p = 1 / (1 + np.exp(-(design[~fit] @ beta)))
            correct = np.where(y[~fit] == 1, p, 1 - p)
            values.append(float(-np.log(correct).mean() / log(2)))
        losses.append(values)
    report["losses"] = losses
    report["gains"] = [mean(r[k] - r[k + 1] for r in losses) for k in (0, 1)]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    if sha256(args.archive.read_bytes()).hexdigest() != "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416":
        raise SystemExit("Unexpected archive digest")
    with ZipFile(args.archive) as archive:
        for offset in (F(0), -F(1, 10), F(1, 10)):
            report = calculate(reconstruct(archive, offset))
            print(json.dumps({"shift": float(offset), **report}, sort_keys=True))


if __name__ == "__main__":
    main()
