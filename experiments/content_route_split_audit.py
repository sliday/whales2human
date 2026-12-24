"""Aggregate-only audit of route/group and cue-vocabulary overlap in S1533M."""

import argparse
import hashlib
import itertools
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict


SHA256 = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
ROOT = "maptaskv2-2/Data/"


def members(z, folder):
    return [n for n in z.namelist() if n.startswith(ROOT + folder + "/") and n.endswith(".xml")]


def group_key(filename):
    return os.path.basename(filename).split(".")[0][:4]


def dialogue_key(filename):
    return os.path.basename(filename).split(".")[0]


def map_ids_in(z, filename):
    found = set()
    for el in ET.fromstring(z.read(filename)).iter():
        if el.tag.split("}")[-1] == "pointer":
            match = re.search(r"id\((m\d+)_", el.get("href", ""))
            if match:
                found.add(match.group(1))
    return found


def timed_words(z, filename):
    rows = []
    for el in ET.fromstring(z.read(filename)).iter():
        if el.tag.split("}")[-1] not in ("w", "tu"):
            continue
        if el.get("punc") == "true" or el.get("c") in (".", "CD"):
            continue
        try:
            start = float(el.get("starttime") or el.get("start"))
            end = float(el.get("endtime") or el.get("end"))
        except (TypeError, ValueError):
            continue
        word = re.sub(r"[^a-z']", "", (el.text or "").lower())
        if end >= start and word:
            rows.append((start, end, word))
    return sorted(rows)


def runs(words):
    out = []
    for start, end, word in words:
        if out and start - out[-1][1] < 0.5:
            out[-1] = (out[-1][0], max(out[-1][1], end), out[-1][2])
        else:
            out.append((start, end, word))
    return out


def components(graph):
    pending = set(graph)
    result = []
    while pending:
        seed = min(pending)
        seen, stack = set(), [seed]
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            stack.extend(graph[node] - seen)
        pending -= seen
        result.append(seen)
    return sorted(result, key=lambda part: tuple(sorted(part)))


