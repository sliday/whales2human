"""Second count of the whale score of T-1533, sharing no code with content_test.py.

Everything is held in plain lists, the fit is a stacked least-squares problem, and
the turned labels come from another random generator. Requires numpy and xlrd.
Usage: content_test_check.py DATA [--turns 4999]
Added in review, after the score: with --people P it counts the human half instead, with its own reader, its own
samples and 99 turns each. P holds the unpacked maptask/maptaskv2-2 and icsi/ICSI, DATA the AMI folder SAMI/ami.
"""
import argparse
import collections
import csv
import hashlib
import pathlib
import random
import re

import numpy as np
import xlrd


def read_2014(path):
    calls = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["Focal"] not in ("0.0", "1.0"):
                continue
            clicks = int(float(row["nClicks"]))
            gaps = [float(row[f"ICI{i}"]) for i in range(1, 41)][:clicks - 1]
            if clicks >= 3 and len(gaps) == clicks - 1 and all(x > 0 for x in gaps):
                calls.append(dict(tag=row["Tag"], rec=row["REC"], wearer=row["Focal"] == "1.0", gaps=gaps,
                                  start=float(row["TsTo"]), end=float(row["TsTo"]) + sum(gaps), kind=row["guy_coda_type"]))
    return calls


def read_2018(folder, known):
    pool = collections.defaultdict(list)
    for c in known:
        pool[c["kind"], len(c["gaps"])].append(c["gaps"])
    centre = {k: [sum(x) / len(v) for x in zip(*v)] for k, v in pool.items() if len(v) >= 5}
    calls = []
    sheets = sorted(pathlib.Path(folder).glob("*.xls"))
    if len(sheets) != 30:
        raise SystemExit(f"S04: {len(sheets)} sheets found, 30 needed")
    for path in sheets:
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            t = [x for x in row[4:] if type(x) is float]
            if row[1] not in (0.0, 1.0) or len(t) < 3 or any(b <= a for a, b in zip(t, t[1:])):
                continue
            gaps = [b - a for a, b in zip(t, t[1:])]
            far = {k[0]: sum((a - b) ** 2 for a, b in zip(v, gaps)) for k, v in centre.items() if k[1] == len(gaps)}
            calls.append(dict(tag=path.stem[:6], rec=path.stem, wearer=row[1] == 1.0, gaps=gaps, start=t[0], end=t[-1],
                              kind=min(far, key=far.get) if far else f"{len(t)} clicks"))
    return calls


def drop_double(calls):
    def twin(c):
        return any(o["wearer"] and o["tag"] != c["tag"] and o["tag"][:5] == c["tag"][:5]
                   and len(o["gaps"]) == len(c["gaps"])
                   and all(abs(x - y) <= 0.002 for x, y in zip(o["gaps"], c["gaps"])) for o in calls)
    return [c for c in calls if not (c["wearer"] and twin(c))]


def pairs_in(calls):
    """For each recording, each side: B's call, the call heard, and what came before."""
    recs = collections.defaultdict(lambda: {True: [], False: []})
    for c in calls:
        recs[c["tag"], c["rec"]][c["wearer"]].append(c)
    out = []
    for key in sorted(recs):
        for side in (True, False):
            mine = sorted(recs[key][side], key=lambda c: c["end"])
            theirs = sorted(recs[key][not side], key=lambda c: c["end"])
            for n in range(1, len(mine)):
                before, now = mine[n - 1], mine[n]
                if not 0 < now["start"] - before["end"] <= 30:
                    continue
                heard = [i for i, c in enumerate(theirs) if before["end"] < c["end"] < now["start"]]
                if heard:
                    out.append(dict(tag=key[0], rec=key[1], side=side, now=now, before=before,
                                    two=mine[n - 2] if n > 1 else None, heard=heard[-1], theirs=theirs,
                                    old=theirs[heard[0] - 1] if heard[0] else None))
    return out


def analyse(name, calls, turns, seed):
    pairs = pairs_in(calls)
    if name == "S19A":                                    # one tag per date: most pairs
        count = collections.Counter(p["tag"] for p in pairs)
        keep = {max(sorted(t for t in count if t[:5] == d), key=lambda t: count[t]) for d in {t[:5] for t in count}}
        pairs = [p for p in pairs if p["tag"] in keep]
    used = {(p["tag"], p["rec"]) for p in pairs}
    # symbols are counted over whole recordings, wearer first, in time order
    order = sorted((c for c in calls if (c["tag"], c["rec"]) in used), key=lambda c: (c["tag"], c["rec"], not c["wearer"], c["end"]))
    ranked = collections.Counter(c["kind"] for c in order).most_common()
    code = {k: i for i, (k, _) in enumerate(ranked[:9])}
    print(name, "pairs", len(pairs), "recordings", len(used), "| ninth and tenth symbol:", ranked[8:10])
    big = collections.Counter(p["tag"][:5] for p in pairs).most_common(1)[0][0]
    for title, part, table in ((name, pairs, code), (name + " without " + big, [p for p in pairs if p["tag"][:5] != big], None)):
        if table is None:
            rest = [c for c in order if c["tag"][:5] != big]
            table = {k: i for i, (k, _) in enumerate(collections.Counter(c["kind"] for c in rest).most_common(9))}
        score(title, part, table, turns, seed)


