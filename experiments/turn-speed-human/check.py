"""Independent source recount for the T-1288 human control."""
import csv
import hashlib
import math
import random
import re
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean
from xml.dom.minidom import parseString
from zipfile import ZipFile

BASE = "maptaskv2-2/Data/"
QUERIES = ("query_yn", "query_w", "check")
ANSWERS = ("reply_y", "reply_n", "reply_w")


def tags(node):
    return [x for x in node.childNodes if x.nodeType == x.ELEMENT_NODE]


def ids(node):
    return node.getAttribute("id")


def contents(archive, name):
    return parseString(archive.read(BASE + name + ".xml")).documentElement


def unpack(parent, files):
    for child in tags(parent):
        if child.localName == "child":
            file, link = child.getAttribute("href").split("#")
            ends = re.findall(r"\(([^)]+)\)", link)
            names = files[file]
            low = names.index(ends[0])
            high = names.index(ends[-1])
            assert high >= low
            yield from names[low:high+1]


def collect(archive):
    # Independently link the paired participants by merging overlapping sets.
    cohorts = []
    conversations = {}
    for row in tags(contents(archive, "corpus-resources/maptask-corpus")):
        pair = {p.getAttribute("href") for p in tags(row) if p.getAttribute("role") in ("g", "f")}
        overlapping = [cohort for cohort in cohorts if cohort & pair]
        cohorts = [cohort for cohort in cohorts if cohort not in overlapping]
        cohorts.append(pair.union(*overlapping))
        conversations[ids(row)] = min(pair)
    labels = {person: min(cohort) for cohort in cohorts for person in cohort}
    assert len(cohorts) == 16 and all(len(c) == 4 for c in cohorts)
    return {dialogue: labels[person] for dialogue, person in conversations.items()}


def get_pairs(archive, dialogue):
    unit_orders, move_orders, speech, known = {}, {}, {}, {}
    spans = []
    covering = set()
    for stage in ("timed-units", "moves"):
        for speaker in ("f", "g"):
            name = f"{dialogue}.{speaker}.{stage}"
            elements = tags(contents(archive, f"{stage}/{name}"))
            if stage == "timed-units":
                unit_orders[name+".xml"] = [ids(x) for x in elements]
                for n in elements:
                    if n.tagName == "tu":
                        begin = Fraction(n.getAttribute("start"))
                        finish = Fraction(n.getAttribute("end"))
                        assert begin <= finish
                        speech[ids(n)] = (begin, finish, speaker)
            else:
                move_orders[name+".xml"] = [ids(x) for x in elements]
                for m in elements:
                    key = ids(m)
                    kind = m.getAttribute("label") if m.tagName == "move" else ""
                    abandoned = m.getAttribute("aban") == "true_aban"
                    if m.tagName == "move":
                        known[key] = (kind, abandoned)
                    child_ids = set(unpack(m, unit_orders)) & speech.keys()
                    if child_ids:
                        covering.update(child_ids)
                        span = [speech[x] for x in child_ids]
                        spans.append((min(x[0] for x in span), max(x[1] for x in span), speaker,
                                      key if m.tagName == "move" else None))
    spans.extend((*speech[key], None) for key in speech.keys() - covering)
    spans.sort(key=lambda m: m[0])
    collisions = {a[0] for a, b in zip(spans, spans[1:]) if a[0] == b[0]}
    game_data, game_index = {}, defaultdict(set)
    txn, txn_index = {}, defaultdict(set)
    for folder, name, index, data in (("games", "game", game_index, game_data),
                                      ("transactions", "transaction", txn_index, txn)):
        for element in contents(archive, f"{folder}/{dialogue}.{folder}").getElementsByTagName(name):
            children = set(unpack(element, move_orders)) & known.keys()
            key = ids(element)
            data[key] = (element.getAttribute("type"), element.getAttribute("aban"), children)
            for member in children:
                index[member].add(key)
    words = list(speech.values())
    for (a0, a1, speaker, a), (b0, _, other, b) in zip(spans, spans[1:]):
        if a is None or b is None or a0 in collisions or b0 in collisions:
            continue
        if speaker == other or b0-a0 > 30 or b0 <= a1:
            continue
        kind, abandoned = known[a]
        if kind not in QUERIES or abandoned or len(game_index[a]) != 1 or len(game_index[b]) != 1:
            continue
        if txn_index[a] != txn_index[b] or len(txn_index[a]) != 1 or txn[next(iter(txn_index[a]))][0] != "normal":
            continue
        owner = next(iter(game_index[a]))
        game_kind, abandoned_flag, members = game_data[owner]
        if game_kind != kind or abandoned_flag == "true_aban" or [x for x in members if known[x][0] in QUERIES] != [a]:
            continue
        positive = owner in game_index[b]
        if positive and (known[b][1] or [x for x in members if known[x][0] in ANSWERS] != [b]):
            continue
        if any(left < b0 and right > a1 for left, right, _ in words):
            continue
        yield (speaker, kind == "query_w"), positive, (b0-a0, b0-a1)


