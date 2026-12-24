"""Frozen exploratory Map Task control for T-1288. See plan.md."""
import csv
import hashlib
import json
import math
import random
import re
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from statistics import mean, median
from xml.etree import ElementTree as ET
from zipfile import ZipFile

MAP_SHA = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
ROOT = "maptaskv2-2/Data/"
TICK = 10000
CAP = 30 * TICK
QUESTION = {"query_yn", "query_w", "check"}
REPLY = {"reply_y", "reply_n", "reply_w"}


@dataclass(frozen=True)
class Segment:
    start: int
    end: int
    speaker: str
    name: str
    label: str = ""
    abandoned: bool = False


def verify(path, digest):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise ValueError(f"{Path(path).name}: unexpected SHA-256")


def xml(archive, folder, name):
    return ET.fromstring(archive.read(f"{ROOT}{folder}/{name}.xml"))


def references(node, streams):
    for child in node:
        if child.tag != "{http://nite.sourceforge.net/}child":
            continue
        filename, expression = child.attrib["href"].split("#")
        match = re.fullmatch(r"id\(([^)]+)\)(?:\.\.id\(([^)]+)\))?", expression)
        if match is None:
            raise ValueError("unexpected stand-off reference")
        first, last = match.groups()
        rows, index = streams[filename]
        low, high = index[first], index[last or first]
        if high < low:
            raise ValueError("backward stand-off range")
        yield from rows[low:high+1]


def index(rows):
    rows = list(rows)
    return rows, {node.attrib["id"]: i for i, node in enumerate(rows)}


def clock(raw):
    value = Decimal(raw) * TICK
    if not value.is_finite() or value != value.to_integral_value():
        raise ValueError("invalid timed unit")
    return int(value)


def parse(archive, dialogue):
    unit_files = {}
    move_files = {}
    units = {}
    segments = []
    covered = set()
    moves = {}
    for speaker in ("g", "f"):
        prefix = f"{dialogue}.{speaker}"
        unit_files[prefix+".timed-units.xml"] = index(xml(archive, "timed-units", prefix+".timed-units"))
        move_files[prefix+".moves.xml"] = index(xml(archive, "moves", prefix+".moves"))
        for row in unit_files[prefix+".timed-units.xml"][0]:
            if row.tag != "tu":
                continue
            key = row.attrib["id"]
            start, end = clock(row.attrib["start"]), clock(row.attrib["end"])
            if end < start:
                raise ValueError("reversed timed unit")
            units[key] = Segment(start, end, speaker, "")
        for row in move_files[prefix+".moves.xml"][0]:
            name = row.attrib["id"]
            if row.tag == "move":
                moves[name] = row
            children = {x.attrib["id"] for x in references(row, unit_files) if x.tag == "tu"}
            if not children:
                continue
            covered.update(children)
            edges = [units[key] for key in children]
            segments.append(Segment(min(x.start for x in edges), max(x.end for x in edges), speaker,
                                    name if row.tag == "move" else "", row.get("label", ""),
                                    row.get("aban") == "true_aban"))
    segments.extend(unit for name, unit in units.items() if name not in covered)
    game_types = {}
    games = defaultdict(set)
    game_members = {}
    game_root = xml(archive, "games", dialogue+".games")
    for owner in game_root.iter("game"):
        key = owner.attrib["id"]
        game_types[key] = (owner.get("type"), owner.get("aban") == "true_aban")
        game_members[key] = {x.attrib["id"] for x in references(owner, move_files) if x.tag == "move"}
        for move in game_members[key]:
            games[move].add(key)
    transact = defaultdict(set)
    transaction_types = {}
    for owner in xml(archive, "transactions", dialogue+".transactions").iter("transaction"):
        key = owner.attrib["id"]
        transaction_types[key] = owner.get("type")
        for child in references(owner, move_files):
            if child.tag == "move":
                transact[child.attrib["id"]].add(key)
    return sorted(segments, key=lambda x: x.start), units.values(), moves, games, game_types, game_members, transact, transaction_types


def components(archive):
    people = {}
    graph = defaultdict(set)
    for row in xml(archive, "corpus-resources", "maptask-corpus"):
        sides = {child.attrib["role"]: child.attrib["href"] for child in row if child.get("role") in {"g", "f"}}
        giver, follower = sides["g"], sides["f"]
        graph[giver].add(follower)
        graph[follower].add(giver)
        people[row.attrib["id"]] = giver
    by_person = {}
    for root in sorted(graph):
        if root in by_person:
            continue
        todo = [root]
        while todo:
            person = todo.pop()
            if person in by_person:
                continue
            by_person[person] = root
            todo.extend(graph[person])
    return {dialogue: by_person[giver] for dialogue, giver in people.items()}