def score(title, pairs, code, turns, seed, quiet=False):
    sym = lambda c: code.get(c["kind"], 9)
    groups = sorted({(p["tag"][:5], p["side"]) for p in pairs})
    rows, target = [], []
    for p in pairs:
        row = [0.0] * (32 + len(groups))
        for slot, c in enumerate((p["before"], p["two"], p["old"])):
            if c is not None:
                row[10 * slot + sym(c)] = 1.0
        row[30] = np.log(p["now"]["start"] - p["before"]["end"] + 0.05)
        row[31] = np.log(p["now"]["start"] - p["theirs"][p["heard"]]["end"] + 0.05)
        row[32 + groups.index((p["tag"][:5], p["side"]))] = 1.0
        rows.append(row)
        target.append([float(sym(p["now"]) == j) for j in range(10)])
    X, Y, n = np.array(rows), np.array(target), len(pairs)
    coef = np.linalg.lstsq(np.vstack([X, np.eye(X.shape[1])]), np.vstack([Y, np.zeros((X.shape[1], 10))]), rcond=None)[0]
    left = Y - X @ coef
    left -= left.mean(axis=0)
    q = Y.mean(axis=0) + 1 / n

    # two directions to leave out of each row, as an orthonormal basis
    planes = []
    for i in range(10):
        after = sum((Y[k] for k, p in enumerate(pairs) if sym(p["before"]) == i), np.zeros(10)) + q
        a = (np.eye(10)[i] - q) / np.sqrt(q)
        b = (after / after.sum() - q) / np.sqrt(q)
        planes.append(np.linalg.svd(np.array([a, b]), full_matrices=False)[2])

    def statistic(heard):
        total = 0.0
        for i in range(10):
            at = [k for k, h in enumerate(heard) if h == i]
            z = left[at].sum(axis=0) / np.sqrt(n * q * (len(at) / n + 1 / n))
            total += z @ z - ((planes[i] @ z) ** 2).sum()
        return total

    rng, blocks, where = random.Random(seed), [], []
    first = {}
    for p in pairs:
        key = p["tag"], p["rec"], p["side"]
        m = len(p["theirs"])
        last = max(m // 8, 1) - 1
        b = min(p["heard"] // 8, last)
        if (key, b) not in first:
            first[key, b] = len(blocks)
            blocks.append([sym(c) for c in p["theirs"][8 * b: m if b == last else 8 * b + 8]])
        where.append((first[key, b], p["heard"] - 8 * b))
    real = statistic([blocks[b][i] for b, i in where])
    high = 0
    for _ in range(turns):
        off = [rng.randrange(len(b)) for b in blocks]
        high += statistic([blocks[b][(i + off[b]) % len(blocks[b])] for b, i in where]) >= real - 1e-9
    if not quiet:
        print("  %s: pairs %d, statistic %.3f, p %.4f (%d turns)" % (title, n, real, (1 + high) / (turns + 1), turns))
    return (1 + high) / (turns + 1)


# ---------------------------------------------------------------- people
def talkers(folder, letters):
    """{group: {conversation: {speaker: runs}}}. A run ends at a pause of 0.5 s; its kind is its first word."""
    out = {}
    for path in sorted(pathlib.Path(folder).glob("*.xml")):
        said = []
        for name, marks, text in re.findall(r"<(?:\w+:)?(w|tu)\b([^>]*[^/>])>([^<]*)</", path.read_text(encoding="latin-1")):
            at = dict(re.findall(r'([\w:]+)\s*=\s*"([^"]*)"', marks))
            word = "".join(c for c in re.sub(r"&\w+;|&#\d+;", lambda m: "'" if m[0] in ("&apos;", "&#39;") else "", text).lower() if c in "abcdefghijklmnopqrstuvwxyz'")
            begin, end = at.get("starttime") or at.get("start"), at.get("endtime") or at.get("end")
            if word and begin and end and at.get("punc") != "true" and at.get("c") not in (".", "CD") and float(end) >= float(begin):
                said.append((float(begin), float(end), word))
        runs = []
        for begin, end, word in sorted(said):
            if runs and begin - runs[-1]["end"] < 0.5:
                runs[-1]["end"] = max(runs[-1]["end"], end)
            else:
                runs.append(dict(start=begin, end=end, kind=word))
        if len(runs) >= 20:
            talk, who = path.name.split(".")[:2]
            out.setdefault(talk[:letters], {}).setdefault(talk, {})[who] = runs
    return out


def stretch(calls, want, rng):
    """The shortest stretch that ends with a randomly chosen pair and holds `want` pairs, both sides counted."""
    found = sorted(p["now"]["start"] for p in pairs_in(calls))
    if len(found) < want:
        return None
    last = found[rng.randrange(len(found) - want + 1) + want - 1]
    calls = sorted((c for c in calls if c["start"] <= last), key=lambda c: c["end"])
    low, high = 0, len(calls)
    while high - low > 1:
        mid = (low + high) // 2
        low, high = (mid, high) if len(pairs_in(calls[mid:])) >= want else (low, mid)
    return calls[low:]


def people(corpus, groups, sizes, strangers, rng):
    """One sample in the shape of S19A: a group for each date, a stretch for each recording, at most 30 pairs long."""
    calls, order = [], []
    while len(order) < len(sizes):
        order += rng.sample(groups, len(groups))
    for d, parts in enumerate(sizes):
        for r, want in enumerate(parts):
            part = None
            while not part:
                talk = rng.choice(list(corpus[order[d]].values()))
                me = rng.choice(list(talk))
                other, skip = talk, me
                if strangers:
                    other = rng.choice(list(corpus[rng.choice([g for g in groups if g != order[d]])].values()))
                    skip = rng.choice(list(other))
                mine = [dict(c, wearer=True) for c in talk[me]]
                rest = [dict(c, wearer=False) for w in other if w != skip for c in other[w]]
                part = stretch([dict(c, tag="%05d" % d, rec=r) for c in mine + rest], want, rng)
            calls += part
    return calls


def human_half(data, folder, sizes, draws):
    key = lambda g: hashlib.sha256(("content-test" + g).encode()).hexdigest()
    ami = {g: v for g, v in talkers(data / "SAMI/ami/words", 6).items() if g[:3] in ("ES2", "IS1", "TS3")}
    first = ["ES2002", "IS1000", "TS3003"]
    in_ami = first + sorted(set(ami) - set(first), key=key)
    maps = talkers(folder / "maptask/maptaskv2-2/Data/timed-units", 4)
    icsi = talkers(folder / "icsi/ICSI/Words", 6)
    for name, corpus, groups in (("Map Task", maps, sorted(maps, key=key)[len(maps) // 2:]), ("ICSI", icsi, sorted(icsi)),
                                 ("AMI", ami, in_ami[len(ami) // 2:])):
        runs = sum(len(v) for g in groups for t in corpus[g].values() for v in t.values())
        for strangers in (False, True):
            hits, n = 0, []
            for i in range(draws):
                calls = people(corpus, groups, sizes, strangers, random.Random(f"{name} {strangers} {i}"))
                pairs = pairs_in(calls)
                code = {k: j for j, (k, _) in enumerate(collections.Counter(c["kind"] for c in calls).most_common(9))}
                hits += score(name, pairs, code, 99, i, quiet=True) <= 0.05
                n.append(len(pairs))
            print("%s, %d unused groups, %d runs, %s: %d to %d pairs, found in %d of %d samples (%.1f%%)" % (
                name, len(groups), runs, "strangers" if strangers else "talking", min(n), max(n), hits, draws, 100 * hits / draws), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("data", type=pathlib.Path)
    ap.add_argument("--turns", type=int, default=4999)
    ap.add_argument("--people", type=pathlib.Path)
    ap.add_argument("--draws", type=int, default=200)
    o = ap.parse_args()
    old = read_2014(o.data / "S19A" / "s19a.csv")
    if o.people:
        by = collections.defaultdict(collections.Counter)
        for p in pairs_in(drop_double(old)):
            by[p["tag"]][p["rec"]] += 1
        best = {}
        for t in sorted(by):
            if sum(by[t].values()) > sum(by[best[t[:5]]].values()) if t[:5] in best else True:
                best[t[:5]] = t
        sizes = [[k for n in by[best[d]].values() for k in [30] * (n // 30) + [n % 30] * (n % 30 > 0)] for d in sorted(best)]
        human_half(o.data, o.people, sizes, o.draws)
        raise SystemExit
    analyse("S19A", drop_double(old), o.turns, 7)
    may = drop_double(read_2018(o.data / "S04", old))
    skip = {"sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26", "sw140b_Coda_27", "sw143a_Coda_8"}
    analyse("S04", [c for c in may if c["rec"] not in skip], o.turns, 7)