def recount(path):
    with ZipFile(path) as z:
        groups = collect(z)
        quartets = defaultdict(list)
        diagnostic = [0]*4
        for dialogue, group in sorted(groups.items()):
            cells = defaultdict(lambda: {True: [], False: []})
            for cell, positive, gaps in get_pairs(z, dialogue):
                cells[cell][positive].append(gaps)
                diagnostic[2+int(positive)] += 1
            dialogue_scores = []
            for _, classes in sorted(cells.items()):
                answer, control = classes[True], classes[False]
                if not (answer and control):
                    continue
                diagnostic[0] += len(answer)
                diagnostic[1] += len(control)
                on_control, end_control = map(mean, zip(*control))
                on_answer, end_answer = map(mean, zip(*answer))
                dialogue_scores.append((math.log(on_control/on_answer), math.log(end_control/end_answer),
                                        on_control, on_answer, end_control, end_answer))
            if dialogue_scores:
                quartets[group].append(tuple(map(mean, zip(*dialogue_scores))))
    levels = [tuple(map(mean, zip(*quartets[cohort]))) for cohort in sorted(quartets)]
    effects = [(a, e, e-a) for a, e, *_ in levels]
    means = tuple(map(float, map(mean, zip(*(level[2:] for level in levels)))))
    loo = [tuple(map(mean, zip(*(effects[:i]+effects[i+1:])))) for i in range(len(effects))]
    envelopes = [(min(col), max(col)) for col in zip(*loo)]
    draw = random.Random(20261223)
    distribution = [[0.0]*10000 for _ in range(3)]
    for i in range(10000):
        sample = [effects[int(draw.random()*len(effects))] for _ in effects]
        for j, column in enumerate(zip(*sample)):
            distribution[j][i] = mean(column)
    intervals = [(s[249], s[9749]) for s in map(sorted, distribution)]
    return diagnostic, len(effects), sum(map(len, quartets.values())), tuple(map(mean, zip(*effects))), intervals, means, envelopes


def whales(path):
    records = defaultdict(list)
    deployments = {"sw106a", "sw114a", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"}
    with open(path, newline="") as stream:
        for row in csv.DictReader(stream):
            rec = row["REC"]
            if rec[:6] not in deployments or not re.fullmatch(r"\d{3}(_\d+)?", rec[6:]):
                continue
            start, span = Fraction(row["TsTo"]), Fraction(row["Duration"])
            if row["Whale"].strip() and span >= 0:
                records[rec].append((start, span, row["Whale"]))
    pools = defaultdict(list)
    for group in records.values():
        ordered = sorted(group)
        start = [x[0] for x in ordered]
        for a, b in zip(ordered, ordered[1:]):
            lag = b[0]-a[0]
            if 0 < lag <= 30 and start.count(a[0]) == start.count(b[0]) == 1:
                pools[False, a[2] == b[2]].append(lag)
                if lag > a[1]:
                    pools[True, a[2] == b[2]].append(lag)
    return [(len(pools[x, False]), len(pools[x, True]), float(mean(pools[x, True])/mean(pools[x, False])))
            for x in (False, True)]


def main(map_path, s01_path):
    for path, expected in ((map_path, "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"),
                           (s01_path, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")):
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
            raise ValueError("Unexpected input SHA-256")
    diagnostic, cohorts, dialogues, effects, intervals, means, envelopes = recount(map_path)
    whale = whales(s01_path)
    assert (diagnostic, cohorts, dialogues) == ([558, 130, 144, 1642], 16, 71)
    assert tuple(round(x, 6) for x in effects) == (.141066, .369624, .228558)
    assert tuple(tuple(round(x, 6) for x in band) for band in intervals) == (
        (-.012652, .325105), (.024007, .722489), (-.121537, .515959))
    assert tuple(round(x, 6) for x in means) == (2.396346, 1.929445, .837731, .522502)
    assert tuple(tuple(round(x, 6) for x in band) for band in envelopes) == (
        (.075440, .169333), (.263453, .460633), (.185243, .355619))
    assert [(x, y, round(z, 6)) for x, y, z in whale] == [(1497, 826, 2.132603), (875, 826, 1.352008)]
    print("Matched answers / controls, eligible controls / answers:", diagnostic)
    print("Quartets / dialogues:", cohorts, dialogues)
    print("Onset, end and difference:", [round(value, 6) for value in effects])
    print("Quartet intervals:", [[round(value, 6) for value in row] for row in intervals])
    print("Class means, onset control / answer, end control / answer:", [round(value, 6) for value in means])
    print("Quartet omission ranges:", [[round(value, 6) for value in row] for row in envelopes])
    print("S01 all then clear, other / same / ratio:", whale)


if __name__ == "__main__":
    main(*sys.argv[1:])