def matched(data, counts):
    segments, units, moves, games, game_types, members, transact, transaction_types = data
    starts = Counter(x.start for x in segments)
    move_starts = [x.start for x in segments if x.name]
    unit_starts, latest = [], []
    for word in sorted(units, key=lambda x: x.start):
        unit_starts.append(word.start)
        latest.append(max(word.end, latest[-1]) if latest else word.end)
    for a, b in zip(segments, segments[1:]):
        d = b.start - a.start
        if starts[a.start] != 1 or starts[b.start] != 1:
            counts["tied starts"] += 1
        elif not a.name or not b.name:
            counts["intervening unclassified speech"] += 1
        elif a.speaker == b.speaker:
            counts["same speaker"] += 1
        elif d > CAP:
            counts["beyond 30 s"] += 1
        elif a.label not in QUESTION or a.abandoned:
            counts["not eligible question"] += 1
        elif len(games[a.name]) != 1 or len(games[b.name]) != 1:
            counts["game membership"] += 1
        elif (len(transact[a.name]) != 1 or transact[a.name] != transact[b.name] or
              transaction_types[next(iter(transact[a.name]))] != "normal"):
            counts["transaction membership"] += 1
        else:
            game = next(iter(games[a.name]))
            if game_types[game] != (a.label, False) or sum(moves[x].get("label") in QUESTION for x in members[game]) != 1:
                counts["not sole game question"] += 1
                continue
            positive = game in games[b.name]
            if positive and (b.label not in REPLY or b.abandoned or
                             sum(moves[x].get("label") in REPLY for x in members[game]) != 1):
                counts["same game without unique answer"] += 1
                continue
            end_gap = b.start - a.end
            label = "answer" if positive else "cross-game"
            if end_gap <= 0:
                counts[(label+" overlap") if end_gap else (label+" touch")] += 1
                continue
            preceding_end = latest[bisect_left(unit_starts, b.start)-1]
            if preceding_end > a.end:
                counts[label+" speech in gap"] += 1
                continue
            counts[label+" eligible"] += 1
            duration = min((a.end - a.start)//TICK, 2)
            prior = bisect_left(move_starts, a.start) - bisect_left(move_starts, a.start-10*TICK)
            yield (a.speaker, a.label == "query_w", duration, prior >= 5, positive, d, end_gap, a.name, b.name)


def rank(values, q):
    return sorted(values)[math.ceil(q*len(values))-1]


def scores(cases, refinement=None):
    cells = defaultdict(lambda: [[], []])
    for component, dialogue, case in cases:
        direction, wh, duration, pace, positive, onset, end, _, _ = case
        extra = duration if refinement == "duration" else pace if refinement == "pace" else 0
        cells[component, dialogue, direction, wh, extra][positive].append((onset, end))
    dialogues = defaultdict(list)
    rows = []
    for key, (negative, positive) in sorted(cells.items()):
        if not negative or not positive:
            continue
        n1, n2 = map(mean, zip(*negative))
        p1, p2 = map(mean, zip(*positive))
        dialogues[key[:2]].append((math.log(n1/p1), math.log(n2/p2), n1/TICK, p1/TICK, n2/TICK, p2/TICK))
        rows.append((key[0], len(positive), len(negative)))
    groups = defaultdict(list)
    for key, results in sorted(dialogues.items()):
        groups[key[0]].append(tuple(map(mean, zip(*results))))
    values = [tuple(map(mean, zip(*group))) for group in groups.values()]
    if not values:
        return dict(answers=0, controls=0, cells=0, dialogues=0, quartets=0)
    deltas = [(v[0], v[1], v[1]-v[0]) for v in values]
    aggregate = tuple(map(mean, zip(*deltas)))
    rng = random.Random(20261223)
    boot = [tuple(map(mean, zip(*rng.choices(deltas, k=len(deltas))))) for _ in range(10000)]
    intervals = [(rank(v, .025), rank(v, .975)) for v in zip(*boot)]
    omissions = [tuple(map(mean, zip(*(deltas[:i]+deltas[i+1:])))) for i in range(len(deltas)) if len(deltas) > 1]
    answer = sum(x[1] for x in rows)
    control = sum(x[2] for x in rows)
    supported = answer >= 25 and control >= 25 and answer+control >= 100 and len(values) >= 8
    meaningful = [supported and interval[0] > math.log(1.10) and all(o[i] > 0 for o in omissions)
                  for i, interval in enumerate(intervals[:2])]
    end_only = meaningful[1] and intervals[0][1] < math.log(1.10) and intervals[2][0] > 0
    return dict(answers=answer, controls=control, cells=len(rows), dialogues=len(dialogues), quartets=len(values),
                gaps=tuple(map(mean, zip(*(v[2:] for v in values)))), effects=aggregate, intervals=intervals,
                grouped=deltas, omissions=omissions, end_only=end_only, meaningful=meaningful)


def bouts(moves):
    if not moves:
        return
    start = 0
    for i in range(1, len(moves)):
        if moves[i].start - moves[i-1].start > CAP:
            yield moves[start:i]
            start = i
    yield moves[start:]


def adjacent(rows, cap):
    tied = {t for t, n in Counter(row[0] for row in rows).items() if n > 1}
    for (start, end, speaker), (next_start, _, next_speaker) in zip(rows, rows[1:]):
        gap = next_start - start
        if gap <= cap and start not in tied and next_start not in tied:
            yield speaker == next_speaker, next_start > end, gap


def tally(pairs):
    n, total = [0]*4, [0]*4
    for group in pairs:
        for same, clear, gap in group:
            i = int(same)
            n[i] += 1
            total[i] += gap
            if clear:
                n[i+2] += 1
                total[i+2] += gap
    ratios = [float((total[i+1]/n[i+1])/(total[i]/n[i])) if n[i] and n[i+1] else None for i in (0, 2)]
    return ratios, n


def shuffle_summary(all_bouts):
    streams = []
    observed = []
    for bout in all_bouts:
        observed.append([(x.start, x.end, x.speaker) for x in bout])
        streams.append([])
        for side in ("g", "f"):
            moves = [x for x in bout if x.speaker == side]
            if moves:
                intervals = [b.start-a.start for a, b in zip(moves, moves[1:])]
                streams[-1].append((side, moves[0].start, [x.end-x.start for x in moves], intervals))
    rng = random.Random(1288)
    def mock():
        for bout in streams:
            rows = []
            for side, position, durations, intervals in bout:
                intervals = intervals.copy()
                rng.shuffle(intervals)
                rows.append((position, position+durations[0], side))
                for duration, delta in zip(durations[1:], intervals):
                    position += delta
                    rows.append((position, position+duration, side))
            yield adjacent(sorted(rows), CAP)
    simulation = [tally(mock())[0] for _ in range(2000)]
    return dict(observed=tally(adjacent(rows, CAP) for rows in observed),
                shuffled=[(len(v), median(v), rank(v, .025), rank(v, .975))
                          for v in ([x for x in col if x is not None] for col in zip(*simulation))])


def whale(path):
    rows = defaultdict(list)
    bad = 0
    with open(path, newline="") as stream:
        for row in csv.DictReader(stream):
            if not re.fullmatch(r"sw(?:106a|114a|119a|061b|078a|085a|090a)\d{3}(?:_\d+)?", row["REC"]):
                continue
            start, length = Decimal(row["TsTo"]), Decimal(row["Duration"])
            if not start.is_finite() or not length.is_finite() or length < 0 or not row["Whale"].strip():
                bad += 1
                continue
            rows[row["REC"]].append((start, start+length, row["Whale"]))
    return dict(ratios=tally(adjacent(sorted(group), 30) for group in rows.values()),
                invalid=bad, recordings=len(rows), marks=sum(map(len, rows.values())))


def main():
    map_path, whale_path = sys.argv[1:3]
    verify(map_path, MAP_SHA)
    verify(whale_path, S01_SHA)
    counts = Counter()
    cases, all_bouts, abandoned = [], [], []
    with ZipFile(map_path) as archive:
        index = components(archive)
        for dialogue in sorted(index):
            try:
                data = parse(archive, dialogue)
            except (KeyError, ValueError, ArithmeticError) as error:
                abandoned.append((dialogue, type(error).__name__, str(error)))
                continue
            all_bouts.extend(bouts([x for x in data[0] if x.name]))
            cases.extend((index[dialogue], dialogue, case) for case in matched(data, counts))
    if len(sys.argv) > 3:
        # Optional local audit. Do not redistribute locators or identifiers.
        Path(sys.argv[3]).write_text(json.dumps({"candidates": cases, "rejected_dialogues": abandoned}, indent=2), encoding="utf-8")
    result = dict(dialogues_rejected=len(abandoned), counts=dict(counts), main=scores(cases),
                  duration=scores(cases, "duration"), pace=scores(cases, "pace"),
                  human_context=shuffle_summary(all_bouts), whale_context=whale(whale_path))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
