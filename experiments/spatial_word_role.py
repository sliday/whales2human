#!/usr/bin/env python3
"""Exploratory spatial-word partner-versus-self control on HCRC Map Task."""
import argparse
import hashlib
import random
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from statistics import mean, stdev

SHA = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
LEX = {"left", "right", "straight", "up", "down", "north", "south", "east", "west"}
NS = "{http://nite.sourceforge.net/}"


def move_labels(z, path, token_ids):
    name = path.replace("timed-units", "moves").replace(".timed-units.xml", ".moves.xml")
    root = ET.fromstring(z.read(name))
    labels = defaultdict(set)
    for move in root.iter("move"):
        label = move.get("label")
        if not label:
            continue
        for child in move.findall(NS + "child"):
            href = child.get("href", "")
            m = re.search(r"#id\(([^)]+)\)(?:\.\.id\(([^)]+)\))?$", href)
            if not m:
                continue
            first, last = m.group(1), m.group(2) or m.group(1)
            if first not in token_ids or last not in token_ids:
                continue
            lo, hi = sorted((token_ids[first], token_ids[last]))
            for tid, ix in token_ids.items():
                if lo <= ix <= hi:
                    labels[tid].add(label)
    return labels


def parse(z):
    out = defaultdict(list)
    for path in sorted(n for n in z.namelist() if "/timed-units/" in n and n.endswith(".xml")):
        root = ET.fromstring(z.read(path))
        suffix = path.rsplit("/", 1)[1]
        talk, role = suffix.split(".")[:2]
        group = talk[:4]
        raw, ids = [], {}
        for ix, e in enumerate(root):
            if e.get("id"):
                ids[e.get("id")] = ix
            if e.tag.split("}")[-1] != "tu":
                continue
            text = (e.text or "").casefold()
            if not re.fullmatch(r"[a-z']+", text):
                continue
            try:
                start, end = float(e.get("start")), float(e.get("end"))
            except (TypeError, ValueError):
                continue
            if end < start or e.get("punc") == "true" or e.get("c") in (".", "CD"):
                continue
            if text in LEX:
                raw.append((start, end, text, e.get("id", ""), ix))
        labels = move_labels(z, path, ids)
        for start, end, word, tid, ix in raw:
            m = labels.get(tid, set())
            if len(m) == 1:
                out[(group, talk, role)].append((start, end, word, next(iter(m)), ix))
    for k in out:
        out[k].sort(key=lambda x: (x[1], x[0], x[4]))
    return out


def opportunities(streams):
    by_dialogue = defaultdict(dict)
    for (group, talk, role), rows in streams.items():
        by_dialogue[(group, talk)][role] = rows
    out = []
    for (group, talk), roles in sorted(by_dialogue.items()):
        if set(roles) != {"f", "g"}:
            continue
        for target_role in ("f", "g"):
            own, other = roles[target_role], roles["g" if target_role == "f" else "f"]
            for t in own:
                start, _, target, tmove, _ = t
                prev = [x for x in own if x[1] < start and x[0] >= start - 30]
                if not prev:
                    continue
                b = max(prev, key=lambda x: (x[1], x[0], x[4]))
                cues = [x for x in other if x[1] < start and x[1] > b[1]]
                if not cues:
                    continue
                a = max(cues, key=lambda x: (x[1], x[0], x[4]))
                if a[2] == b[2]:
                    continue
                out.append({"group": group, "dialogue": talk, "role": target_role,
                            "move": tmove, "cue_move": a[3], "target": target,
                            "partner": a[2], "own": b[2]})
    return out


def group_scores(events, partner_override=None, included=None):
    groups = sorted({e["group"] for e in events})
    means = {}
    for group in groups:
        cells = defaultdict(list)
        for i, e in enumerate(events):
            if e["group"] == group and (included is None or i in included):
                partner = (partner_override or {}).get(i, e["partner"])
                cells[(e["role"], e["move"])].append(int(e["target"] == partner) - int(e["target"] == e["own"]))
        vals = [sum(v) / len(v) for v in cells.values() if len(v) >= 5]
        means[group] = sum(vals) / len(vals) if vals else None
    return means