def summarize(name, side_a, side_b, dialogue_by_group, maps_by_group, landmarks_by_map,
              words_by_group, cues_by_group, vocabulary_dialogues, landmark_names_by_map, landmark_terms):
    def gather(groups, mapping):
        return set().union(*(mapping[g] for g in groups)) if groups else set()

    maps_a, maps_b = gather(side_a, maps_by_group), gather(side_b, maps_by_group)
    lands_a = gather(maps_a, landmarks_by_map)
    lands_b = gather(maps_b, landmarks_by_map)
    words_a, words_b = gather(side_a, words_by_group), gather(side_b, words_by_group)
    cues_a, cues_b = gather(side_a, cues_by_group), gather(side_b, cues_by_group)
    dialogues_a = sum(dialogue_by_group[g] for g in side_a)
    dialogues_b = sum(dialogue_by_group[g] for g in side_b)
    vocabulary_a = len(gather(side_a, vocabulary_dialogues))
    vocabulary_b = len(gather(side_b, vocabulary_dialogues))

    def overlap(a, b):
        return len(a & b), len(a | b), (len(a & b) / len(a | b)) if a | b else 0.0

    word_i, word_u, word_j = overlap(words_a, words_b)
    cue_i, cue_u, cue_j = overlap(cues_a, cues_b)
    print(f"{name}: groups={len(side_a)}/{len(side_b)} dialogues={dialogues_a}/{dialogues_b} "
          f"vocabulary_dialogues={vocabulary_a}/{vocabulary_b} "
          f"maps={len(maps_a)}/{len(maps_b)} map_intersection={len(maps_a & maps_b)} "
          f"landmarks={len(lands_a)}/{len(lands_b)} landmark_intersection={len(lands_a & lands_b)}")
    print(f"  transcript_types={len(words_a)}/{len(words_b)} shared={word_i} union={word_u} jaccard={word_j:.6f}")
    print(f"  cue_types={len(cues_a)}/{len(cues_b)} shared={cue_i} union={cue_u} jaccard={cue_j:.6f}")
    names_a, names_b = gather(maps_a, landmark_names_by_map), gather(maps_b, landmark_names_by_map)
    filtered_i, filtered_u, _ = overlap(cues_a - landmark_terms, cues_b - landmark_terms)
    print(f"  post_score landmark_names_shared={len(names_a & names_b)} "
          f"cue_types_without_landmark_terms_shared={filtered_i} union={filtered_u}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", required=True)
    args = parser.parse_args()
    raw = open(args.archive, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise SystemExit("archive SHA-256 mismatch")
    with zipfile.ZipFile(args.archive) as z:
        landmark_files = members(z, "landmark-refs")
        timed_files = members(z, "timed-units")
        maps_by_group = defaultdict(set)
        map_groups = defaultdict(set)
        for filename in landmark_files:
            group = group_key(filename)
            for map_id in map_ids_in(z, filename):
                maps_by_group[group].add(map_id)
                map_groups[map_id].add(group)

        resource = ET.fromstring(z.read(ROOT + "corpus-resources/maptask-landmarks.xml"))
        map_entries = {item.attrib["id"]: [child for child in item if child.tag.split("}")[-1] == "landmark"]
                       for item in resource if item.tag.split("}")[-1] == "map"}
        landmarks_by_map = {key: {entry.attrib["id"] for entry in entries}
                            for key, entries in map_entries.items()}
        # These post-score checks do not affect the split or the 20-run inclusion rule.
        landmark_names_by_map = {key: {entry.attrib["name"] for entry in entries}
                                 for key, entries in map_entries.items()}
        landmark_terms = {term for names in landmark_names_by_map.values() for name in names
                          for term in re.findall(r"[a-z']+", name.lower())}
        graph = {group: set() for group in maps_by_group}
        for group, map_set in maps_by_group.items():
            for map_id in map_set:
                graph[group].update(map_groups[map_id])
        parts = components(graph)
        if len(graph) != 16 or len(landmarks_by_map) != 16 or sorted(map(len, parts)) != [4] * 4:
            raise SystemExit("unexpected group/map component structure; frozen audit stopped")

        dialogue_by_group = defaultdict(set)
        vocabulary_dialogues = defaultdict(set)
        vocabulary_files = 0
        words_by_group = defaultdict(set)
        cues_by_group = defaultdict(set)
        for filename in timed_files:
            group = group_key(filename)
            dialogue_by_group[group].add(dialogue_key(filename))
            ws = timed_words(z, filename)
            rs = runs(ws)
            if len(rs) >= 20:
                vocabulary_dialogues[group].add(dialogue_key(filename))
                vocabulary_files += 1
                words_by_group[group].update(word for _, _, word in ws)
                cues_by_group[group].update(word for _, _, word in rs)
        dialogue_counts = {group: len(ids) for group, ids in dialogue_by_group.items()}

        def recurrence(groups):
            counts = Counter(word for vocabulary in groups.values() for word in vocabulary)
            return dict(sorted(Counter(counts.values()).items()))

        ordered_groups = sorted(graph, key=lambda x: hashlib.sha256(("content-test" + x).encode()).hexdigest())
        original_a, original_b = set(ordered_groups[:8]), set(ordered_groups[8:])
        original_maps_a = set().union(*(maps_by_group[g] for g in original_a))
        original_maps_b = set().union(*(maps_by_group[g] for g in original_b))
        if len(original_maps_a & original_maps_b) != 16:
            raise SystemExit("T-1533 split route check differs from frozen pre-plan result")

        print(f"archive_sha256={SHA256} dialogues={sum(dialogue_counts.values())} "
              f"groups={len(graph)} maps={len(landmarks_by_map)} "
              f"landmarks={len(set().union(*landmarks_by_map.values()))} "
              f"components={','.join(map(str, sorted(map(len, parts))))}")
        print(f"type_recurrence_by_group_count: transcript={recurrence(words_by_group)} "
              f"cue={recurrence(cues_by_group)}")
        print(f"vocabulary_speaker_files={vocabulary_files}/{len(timed_files)} "
              f"vocabulary_dialogues={sum(map(len, vocabulary_dialogues.values()))}")
        summarize("T-1533-hash-split", original_a, original_b, dialogue_counts,
                  maps_by_group, landmarks_by_map, words_by_group, cues_by_group,
                  vocabulary_dialogues, landmark_names_by_map, landmark_terms)
        for chosen in itertools.combinations(range(4), 2):
            if 0 not in chosen:
                continue
            side_a = set().union(*(parts[i] for i in chosen))
            side_b = set(graph) - side_a
            summarize("component-split-" + "".join(map(str, chosen)), side_a, side_b,
                      dialogue_counts, maps_by_group, landmarks_by_map,
                      words_by_group, cues_by_group, vocabulary_dialogues, landmark_names_by_map, landmark_terms)


if __name__ == "__main__":
    main()
