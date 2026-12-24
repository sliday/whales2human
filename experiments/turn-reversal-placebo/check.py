#!/usr/bin/env python3
"""Independent source-locator and arithmetic check for result.json."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy.io import loadmat

DEV = {"sw106a": ("sw14_106aprh10.mat", 30655), "sw114b": ("sw14_114bprh10.mat", 23390),
       "sw119b": ("sw14_119bprh10.mat", 31620), "sw061b": ("sw15_061bprh10.mat", 26830),
       "sw078a": ("sw15_078aprh10.mat", 35600), "sw085a": ("sw15_085aprh10.mat", 34260),
       "sw090b": ("sw15_090bprh10.mat", 32485)}
SCALES = np.array([1.0, 1.0, .25, 20.0, 50.0, 20.0])
TOL = .002 + 1e-10


def angular(a, b):
    return float(np.angle(b * a.conjugate(), deg=True))


def h(head, end):
    return np.exp(1j * head[end-5:end]).mean()


def state(data, i):
    head, roll, pitch, pressure = data
    a, b = angular(h(head, i-40), h(head, i-20)), angular(h(head, i-20), h(head, i))
    d = np.sign(b)
    return np.array([abs(a), abs(b), d*np.sin(roll[i-5:i]).mean(),
                     np.degrees(pitch[i-5:i].mean()), pressure[i-1], pressure[i-1]-pressure[i-41]]), d


def outcome(data, i, direction):
    head = data[0]
    return int(direction * angular(h(head, i), h(head, i+40)) <= -3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("calls", type=Path)
    ap.add_argument("tags", type=Path)
    ap.add_argument("result", type=Path, nargs="?", default=Path(__file__).with_name("result.json"))
    args = ap.parse_args()
    manifest = {f: s for s, f in (line.split() for line in (Path(__file__).parents[1]/"inputs.sha256").read_text().splitlines() if line.strip())}
    retag_hash = hashlib.file_digest(args.calls.open("rb"), "sha256").hexdigest()
    assert retag_hash == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    rows = {}
    marks = {tag: [] for tag in DEV}
    with args.calls.open("r", encoding="utf-8-sig", newline="") as f:
        for lineno, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"]
            if tag not in marks:
                continue
            start = float(r["TsTo"])
            focal, whale = float(r["Focal"]), int(r["Whale"])
            gaps = []
            for k in (1, 2):
                v = float(r[f"ICI{k}"] or "nan")
                if not math.isfinite(v) or v <= 0:
                    break
                gaps.append(v)
            m = {"row": lineno, "start": start, "focal": focal, "whale": whale, "gaps": gaps}
            marks[tag].append(m)
            rows[(tag, lineno)] = m
    result = json.loads(args.result.read_text(encoding="utf-8"))
    assert result["n_pairs"] == len(result["rows"])
    seen_pseudo = {}
    real_ticks = {}
    prior_call_count = 0
    for tag in DEV:
        file, stop = DEV[tag]
        path = args.tags/file
        expected = manifest["S06/"+file]
        actual = hashlib.file_digest(path.open("rb"), "sha256").hexdigest()
        assert actual == expected, (file, actual, expected)
        d = loadmat(path, squeeze_me=True, variable_names=["fs", "head", "roll", "pitch", "p"])
        assert float(d["fs"]) == 10
        s = np.stack([d[k][:10*(stop-30)] for k in ("head", "roll", "pitch", "p")])
        tagname = tag
        rtag = [r for r in result["rows"] if r["tag"] == tagname]
        reals = [r["real_tick"] for r in rtag]
        real_ticks[tagname] = reals
        for r in rtag:
            m = rows[(tagname, r["s19a_row"])]
            assert m["focal"] == 0 and m["whale"] > 1 and len(m["gaps"]) == 2
            prior_call_count += int(any(m2["row"] != m["row"] and m["start"]-10 <= m2["start"] < m["start"] for m2 in marks[tagname]))
            issue = math.ceil(10*(m["start"]+sum(m["gaps"])) + .2 - 1e-9)
            assert issue == r["real_tick"]
            cue = max(-1, min(1, math.log(m["gaps"][0]/m["gaps"][1])))
            assert abs(cue-r["cue"]) < 1e-12
            v, sign = state(s, issue)
            assert outcome(s, issue, sign) == r["real_y"]
            p = issue/10
            pseudo = r["pseudo_tick"]
            assert pseudo % 10 == 0 and pseudo + 40 <= len(s[0])
            ptime = pseudo/10
            assert all(not ptime-10 <= m2["start"] <= ptime+4 for m2 in marks[tagname])
            assert not any(pseudo < x+40 and x < pseudo+40 for x in reals)
            pv, psign = state(s, pseudo)
            assert outcome(s, pseudo, psign) == r["pseudo_y"]
            delta = np.abs((pv-v)/SCALES)
            assert np.max(delta) <= .5 and abs(delta.sum()-r["match_distance"]) < 1e-9
            prev = seen_pseudo.setdefault(tagname, [])
            assert all(abs(pseudo-x) >= 40 for x in prev)
            prev.append(pseudo)
    # Independently aggregate from row locators and reported frozen probabilities.
    bydate = {}
    for tag in DEV:
        rr = [r for r in result["rows"] if r["tag"] == tag]
        if not rr:
            continue
        bydate[tag] = {
            "G_real": np.mean([(r["real_y"]-r["p"])**2-(r["real_y"]-r["q"])**2 for r in rr]),
            "G_pseudo": np.mean([(r["pseudo_y"]-r["p"])**2-(r["pseudo_y"]-r["q"])**2 for r in rr]),
            "C": np.mean([((r["real_y"]-r["p"])**2-(r["real_y"]-r["q"])**2)-((r["pseudo_y"]-r["p"])**2-(r["pseudo_y"]-r["q"])**2) for r in rr])}
    for k in ("G_real", "G_pseudo", "C"):
        v = float(np.mean([d[k] for d in bydate.values()]))
        assert abs(v-result[k]) < 1e-12, (k, v, result[k])
    without = float(np.mean([v["C"] for tag, v in bydate.items() if tag != "sw106a"]))
    assert abs(without-result["C_without_2014-04-16"]) < 1e-12
    for tag in bydate:
        omission = float(np.mean([v["C"] for other, v in bydate.items() if other != tag]))
        assert abs(omission-result["C_without_each_date"][tag]) < 1e-12
    assert len(result["rows"]) == 77 and len(bydate) == 5
    assert prior_call_count == result["real_with_prior_annotated_coda_10s"]
    assert result["pseudo_with_prior_annotated_coda_10s"] == 0
    assert result["real_with_prior_annotated_coda_10s"] == 72
    assert result["n_unmatched_real"] == 245 and len(result["unmatched_real"]) == 245
    for row in (917, 1324):
        miss = next(r for r in result["unmatched_real"] if r["s19a_row"] == row)
        assert "already taken" in miss["reason"]
    print(f"Independent source and arithmetic check passed: {len(result['rows'])} matched cases, {len(bydate)} dates, labels/matches/losses agree.")


if __name__ == "__main__":
    main()
