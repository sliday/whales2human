"""Independent verifier for experiments/tempo-agreement-scale (stdlib only).

Recomputes S01 and S19A kept call counts, four-scale kind-centered and
same-kind-only tempo distances, step_moment, step_episode, moment_share,
leave-one-day-out bounds, and within-episode permutation p-values without
importing score.py.

Usage:
    python3 -I experiments/tempo-agreement-scale/check.py \
        "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
"""
from __future__ import annotations

import csv
import hashlib
import math
import random
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DAY_RE = re.compile(r"^(sw\d+)", re.IGNORECASE)


def pfloat(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def kind_of(nc: int, gaps: list[float]) -> tuple[int, tuple[bool, ...]]:
    med = statistics.median(gaps)
    return (nc, tuple(g > 1.5 * med for g in gaps))


def load_s01(path: Path) -> list[tuple[str, str, str, float, tuple, float]]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == S01_SHA
    seen: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    out = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rec = (r.get("REC") or "").strip()
            w = (r.get("Whale") or "").strip()
            t = pfloat(r.get("TsTo"))
            md = DAY_RE.match(rec)
            nc_f = pfloat(r.get("nClicks"))
            if not rec or not w or w.lower() in {"na", "#n/a"} or t is None or not md or nc_f is None or int(nc_f) != nc_f or int(nc_f) < 3:
                continue
            nc = int(nc_f)
            gaps = [pfloat(r.get(f"ICI{k}")) for k in range(1, nc)]
            if any(g is None or g < 0.015 for g in gaps):
                continue
            gvals = [float(g) for g in gaps]
            if any(max(abs(a - b) for a, b in zip(gvals, prev)) <= 0.002 for prev in seen[(rec, nc)]):
                continue
            seen[(rec, nc)].append(gvals)
            out.append((md.group(1).lower(), rec, w, t, kind_of(nc, gvals), math.log(sum(gvals) / len(gvals))))
    return out


TAG_RE = re.compile(r"^(sw\d+[a-z])", re.IGNORECASE)


def load_s01_cross_tag_dedup(path: Path) -> list[tuple[str, str, str, float, tuple, float]]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == S01_SHA
    seen_rec: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    seen_day: dict[tuple[str, int], list[tuple[str, list[float]]]] = defaultdict(list)
    out = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rec = (r.get("REC") or "").strip()
            w = (r.get("Whale") or "").strip()
            t = pfloat(r.get("TsTo"))
            md = DAY_RE.match(rec)
            nc_f = pfloat(r.get("nClicks"))
            if not rec or not w or w.lower() in {"na", "#n/a"} or t is None or not md or nc_f is None or int(nc_f) != nc_f or int(nc_f) < 3:
                continue
            nc = int(nc_f)
            gaps = [pfloat(r.get(f"ICI{k}")) for k in range(1, nc)]
            if any(g is None or g < 0.015 for g in gaps):
                continue
            gvals = [float(g) for g in gaps]
            if any(max(abs(a - b) for a, b in zip(gvals, prev)) <= 0.002 for prev in seen_rec[(rec, nc)]):
                continue
            seen_rec[(rec, nc)].append(gvals)
            day = md.group(1).lower()
            mt = TAG_RE.match(rec)
            tag = mt.group(1).lower() if mt else rec.lower()
            if any(pt != tag and max(abs(a - b) for a, b in zip(gvals, pg)) <= 0.002 for pt, pg in seen_day[(day, nc)]):
                continue
            seen_day[(day, nc)].append((tag, gvals))
            out.append((day, rec, w, t, kind_of(nc, gvals), math.log(sum(gvals) / len(gvals))))
    return out


def load_s19a(path: Path) -> list[tuple[str, str, str, float, tuple, float]]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == S19A_SHA
    raw = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            tag = (r.get("Tag") or "").strip()
            w = (r.get("Whale") or "").strip()
            t = pfloat(r.get("TsTo"))
            bout = (r.get("Bout") or "").strip()
            rec = (r.get("REC") or "").strip()
            nc_f = pfloat(r.get("nClicks"))
            if not tag or not w or w.lower() in {"na", "#n/a"} or t is None or nc_f is None or int(nc_f) != nc_f or int(nc_f) < 3:
                continue
            nc = int(nc_f)
            gaps = [pfloat(r.get(f"ICI{k}")) for k in range(1, nc)]
            if any(g is None or g < 0.015 for g in gaps):
                continue
            gvals = [float(g) for g in gaps]
            day = tag[:-1].lower() if len(tag) >= 2 and tag[-1].isalpha() else tag.lower()
            ep = f"{tag}:{bout}" if bout else (rec or tag)
            raw.append((day, tag, ep, w, t, nc, gvals))
    by_dn: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, item in enumerate(raw):
        by_dn[(item[0], item[5])].append(i)
    dups: set[int] = set()
    for idxs in by_dn.values():
        for a in range(len(idxs)):
            ia = idxs[a]
            for b in range(a + 1, len(idxs)):
                ib = idxs[b]
                if raw[ia][1] != raw[ib][1] and max(abs(x - y) for x, y in zip(raw[ia][6], raw[ib][6])) <= 0.002:
                    dups.add(ia)
                    dups.add(ib)
    return [
        (d, ep, w, t, kind_of(nc, gvals), math.log(sum(gvals) / len(gvals)))
        for i, (d, _tag, ep, w, t, nc, gvals) in enumerate(raw)
        if i not in dups
    ]


def check_corpus(rows: list[tuple[str, str, str, float, tuple, float]], same_kind: bool = False) -> tuple[int, float, float, float, float, float, float]:
    by_k: dict[tuple, list[float]] = defaultdict(list)
    for item in rows:
        by_k[item[4]].append(item[5])
    km = {k: sum(v) / len(v) for k, v in by_k.items()}
    vals = [item[5] if same_kind else (item[5] - km[item[4]]) for item in rows]

    by_ep: dict[str, list[int]] = defaultdict(list)
    by_day: dict[str, list[int]] = defaultdict(list)
    for i, item in enumerate(rows):
        by_ep[item[1]].append(i)
        by_day[item[0]].append(i)

    day_recs: dict[str, list[tuple[float, float, float, float]]] = defaultdict(list)
    elig_neighbors: list[tuple[str, int, list[int], list[int]]] = []
    for ep, idxs in by_ep.items():
        day = rows[idxs[0]][0]
        for i in idxs:
            _, _, wi, ti, ki, _ = rows[i]
            vi = vals[i]
            m_idx = [j for j in idxs if j != i and rows[j][2] != wi and (not same_kind or rows[j][4] == ki) and 0.0 < ti - rows[j][3] <= 5.0]
            e_idx = [j for j in idxs if j != i and rows[j][2] != wi and (not same_kind or rows[j][4] == ki) and abs(ti - rows[j][3]) > 15.0]
            if not m_idx or not e_idx:
                continue
            other_ep = [vals[j] for j in by_day[day] if rows[j][1] != ep and (not same_kind or rows[j][4] == ki)]
            other_day = [vals[j] for j in range(len(rows)) if rows[j][0] != day and (not same_kind or rows[j][4] == ki)]
            if not other_ep or not other_day:
                continue
            dm = sum(abs(vi - vals[j]) for j in m_idx) / len(m_idx)
            de = sum(abs(vi - vals[j]) for j in e_idx) / len(e_idx)
            dd = sum(abs(vi - v) for v in other_ep) / len(other_ep)
            do = sum(abs(vi - v) for v in other_day) / len(other_day)
            day_recs[day].append((dm, de, dd, do))
            elig_neighbors.append((day, i, m_idx, e_idx))

    days = sorted(day_recs)
    nd = len(days)
    d_mom = sum(sum(x[0] for x in day_recs[d]) / len(day_recs[d]) for d in days) / nd
    d_ep = sum(sum(x[1] for x in day_recs[d]) / len(day_recs[d]) for d in days) / nd
    d_day = sum(sum(x[2] for x in day_recs[d]) / len(day_recs[d]) for d in days) / nd
    d_oth = sum(sum(x[3] for x in day_recs[d]) / len(day_recs[d]) for d in days) / nd
    step_mom = d_ep - d_mom
    step_ep = d_day - d_ep
    share = step_mom / (d_oth - d_mom)
    lodo_min = min(
        sum(sum(x[1] - x[0] for x in day_recs[d]) / len(day_recs[d]) for d in days if d != drop) / (nd - 1)
        for drop in days
    )

    # Independent permutation check (seed 99, 199 draws)
    groups: dict[tuple, list[int]] = defaultdict(list)
    for i, item in enumerate(rows):
        groups[(item[1], item[2], item[4]) if same_kind else (item[1], item[2])].append(i)
    pgroups = [g for g in groups.values() if len(g) > 1]
    rng = random.Random(99)
    pvals = list(vals)
    ge = 0
    for _ in range(199):
        for g in pgroups:
            sh = [vals[i] for i in g]
            rng.shuffle(sh)
            for idx, v in zip(g, sh):
                pvals[idx] = v
        ds: dict[str, float] = defaultdict(float)
        dc: dict[str, int] = defaultdict(int)
        for day, i, mi, ei in elig_neighbors:
            vi = pvals[i]
            ds[day] += (sum(abs(vi - pvals[j]) for j in ei) / len(ei)) - (sum(abs(vi - pvals[j]) for j in mi) / len(mi))
            dc[day] += 1
        if abs(sum(ds[d] / dc[d] for d in days) / nd) >= abs(step_mom) - 1e-12:
            ge += 1
    return len(elig_neighbors), step_mom, step_ep, d_oth, share, lodo_min, (ge + 1) / 200.0


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: check.py <sperm-whale-dialogues.csv> <dswp-2014-2016-retagged-maor-2025.csv>")
    s01 = load_s01(Path(sys.argv[1]))
    s01_ct = load_s01_cross_tag_dedup(Path(sys.argv[1]))
    s19a = load_s19a(Path(sys.argv[2]))
    assert len(s01) == 3774, len(s01)
    assert len(s01_ct) == 3428, len(s01_ct)
    assert len(s19a) == 3189, len(s19a)

    n1, sm1, se1, do1, sh1, lodo1, p1 = check_corpus(s01, same_kind=False)
    assert n1 == 2124 and abs(sm1 - 0.04781) < 1e-4 and abs(se1 - 0.12857) < 1e-4
    assert abs(do1 - 0.54271) < 1e-4 and abs(sh1 - 0.203) < 2e-3 and lodo1 > 0.035 and p1 <= 0.01
    n1s, sm1s, _, do1s, sh1s, lodo1s, p1s = check_corpus(s01, same_kind=True)
    assert n1s == 1125 and abs(sm1s - 0.06285) < 1e-4 and abs(do1s - 0.59910) < 1e-4 and abs(sh1s - 0.167) < 2e-3 and lodo1s > 0.045 and p1s <= 0.01

    n1c, sm1c, se1c, do1c, sh1c, lodo1c, p1c = check_corpus(s01_ct, same_kind=False)
    assert n1c == 1963 and abs(sm1c - 0.05228) < 1e-4 and abs(se1c - 0.13534) < 1e-4
    assert abs(do1c - 0.52032) < 1e-4 and abs(sh1c - 0.235) < 2e-3 and lodo1c > 0.035 and p1c <= 0.01
    n1cs, sm1cs, _, do1cs, sh1cs, lodo1cs, p1cs = check_corpus(s01_ct, same_kind=True)
    assert n1cs == 1014 and abs(sm1cs - 0.06536) < 1e-4 and abs(do1cs - 0.58408) < 1e-4 and abs(sh1cs - 0.181) < 2e-3 and lodo1cs > 0.045 and p1cs <= 0.01

    n2, sm2, se2, do2, sh2, lodo2, p2 = check_corpus(s19a, same_kind=False)
    assert n2 == 1799 and abs(sm2 - 0.06869) < 1e-4 and abs(se2 - 0.12017) < 1e-4
    assert abs(do2 - 0.49907) < 1e-4 and abs(sh2 - 0.311) < 2e-3 and lodo2 > 0.030 and p2 <= 0.01
    n2s, sm2s, _, do2s, sh2s, lodo2s, p2s = check_corpus(s19a, same_kind=True)
    assert n2s == 860 and abs(sm2s - 0.07364) < 1e-4 and abs(do2s - 0.55180) < 1e-4 and abs(sh2s - 0.215) < 2e-3 and lodo2s > 0.035 and p2s <= 0.01

    print(
        f"CHECK PASS: S01 kind_centered={sm1:+.5f} (cross-tag dedup={sm1c:+.5f}, share={sh1c:.3f}, p_indep={p1c:.3f}), "
        f"same_kind={sm1s:+.5f} (dedup={sm1cs:+.5f}); S19A kind_centered={sm2:+.5f} (share={sh2:.3f}, p_indep={p2:.3f}), same_kind={sm2s:+.5f}."
    )


if __name__ == "__main__":
    main()
