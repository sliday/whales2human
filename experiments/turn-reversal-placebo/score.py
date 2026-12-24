#!/usr/bin/env python3
"""T-103 state-matched pseudo-issue audit. Inputs remain external."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import turn_reversal as t103

SCALES = np.array([1.0, 1.0, 0.25, 20.0, 50.0, 20.0])


def sensor(path, stop):
    d = loadmat(path, squeeze_me=True, variable_names=["fs", "head", "roll", "pitch", "p"])
    if float(d["fs"]) != 10:
        raise ValueError(f"wrong sampling rate: {path.name}")
    return np.stack([d[k][:10 * (stop - 30)] for k in ("head", "roll", "pitch", "p")])


def movement(head, roll, pitch, pressure, i):
    a, b, _ = t103.steps(head, i)
    direction = float(np.sign(b))
    return np.array([abs(a), abs(b), direction * np.sin(roll[i-5:i]).mean(),
                     np.degrees(pitch[i-5:i].mean()), pressure[i-1],
                     pressure[i-1] - pressure[i-41]])


def candidate(tick, marks, sensors, real):
    head, roll, pitch, pressure = sensors
    i = tick
    if i < 45 or i + 40 > len(head) or not np.isfinite(sensors[:, i-45:i+40]).all():
        return None
    if abs(pitch[i-45:i]).max() > np.pi / 3:
        return None
    first, second, _ = t103.steps(head, i)
    if min(abs(first), abs(second)) < 1 or first * second <= 0:
        return None
    sec = i / 10
    if any(sec - 10.0 <= m.start <= sec + 4.0 for m in marks):
        return None
    if any(i < c.tick + 40 and c.tick < i + 40 for c in real):
        return None
    v = movement(head, roll, pitch, pressure, i)
    direction = np.sign(second)
    now = np.exp(1j * head[i-5:i]).mean()
    later = np.exp(1j * head[i+35:i+40]).mean()
    y = float(direction * t103.change(now, later) <= -3)
    return {"tick": i, "state": v, "y": y}


def match(real, candidates):
    used = []
    pairs = []
    unmatched = []
    for c in sorted(real, key=lambda z: (z.tick, z.row)):
        eligible = []
        state_eligible = []
        for p in candidates:
            delta = np.abs((p["state"] - np.array(c.features[:6])) / SCALES)
            if np.max(delta) <= 0.5:
                item = (float(delta.sum()), p["tick"], p, delta)
                state_eligible.append(item)
                if not any(abs(p["tick"] - q) < 40 for q in used):
                    eligible.append(item)
        if not eligible:
            reason = ("all state-eligible pseudo controls were already taken under 40-tick spacing"
                      if state_eligible else "no pseudo candidate within frozen state caliper")
            unmatched.append({"tag": c.tag, "s19a_row": c.row, "real_tick": c.tick, "reason": reason})
            continue
        _, _, p, delta = min(eligible, key=lambda x: (x[0], x[1]))
        used.append(p["tick"])
        pairs.append((c, p, delta))
    return pairs, unmatched


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("calls", type=Path)
    ap.add_argument("tags", type=Path)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--out", type=Path, default=Path(__file__).with_name("result.json"))
    a = ap.parse_args()
    real = t103.load(argparse.Namespace(calls=a.calls, tags=a.tags, details=False), t103.DEV)
    by_tag = t103.groups(real)
    marks = t103.read_marks(a.calls, {"sw" + k[3:] for k in t103.DEV})
    pairs = []
    unmatched = []
    for key, stop in t103.DEV.items():
        tag = "sw" + key[3:]
        path = a.tags / f"sw{key}prh10.mat"
        s = sensor(path, stop)
        actual = [real[i] for i in by_tag.get(tag, [])]
        ps = []
        for tick in range(50, len(s[0]) - 40, 10):
            p = candidate(tick, marks[tag], s, actual)
            if p is not None:
                ps.append(p)
        matched, missed = match(actual, ps)
        pairs.extend(matched)
        unmatched.extend(missed)

    if not pairs:
        raise SystemExit("no matched pseudo-issues; audit inconclusive")
    actual = [x[0] for x in pairs]
    x = np.asarray([c.features for c in real], dtype=float)
    y = np.asarray([float(c.reversal) for c in real])
    dates = t103.groups(real)
    pbase_all = t103.crossfit(x[:, :-1], y, dates)
    pcue_all = t103.crossfit(x, y, dates)
    index = {(c.tag, c.row, c.tick): j for j, c in enumerate(real)}

    rows = []
    bydate = {}
    real_with_prior = 0
    for j, (c, pseudo, delta) in enumerate(pairs):
        k = index[(c.tag, c.row, c.tick)]
        yr, yp = float(c.reversal), pseudo["y"]
        source = next(m for m in marks[c.tag] if m.row == c.row)
        prior_call = any(m.row != c.row and source.start-10 <= m.start < source.start for m in marks[c.tag])
        real_with_prior += int(prior_call)
        dr = (yr-pbase_all[k])**2 - (yr-pcue_all[k])**2
        dp = (yp-pbase_all[k])**2 - (yp-pcue_all[k])**2
        rows.append({"tag": c.tag, "s19a_row": c.row, "real_tick": c.tick,
                     "pseudo_tick": pseudo["tick"], "real_y": int(yr), "pseudo_y": int(yp),
                     "p": float(pbase_all[k]), "q": float(pcue_all[k]), "real_saving": float(dr),
                     "pseudo_saving": float(dp), "contrast": float(dr-dp),
                     "match_distance": float(delta.sum()), "cue": float(c.features[-1])})
    for tag in dict.fromkeys(r["tag"] for r in rows):
        rr = [r for r in rows if r["tag"] == tag]
        bydate[tag] = {"n": len(rr), "real_reversals": sum(r["real_y"] for r in rr),
                       "pseudo_reversals": sum(r["pseudo_y"] for r in rr),
                       "G_real": float(np.mean([r["real_saving"] for r in rr])),
                       "G_pseudo": float(np.mean([r["pseudo_saving"] for r in rr])),
                       "C": float(np.mean([r["contrast"] for r in rr]))}
    def equal(key, keep=None):
        ds = [v[key] for tag, v in bydate.items() if keep is None or tag != keep]
        return float(np.mean(ds)) if ds else None
    Lreal = float(np.mean([np.mean([(r["real_y"]-r["p"])**2 for r in rows if r["tag"] == tag]) for tag in bydate]))
    Lpseudo = float(np.mean([np.mean([(r["pseudo_y"]-r["p"])**2 for r in rows if r["tag"] == tag]) for tag in bydate]))
    real_rev = sum(r["real_y"] for r in rows)
    pseudo_rev = sum(r["pseudo_y"] for r in rows)
    supported = len(rows) >= 60 and len(bydate) >= 4 and min(real_rev, len(rows)-real_rev, pseudo_rev, len(rows)-pseudo_rev) >= 10
    c_drop = equal("C", "sw106a")
    omission = {tag: equal("C", tag) for tag in bydate}
    if not supported:
        verdict = "inconclusive: matched sample lacks 10 cases of each outcome on both sides"
    elif equal("G_real")/Lreal >= .02 and equal("C") > 0 and c_drop > 0:
        verdict = "candidate: all frozen gates pass"
    else:
        verdict = "failed: at least one frozen gate did not pass"
    result = {"id": "T-103 state-matched pseudo-issue audit / PR #1918", "n_pairs": len(rows),
              "n_original_T103": len(real), "n_unmatched_real": len(real)-len(rows),
              "unmatched_real": unmatched,
              "n_dates": len(bydate), "real_reversals": real_rev, "pseudo_reversals": pseudo_rev,
              "real_with_prior_annotated_coda_10s": real_with_prior,
              "pseudo_with_prior_annotated_coda_10s": 0, "C_without_each_date": omission,
              "supported": supported, "verdict": verdict, "by_date": bydate,
              "L_real": Lreal, "A_real": Lreal-equal("G_real"), "G_real": equal("G_real"),
              "L_pseudo": Lpseudo, "A_pseudo": Lpseudo-equal("G_pseudo"), "G_pseudo": equal("G_pseudo"),
              "relative_G_real": equal("G_real") / Lreal,
              "C": equal("C"), "C_without_2014-04-16": c_drop, "rows": rows}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_bytes((json.dumps(result, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    print(json.dumps({k: v for k, v in result.items() if k not in ("rows", "unmatched_real")}, indent=2))
    if a.details:
        for r in rows:
            print(r)


if __name__ == "__main__":
    main()
