"""Check each issued S19A locator and refit the main comparison by IRLS."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path

import numpy as np


def focal(row):
    return Decimal(row["Focal"] or -1)


def gaps(row):
    return [Decimal(row[f"ICI{k}"]) for k in (1, 2)]


def irls(features, labels, dates, out):
    weights = np.array([1 / Counter(dates)[d] for d in dates])
    mean = (weights @ features) / sum(weights)
    variance = weights @ ((features - mean) ** 2) / sum(weights)
    scale = np.where(variance < 1e-24, 1, np.sqrt(variance))
    design = np.concatenate([np.ones((len(features), 1)), (features - mean) / scale], axis=1)
    test = np.concatenate([np.ones((len(out), 1)), (out - mean) / scale], axis=1)
    prior = np.eye(design.shape[1])[1:]
    beta = np.zeros(design.shape[1])
    for _ in range(40):
        linear = design @ beta
        prob = 1 / (1 + np.exp(-np.clip(linear, -30, 30)))
        var = prob * (1 - prob)
        weighted = np.sqrt(var * weights)
        adjusted = (linear + (labels - prob) / var) * weighted
        matrix = np.vstack([design * weighted[:, None], prior])
        new_beta, *_ = np.linalg.lstsq(matrix, np.r_[adjusted, np.zeros(len(prior))], rcond=None)
        if np.max(np.abs(new_beta - beta)) < 1e-10:
            beta = new_beta
            break
        beta = new_beta
    return 1 / (1 + np.exp(-np.clip(test @ beta, -30, 30)))


def verify(retag, path):
    data = Path(retag).read_bytes()
    assert hashlib.sha256(data).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    raw = dict(enumerate(csv.DictReader(data.decode("utf-8-sig").splitlines()), 2))
    audit = json.loads(Path(path).read_text(encoding="utf-8"))
    issued = audit["issued"]
    parsed = {line: Decimal(row["TsTo"]) for line, row in raw.items()}
    by_view = defaultdict(list)
    for line, row in raw.items():
        by_view[row["Tag"], row["REC"]].append(line)
    tgt = Counter()
    for r in issued:
        line = r["cue"]
        tag, rec, bout, role = r["key"]
        row = raw[line]
        past_a, b0, b1 = r["history"]
        source_rec = row["REC"]
        assert tag == row["Tag"] and (rec == source_rec or source_rec == "sw061b00")
        assert bout == row["Bout"] and role == Decimal(row["Whale"]) and focal(row) == 0
        decision = parsed[line] + sum(gaps(row)) + Decimal(".100")
        assert abs(float(decision) - r["at"]) < 1e-8
        got = all(Decimal(".8") * ref - Decimal("1e-9") <= now <= Decimal("1.25") * ref + Decimal("1e-9")
                  for now, ref in zip(gaps(row), gaps(raw[past_a])))
        assert got == bool(r["repeat"])
        assert parsed[b0] < parsed[b1] < parsed[line]
        assert focal(raw[b0]) == focal(raw[b1]) == 1
        assert all(raw[p]["Tag"] == tag and raw[p]["Bout"] == bout
                   for p in (past_a, b0, b1))
        if r["target"] is not None:
            target = r["next"]
            assert raw[target]["Bout"] == bout and (focal(raw[target]) == 1) == bool(r["target"])
            assert Decimal("1e-9") < parsed[target] - decision <= Decimal("4.000000001")
            assert not any(decision + Decimal("1e-9") < parsed[other] < parsed[target]
                           for other in by_view[tag, source_rec]) or source_rec == "sw061b00"
        tgt[r["repeat"], r["target"]] += 1
    print("locator tally (cue, target):", dict(tgt))
    return issued, audit["probabilities"]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("retag")
    ap.add_argument("audit")
    args = ap.parse_args()
    issued, stored = verify(args.retag, args.audit)
    rows = [r for r in issued if r["target"] is not None]
    x, y, date = (np.array([r[k] for r in rows]) for k in ("x", "target", "day"))
    full = np.column_stack([x, [r["repeat"] for r in rows]])
    scores = []
    for day in sorted(set(date)):
        test = date == day
        if len(set(y[~test])) != 2:
            continue
        expected = np.array([stored[str(r["cue"])] for r in rows if r["day"] == day])
        fit = np.column_stack([irls(m[~test], y[~test], date[~test], m[test]) for m in (x, full)])
        assert np.allclose(fit, expected, rtol=0, atol=1e-8), day
        pair = np.mean((fit - y[test, None]) ** 2, axis=0)
        scores.append(pair)
        print(day, *pair)
    if scores:
        a, b = np.mean(scores, axis=0)
        print("verified Brier base/full/gain", a, b, a - b)


if __name__ == "__main__":
    main()