def evaluate(events, preserve_role=False, drop_small=False):
    scoring = defaultdict(list)
    for i, e in enumerate(events):
        scoring[(e["group"], e["role"], e["move"])].append(i)
    included = {i for ids in scoring.values() if len(ids) >= 5 for i in ids}
    cells = defaultdict(list)
    for i, e in enumerate(events):
        if i in included:
            key = (e["dialogue"], e["cue_move"], e["move"])
            if preserve_role:
                key = (e["dialogue"], e["role"], e["cue_move"], e["move"])
            cells[key].append(i)
    if drop_small:
        cells = {k: v for k, v in cells.items() if len(v) >= 5}
        included.intersection_update(i for ids in cells.values() for i in ids)
    else:
        cells = {k: v for k, v in cells.items() if len(v) >= 2}
    means = group_scores(events, included=included)
    used = [v for v in means.values() if v is not None]
    observed = sum(used) / len(used) if used else None
    rng = random.Random(20261223)
    exceed = 0
    shuffled_scores = []
    for _ in range(999):
        override = {}
        for ixes in cells.values():
            vals = [events[i]["partner"] for i in ixes]
            rng.shuffle(vals)
            override.update(zip(ixes, vals))
        vals = [v for v in group_scores(events, override, included).values() if v is not None]
        if vals:
            shuffled = sum(vals) / len(vals)
            shuffled_scores.append(shuffled)
            exceed += shuffled >= observed - 1e-12
    null_summary = (mean(shuffled_scores), stdev(shuffled_scores)) if shuffled_scores else (None, None)
    return means, observed, (1 + exceed) / 1000, len(used), len(cells), included, null_summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", required=True)
    args = ap.parse_args()
    data = open(args.archive, "rb").read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA:
        raise SystemExit("archive digest mismatch")
    import io
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        events = opportunities(parse(z))
    means, estimate, p, n_groups, n_cells, included, (null_mean, null_sd) = evaluate(events)
    _, role_estimate, role_p, _, role_cells, role_included, _ = evaluate(events, preserve_role=True)
    _, small_estimate, small_p, _, small_cells, small_included, _ = evaluate(events, drop_small=True)
    _, strict_estimate, strict_p, _, strict_cells, strict_included, _ = evaluate(events, preserve_role=True, drop_small=True)
    group_counts = {g: sum(e["group"] == g for e in events) for g in {e["group"] for e in events}}
    print("archive", digest)
    print("dialogue_groups", len(group_counts), "opportunities", len(events), "groups_with_20", sum(n >= 20 for n in group_counts.values()), "scored_opportunities", len(included), "eligible_groups", n_groups, "shuffle_cells", n_cells)
    print("partner_minus_own", "NA" if estimate is None else f"{estimate:.6f}", "shuffle_p", f"{p:.3f}")
    print("shuffle_mean", "NA" if null_mean is None else f"{null_mean:.6f}",
          "shuffle_sample_sd", "NA" if null_sd is None else f"{null_sd:.6f}")
    print("posthoc_role_preserving_shuffle", f"delta={role_estimate:.6f}", f"p={role_p:.3f}", f"scored={len(role_included)}", f"cells={role_cells}")
    print("posthoc_smallcell_exclusion", f"delta={small_estimate:.6f}", f"p={small_p:.3f}", f"scored={len(small_included)}", f"cells={small_cells}")
    print("posthoc_both", f"delta={strict_estimate:.6f}", f"p={strict_p:.3f}", f"scored={len(strict_included)}", f"cells={strict_cells}")
    print("group,opportunities,scored,mean_delta")
    for j, g in enumerate(sorted(means), 1):
        n = sum(e["group"] == g for e in events)
        sn = sum(e["group"] == g for i, e in enumerate(events) if i in included)
        print(f"g{j:02d}", n, sn, "NA" if means[g] is None else f"{means[g]:.6f}", sep=",")
    print("positive_group_means", sum(v is not None and v > 0 for v in means.values()))
    for role in ("f", "g"):
        subset = [e for i, e in enumerate(events) if i in included and e["role"] == role]
        a = sum(int(e["target"] == e["partner"]) for e in subset) / len(subset) if subset else float("nan")
        b = sum(int(e["target"] == e["own"]) for e in subset) / len(subset) if subset else float("nan")
        print("target_role", role, "scored_n", len(subset), "partner_match", f"{a:.6f}", "own_match", f"{b:.6f}", "delta", f"{a-b:.6f}")


if __name__ == "__main__":
    main()
