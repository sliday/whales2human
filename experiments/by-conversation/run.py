"""T-1530 and the Dominica row of T-1751 with a conversation in place of a file. Plan: plan.md

python3 -I experiments/by-conversation/run.py S01_dialogues.csv S19A_retagged.csv [--check] [--callers] > experiments/by-conversation/output.txt
--check runs the separate count of T-1530 instead. --callers leaves the files whole and gives every number but 1, the wearer,
a new caller in each conversation (output in callers.txt). Both together: that count with these numbers (check-callers.txt). Needs NumPy.
"""
import collections
import contextlib
import csv
import hashlib
import importlib.util
import io
import os
import pathlib
import sys
import tempfile

import numpy as np

SHA = ["1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"]
here = pathlib.Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, here / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def table(path, digest):
    raw = pathlib.Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest, "unexpected input file"
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


calls, marks = table(sys.argv[1], SHA[0]), table(sys.argv[2], SHA[1])
tags = collections.defaultdict(list)
for m in marks:
    tags[m["Tag"].lower()].append((float(m["TsTo"]), int(float(m["Bout"])), int(float(m["nClicks"]))))
spans = {}
for tag, rows in tags.items():
    for t, b, _ in rows:
        low, high = spans.get((tag, b), (t, t))
        spans[tag, b] = min(low, t), max(high, t)
lost, files = 0, collections.defaultdict(list)
for i, c in enumerate(calls):
    tag, t = c["REC"][:6], float(c["TsTo"]) - (7446.3 if c["REC"][:6] == "sw133a" else 0)
    near = [(n != int(c["nClicks"]), abs(u - t), b) for u, b, n in tags[tag] if abs(u - t) < (.1 if tag == "sw133a" else .002)]
    lost += not near
    c["talk"] = min(near)[2] if near else min((max(a - t, t - z, 0), b) for (g, b), (a, z) in spans.items() if g == tag)[1]
    files[c["REC"]].append(i)


def cut(rng=None):
    """The table with REC = file:conversation. With rng the cuts of each file are turned to other calls."""
    out = [dict(c) for c in calls]
    for rec, idx in files.items():
        idx = sorted(idx, key=lambda i: float(calls[i]["TsTo"]))
        cuts = [k for k in range(1, len(idx)) if calls[idx[k]]["talk"] != calls[idx[k - 1]]["talk"]]
        if rng is None:
            for i in idx:
                out[i]["REC"] = f"{rec}:{calls[i]['talk']}"
        elif cuts:
            s, part = rng.integers(3, len(idx) - 3), 0
            new = {(k + s) % len(idx) for k in cuts}
            for k, i in enumerate(idx):
                part += k in new
                out[i]["REC"] = f"{rec}:{part}"
    return out


def renamed():
    """The table with file names as they are and numbers that hold inside one conversation only. Number 1 is the wearer."""
    out = [dict(c) for c in calls]
    for rec, idx in files.items():
        if len({calls[i]["talk"] for i in idx}) > 1:
            for i in idx:
                if int(float(calls[i]["Whale"])) != 1:
                    out[i]["Whale"] = str(1000 * (calls[i]["talk"] + 1) + int(float(calls[i]["Whale"])))
    return out


def text(rows):
    f = io.StringIO()
    w = csv.DictWriter(f, [k for k in rows[0] if k != "talk"], extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()


@contextlib.contextmanager
def file(rows):
    f = tempfile.NamedTemporaryFile(suffix=".csv", delete=False)
    f.write(text(rows))
    f.close()
    try:
        yield f.name
    finally:
        os.unlink(f.name)


many = {r: len({calls[i]["talk"] for i in idx}) for r, idx in files.items()}
if "--check" in sys.argv:
    with file(renamed() if "--callers" in sys.argv else cut()) as path:
        sys.argv = ["call_memory_check", path]
        load("call_memory_check")
    raise SystemExit
print(f"{len(calls)} calls, {lost} without a row in S19A; files with more than one conversation: { {r: n for r, n in many.items() if n > 1} }")

memory = load("call_memory")
new = "--callers" in sys.argv
changed, label = (renamed(), "numbers by conversation, files whole") if new else (cut(), "by conversation")
print(f"\nT-1530 {label}")
with file(changed) as path:
    memory.SHA = hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
    sys.argv = ["call_memory", "--dialogues", path, "--turns", "400"]
    memory.main()
gains = []
for seed in range(0 if new else 40):
    with file(cut(np.random.default_rng(seed))) as path:
        memory.SHA = hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
        rows = memory.load(path)
    s, _ = memory.held_out(memory.losses(memory.Layout(rows), [r["kind"] for r in rows], ("last", "none", "T")))
    gains.append([(s["none"] - s["T"]).mean(), (s["last"] - s["T"]).mean()])
for name, g in zip(("P1", "P2"), np.sort(gains, 0).T) if gains else ():
    print(f"{name} with as many cuts elsewhere, 40 draws: mean {g.mean():+.4f}, from {g[0]:+.4f} to {g[-1]:+.4f}")

print("\nT-1751, Dominica")
arrow = load("order_arrow")
for name, rows in (("by file", calls), (label, changed)):
    arrow.read = lambda path, which: rows
    blocks = arrow.dominica(None)
    a = arrow.Arrow(blocks)
    x, p, q, _ = a.test(10000, np.random.default_rng(1))
    print(f"{name}: {len(blocks)} blocks, {sum(k[4].sum() for k in a.parts):.0f} unlike neighbors, {50 + 50 * x:.1f}% right, chance up to {50 + 50 * q:.1f}%, p {p:.4f}")
