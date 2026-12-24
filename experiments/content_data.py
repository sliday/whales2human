"""Inputs for the content test (plan: experiments/content-test-plan.md).

A call is (start, end, symbol). People: a run of words by one speaker, ended by
a pause of 0.5 s; its symbol is the first word, used only as an arbitrary label.
Whales: a coda; its symbol is the coda type. Requires numpy, and xlrd for S04.
"""
import csv
import glob
import hashlib
import os
import re
import xml.etree.ElementTree as ET
from collections import defaultdict

import numpy as np

PAUSE = 0.5
SHA = {"s19a": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"}
MOVES = {"acknowledge": 0, "ready": 1, "uncodable": 1, "instruct": 2, "explain": 2, "clarify": 2,
         "check": 3, "align": 3, "query_yn": 3, "query_w": 3, "reply_y": 4, "reply_n": 4, "reply_w": 4}


# ---------------------------------------------------------------- people
def words(path):
    """Timed words of one speaker: (start, end, word, id). All three corpora."""
    out = []
    for w in ET.parse(path).getroot():
        if w.tag.split("}")[-1] not in ("w", "tu") or w.get("punc") == "true" or w.get("c") in (".", "CD"):
            continue
        try:
            s, e = float(w.get("starttime") or w.get("start")), float(w.get("endtime") or w.get("end"))
        except (TypeError, ValueError):
            continue
        x = re.sub(r"[^a-z']", "", (w.text or "").lower())
        if e >= s and x:
            out.append((s, e, x, w.get("id") or ""))
    return sorted(out)


def move_kinds(path):
    """Word id -> kind of move (Map Task only). Annotators knew the context."""
    kind = {}
    if "timed-units" in path:
        for m in ET.parse(path.replace("timed-units", "moves")).getroot():
            for c in m:
                a = [int(x) for x in re.findall(r"\.(\d+)\)", c.get("href", ""))]
                if a and m.get("label"):
                    kind.update(dict.fromkeys(range(a[0], a[-1] + 1), MOVES[m.get("label")]))
    return kind


def runs(path):
    """Runs as (start, end, {symbol sets})."""
    kind, out = move_kinds(path), []
    for s, e, x, i in words(path):
        if out and s - out[-1][1] < PAUSE:
            out[-1][1] = max(out[-1][1], e)
            out[-1][3] += 1
        else:
            k = kind.get(int(i.split(".")[1]), 1) if kind else 0
            out.append([s, e, x, 1, k])
    return [(s, e, {"word": x, "size": int(np.searchsorted([2, 3, 4, 8, 18], n, "right")), "kind": k})
            for s, e, x, n, k in out]


def people(folder, chars):
    """{group: {conversation: {speaker: runs}}} from a folder of timed words."""
    out = defaultdict(lambda: defaultdict(dict))
    for f in sorted(glob.glob(os.path.join(folder, "*.xml"))):
        conv, who = os.path.basename(f).split(".")[:2]
        r = runs(f)
        if len(r) >= 20:
            out[conv[:chars]][conv][who] = r
    return {g: dict(v) for g, v in out.items()}


def halves(groups, first=()):
    """Fixed pseudo-random order: first half builds the test, second confirms it."""
    g = sorted(groups, key=lambda x: hashlib.sha256(("content-test" + x).encode()).hexdigest())
    g = list(first) + [x for x in g if x not in first]
    return g[:len(g) // 2], g[len(g) // 2:]


# ---------------------------------------------------------------- whales
SECOND_VIEWS = ("sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26")
UNSURE = ("sw140b_Coda_27", "sw143a_Coda_8")            # caller marks doubted in earlier work


def undisputed(rec):
    """Drop codas credited to the wearer on two tags of one date (gaps within 2 ms)."""
    own = defaultdict(list)
    for (tag, _), two in rec.items():
        for s, e, g, x in two[0]:
            own[tag[:5], len(g)].append((tag, np.array(g)))
    twice = lambda tag, g: any(t != tag and np.abs(h - g).max() <= 0.002 for t, h in own[tag[:5], len(g)])
    return {k: ([(s, e, x) for s, e, g, x in two[0] if not twice(k[0], g)],
                [(s, e, x) for s, e, g, x in two[1]]) for k, two in rec.items()}


def s19a(path):
    """{(tag, recording): (wearer codas, other codas)} and the gaps of every type."""
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA["s19a"]:
        raise SystemExit("S19A: checksum mismatch")
    rec, shape = defaultdict(lambda: ([], [])), defaultdict(list)
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        n = int(float(r["nClicks"]))
        g = [float(r["ICI%d" % k]) for k in range(1, min(n, 41))]
        if r["Focal"] not in ("0.0", "1.0") or n < 3 or len(g) != n - 1 or min(g) <= 0:
            continue
        s, x = float(r["TsTo"]), r["guy_coda_type"]
        rec[r["Tag"], r["REC"]][r["Focal"] == "0.0"].append((s, s + sum(g), g, x))
        shape[x].append(g)
    return undisputed(rec), dict(shape)


def s04(folder, shape):
    """The same for the May 2018 sheets, which name no types: each coda gets the
    S19A type with the nearest mean gaps among types of its length."""
    import xlrd
    mean = defaultdict(list)
    for x, v in shape.items():
        for n in {len(g) for g in v}:
            same = [g for g in v if len(g) == n]
            if len(same) >= 5:
                mean[n].append((x, np.mean(same, 0)))
    rec = {}
    for f in sorted(glob.glob(os.path.join(folder, "*.xls"))):
        name = os.path.basename(f)[:-4]
        s, two = xlrd.open_workbook(f).sheet_by_index(0), ([], [])
        for i in range(1, s.nrows):
            v = s.row_values(i)
            t = [x for x in v[4:] if isinstance(x, float)]
            if v[1] not in (0.0, 1.0) or len(t) < 3 or min(np.diff(t)) <= 0:
                continue
            g = np.diff(t)
            near = min(mean[len(g)], key=lambda m: np.sum((m[1] - g) ** 2), default=("%d clicks" % len(t), 0))
            two[v[1] == 0.0].append((t[0], t[-1], g, near[0]))
        rec[name[:6], name] = two
    if len(rec) != 30:                                      # five are read only to find doubles
        raise SystemExit("S04: %d sheets found, 30 needed" % len(rec))
    return {k: v for k, v in undisputed(rec).items() if k[1] not in SECOND_VIEWS + UNSURE}
