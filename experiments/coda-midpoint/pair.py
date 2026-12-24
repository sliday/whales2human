"""T-1704 on 091a/b. Issue on the focal tag, then audit on the pair.

Run pair.py DATA_ROOT [Shane_Annotations.xlsx]. See pair-plan.md.
"""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent)]
import check
import pair_voice as voice
import score

pr = voice.pr
TAGS = ("091a", "091b")
ID = {"091a": 5759, "091b": 5726}
DAY = "2015-04-01"


def windows(root):
    spans = {}
    for tag in TAGS:
        path = pr.checked(root, f"S06/sw15_{tag}prh10.mat")
        mat = loadmat(path, variable_names=["p", "fs"], squeeze_me=True)
        fs = float(mat["fs"])
        inds = np.flatnonzero(mat["p"] > 20)
        lo = max(5865 if tag == "091b" else 0, inds[0] / fs)
        hi = inds[-1] / fs
        print(tag, "depth Hz, endpoints, effective start", fs, inds[0] / fs, hi, lo)
        spans[tag] = round(lo * score.S), round(hi * score.S)
    return spans


@dataclass(frozen=True)
class Link:
    ref: int
    other: int
    lag: float
    bout: int
    attached: bool
    nearer: bool


def crosswalk(rows, index):
    # Same unique join as T-747. Preserve line IDs even with no pulse estimate.
    lines = {}
    for r in rows:
        key = r["rec"], round(r["t"], 3), r["n"]
        ids = [
            c["line"]
            for c in index[key]
            if len(c["gaps"]) >= len(r["gaps"])
            and all(abs(x - y) <= voice.JOIN_TOL for x, y in zip(c["gaps"], r["gaps"]))
        ]
        if len(ids) == 1:
            lines[r["row"]] = ids[0]
    return lines


def paired_links(root, lookup, mismatch):
    spans = windows(root)
    rows = [r for r in pr.read(root) if r["tag"] in TAGS]
    by_tag = {t: [r for r in rows if r["tag"] == t] for t in TAGS}
    source = {r["row"]: r for r in rows}
    pairs, report, marks = pr.link(rows)
    links, counts = pr.direct(pairs, marks)
    print("S01", len(rows), report, counts[TAGS])
    freq = {t: Counter(marks[t]) for t in TAGS}
    index = voice.load_s19a(root)
    lines = crosswalk(rows, index)
    ipi, why = voice.join(rows, index)
    print("S19A unique joins", len(lines), why)
    candidates = voice.any_candidate(by_tag, *TAGS)
    signatures = []
    for t in TAGS:
        pulses = [
            ipi[r["row"]]
            for r in by_tag[t]
            if r["wearer"] and r["row"] not in candidates and ipi[r["row"]] is not None
        ]
        if len(pulses) < 10:
            raise ValueError("too few reference series")
        signatures.append(median(pulses))
        print(t, "signature n, ms", len(pulses), signatures[-1])
    if abs(signatures[1] - signatures[0]) < 0.1:
        raise ValueError("no pulse contrast")

    refs, mapping, tally = {}, {}, Counter()
    directed = links[TAGS]
    used = Counter(lines[i] for d in directed for i in (d["ra"], d["rb"]) if i in lines)
    for k, bout in enumerate(pr.bouts(directed), 1):
        lags = [d["d"] for d in bout]
        print(
            "bout",
            k,
            len(bout),
            "s, b-a range",
            min(lags),
            max(lags),
            "a credited",
            sum(d["s"] == 1 for d in bout),
        )
        for d in bout:
            ids = d["ra"], d["rb"]
            if any(freq[t][c] > 1 for t, i in zip(TAGS, ids) for c in source[i]["clicks"]):
                tally["shared"] += 1
                continue
            refs[ids[0]] = d["d"]
            if any(i not in lines or used[lines[i]] != 1 for i in ids):
                tally["join"] += 1
                continue
            pair = [lines[i] for i in ids]
            if any(j in mismatch or lookup[j].b != source[i]["wearer"] for i, j in zip(ids, pair)):
                tally["role"] += 1
                continue
            attached = all(
                len(lookup[j].marks) >= 5
                and spans[t][0] <= lookup[j].t
                and lookup[j].marks[4] <= spans[t][1]
                for t, j in zip(TAGS, pair)
            )
            credited = int(d["s"] < 0)
            nearer = all(ipi[i] is not None for i in ids) and voice.nearer(
                (ipi[ids[0]] + ipi[ids[1]]) / 2,
                signatures[credited],
                signatures[1 - credited],
            )
            tally["linked"] += 1
            tally["nearer"] += nearer
            tally["within spans with five each"] += attached
            for j, other in (pair, pair[::-1]):
                mapping[j] = Link(ids[0], other, d["d"], k, attached, nearer)
    print("cross-check", tally)
    return mapping, refs


def compare(label, cases, controls=False):
    v = score.score(label, cases)
    if not cases:
        return
    for j in (0, 1):
        diffs = [c.losses()[j] - c.losses()[2] for c in cases]
        print(
            "  vs",
            "PQ"[j],
            "wins/ties/misses",
            sum(x > 0 for x in diffs),
            diffs.count(0),
            sum(x < 0 for x in diffs),
        )
    if controls:
        score.challenge(cases, v[2])


def audit(cases, lookup, mapping, refs):
    groups = defaultdict(list)
    for c in cases:
        missing = [k for k, i in zip("QPAX", c.lines) if i not in mapping]
        if missing:
            print("not paired", c.lines, "".join(missing))
            continue
        links = [mapping[i] for i in c.lines]
        groups["linked"].append(c)
        print(
            "links",
            c.lines,
            "other",
            [link.other for link in links],
            "bouts",
            [link.bout for link in links],
            "nearer",
            [link.nearer for link in links],
        )
        if not all(link.attached for link in links):
            continue
        groups["spans"].append(c)
        used = {link.ref for link in links}
        rest = [v for i, v in refs.items() if i not in used]
        if len(rest) < 5:
            continue
        centre = median(rest)
        err = max(abs(link.lag - centre) for link in links)
        first = [lookup[i] for i in c.lines]
        second = [lookup[link.other] for link in links]
        leads = [x.t - a.marks[4] for q, p, a, x in (first, second)]
        print("  lag n, centre, max deviation, lead us", len(rest), centre, err, leads)
        if err > 0.020:
            continue
        groups["lag"].append(c)
        if min(leads) < 100_000 or not all(q.t < p.t < a.t < x.t for q, p, a, x in (first, second)):
            continue
        groups["order"].append(c)
        alt = [score.share(r.marks) for r in second]
        groups["other recorder"].append(replace(c, q=alt[0], p=alt[1], a=alt[2], x=alt[3]))
        if min(leads) >= 120_000:
            groups["extra lead"].append(c)
        if not all(link.nearer for link in links):
            continue
        groups["pulse"].append(c)
        if all(p.marks[4] < a.t for q, p, a, x in (first, second)):
            groups["strict"].append(c)
            groups["strict other"].append(groups["other recorder"][-1])
            if min(leads) >= 120_000:
                groups["strict extra lead"].append(c)
    for k in (
        "linked",
        "spans",
        "lag",
        "order",
        "other recorder",
        "extra lead",
        "pulse",
        "strict",
        "strict other",
        "strict extra lead",
    ):
        compare(k, groups[k], k in ("order", "pulse", "strict"))
    for b in sorted({link.bout for link in mapping.values()}):
        score.score(
            f"strict omit bout {b}",
            [c for c in groups["strict"] if all(mapping[i].bout != b for i in c.lines)],
        )

    return groups["strict"], groups["strict other"]


def dependence(tag, cases, others, mapping, refs, files):
    """Post hoc. Search S19A directly around the frozen S01 reference lag."""
    if not cases:
        return set(), set(), set()
    rows = {i: (k[1], t) for k, i, _, n, t in files if k[0] == DAY and n == len(t)}
    all_ids, targets, cues = set(), set(), set()
    for c, other in zip(cases, others, strict=True):
        ids = [i if tag == "091a" else mapping[i].other for i in c.lines]
        all_ids.update(ids)
        targets.add(ids[3])
        cues.add(ids[2])
        used = {mapping[i].ref for i in c.lines}
        lag = median([v for j, v in refs.items() if j not in used]) * 1e6
        if tag == "091b":
            lag = -lag
        matched = []
        for i in c.lines:
            own, t = rows[i]
            matches = [
                j
                for j, (other_tag, u) in rows.items()
                if other_tag != own
                and len(t) == len(u)
                and abs((u[0] - t[0]) - lag) <= 20000
                and max(abs((b - a) - (y - x)) for a, b, x, y in zip(t, t[1:], u, u[1:])) < 2000
            ]
            if matches != [mapping[i].other]:
                raise ValueError((i, matches))
            matched.append(matches[0])
        times = [rows[j][1] for j in matched]
        q, p, a, x = [100 - 100 * (t[4] - t[2]) / (t[4] - t[0]) for t in times]
        errors = abs(x - p), abs(x - p - (q - p) / 4), abs(x - p - (a - p) / 4)
        if max(abs(x - y) for x, y in zip(errors, other.losses())) > 1e-8:
            raise ValueError(c.lines)
        margin = min(
            rows[j][1][0] - max(rows[i][1][4] for i in (f, g)) for f, g, j, _ in (c.lines, matched)
        )
        print(
            "strict target, paired target, minimum earlier lead us",
            c.lines[3],
            matched[3],
            margin,
        )
    gains = [c.losses()[1] - c.losses()[2] for c in cases]
    if len(cases) > 1:
        drops = [(sum(gains) - v) / (len(cases) - 1) for v in gains]
        print("post hoc omit one vs Q", float(min(drops)), float(max(drops)))
    if len({c.block for c in cases}) == 1:
        n = len(cases)
        shifts = [
            sum(abs(3 * c.p + cases[(i + j) % n].a - 4 * c.x) for i, c in enumerate(cases))
            / (4 * n)
            for j in range(n)
        ]
        print("cyclic errors from zero", *map(float, shifts))
    return all_ids, targets, cues


def trace(path, workbook, lookup, strict):
    """Post hoc check against Gero's earlier release of these annotations."""
    from openpyxl import load_workbook

    score.checked(workbook, "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d")
    book = load_workbook(workbook, read_only=True, data_only=True)
    table = iter(book["AllCodas"].values)
    header = next(table)
    by_id = {}
    missing = Counter()
    for j, values in enumerate(table, 2):
        r = dict(zip(header, values, strict=True))
        if r["Tag"] in ("sw091a", "sw091b"):
            key = r["codaNUM2018"]
            if key in by_id:
                raise ValueError("duplicate workbook id")
            by_id[key] = (j, r)
    book.close()
    with path.open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if i not in lookup:
                continue
            j, old = by_id.pop(int(r["codaNUM2018"]))
            bad = [k for k in ("Tag", "REC") if old[k] != r[k]]
            bad += [k for k in ("Focal", "IDN", "nClicks") if old[k] != float(r[k])]
            if old["Name"] != voice.WEARER[r["Tag"][2:]]:
                bad.append("Name")
            n = min(5, lookup[i].n)
            for k in ["TsTo"] + [f"ICI{a}" for a in range(1, n)]:
                if score.micros(old[k] or 0) != score.micros(r[k] or 0):
                    bad.append(k)
            # Extend the first-five check to the entire pulse signature.
            for a in range(1, min(40, lookup[i].n) + 1):
                k = f"IPI{a}"
                before, after = float(old[k] or 0), float(r[k] or 0)
                if before == float("inf") and after == voice.SENTINEL:
                    missing["first five" if a <= 5 else "later"] += 1
                    bad.append(k + " Inf/65535")
                elif abs(before - after) > 0.0001:
                    bad.append(k)
            if bad or i in strict:
                print("S19A, AllCodas, strict, differences", i, j, i in strict, bad)
    if by_id:
        raise ValueError("unmatched workbook rows")
    print("workbook joins, strict views, missing codes", len(lookup), len(strict), missing)


def main(root, workbook=None):
    path = pr.checked(root, voice.S19A)
    records = {k: v for k, v in score.retagged(path).items() if k[0] == DAY}
    if {k[1][2:] for k in records} != set(TAGS):
        raise ValueError("unexpected deployment")
    lookup = {r.line: r for rows in records.values() for r in rows}
    with path.open(encoding="utf-8-sig") as f:
        mismatch = {
            i
            for i, r in enumerate(csv.DictReader(f), 2)
            if i in lookup and lookup[i].b and int(r["IDN"]) != ID[r["Tag"][2:]]
        }
    print("focal IDN mismatches", sorted(mismatch))
    mapping, refs = paired_links(root, lookup, mismatch)
    flags = score.disputed(records)
    files = [r for r in check.read_files(path, None) if r[0][0] == DAY]
    expected = dict(check.recount(files, lambda tag, rec: tag[2:] in TAGS))
    physical, targets, cues = set(), set(), set()
    seen = set()
    for tag in TAGS:
        counts, raw, cases = Counter(), [], []
        subset = {k: v for k, v in records.items() if k[1] == "sw" + tag}
        rows = [r for rs in subset.values() for r in rs]
        print(
            tag,
            "records, series, marks, focal",
            len(subset),
            len(rows),
            sum(len(r.marks) for r in rows),
            sum(r.b for r in rows),
        )
        for key, rs in sorted(subset.items()):
            for c, keep in score.issue(key, rs, flags, counts, True):
                raw.append(c)
                if keep:
                    ids = (*key, *c.lines)
                    vals = (c.q, c.p, c.a, c.x, *c.losses())
                    if ids in seen or max(abs(x - y) for x, y in zip(expected[ids], vals)) > 1e-8:
                        raise ValueError(ids)
                    seen.add(ids)
                    cases.append(c)
        print("decisions", counts)
        compare("observable", raw)
        compare("screened", cases, True)
        print("already nearer", sum(abs(c.p - c.a) < abs(c.q - c.a) for c in cases))
        score.score("prior fifth before A", [c for c in cases if c.before])
        score.score("complete runs", [c for c in cases if c.complete_run])
        score.score("15 ms floor", [c for c in cases if c.gap_floor])
        strict, alt = audit(cases, lookup, mapping, refs)
        ids, result, earlier = dependence(tag, strict, alt, mapping, refs, files)
        if targets & result:
            raise ValueError("target counted twice")
        physical.update(ids)
        targets.update(result)
        cues.update(earlier)
    print(
        "post hoc strict, a-side rows",
        sorted(physical),
        "targets",
        sorted(targets),
        "targets also cues",
        sorted(targets & cues),
    )
    if seen != expected.keys():
        raise ValueError("recount mismatch")
    print("independent recount within 1e-8", len(seen))
    if workbook:
        trace(path, workbook, lookup, physical | {mapping[i].other for i in physical})


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
