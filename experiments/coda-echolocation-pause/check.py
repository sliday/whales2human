"""Independent pure-Python (stdlib-only) checker for T-2415.

Built directly from experiments/coda-echolocation-pause/plan.md without importing
score.py, numpy, or pandas. Verifies SHA-256 digests, event counts, matched
control tiers, date-level excesses, and exact sign-flip p-values.

Run from repo root:
  python3 -I experiments/coda-echolocation-pause/check.py --data-dir "$D"
"""
from __future__ import annotations

import argparse
import bisect
import csv
import hashlib
import itertools
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED_SHA256 = {
    "S19A.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}

EXCLUDED = {"sw115b", "sw134a", "sw133b"}


def check_sha(path: Path, expected: str) -> None:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != expected:
        raise ValueError(f"SHA mismatch for {path.name}")


def norm_date(s: str) -> str:
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"
    p = s.split("-")
    if len(p[0]) == 4:
        return f"{int(p[0]):04d}-{int(p[1]):02d}-{int(p[2]):02d}"
    return f"{int(p[2]):04d}-{int(p[1]):02d}-{int(p[0]):02d}"


def score_window(ts: list[float], zs: list[float], t0: float, pre_s: float = 10.0, post_s: float = 10.0, min_pre: int = 4):
    i1 = bisect.bisect_right(ts, t0)
    i0 = bisect.bisect_left(ts, t0 - pre_s)
    w_pre = ts[i0:i1]
    z_pre = zs[i0:i1]
    if len(w_pre) < min_pre:
        return None
    gaps = [w_pre[k + 1] - w_pre[k] for k in range(len(w_pre) - 1)]
    if any(g < 0.25 or g > 2.50 for g in gaps) or (t0 - w_pre[-1]) > 2.0:
        return None
    pre_ici = statistics.median(gaps)
    z0 = z_pre[-1]
    dz0 = (z_pre[-1] - z_pre[0]) / (w_pre[-1] - w_pre[0]) if w_pre[-1] > w_pre[0] else math.nan

    i2 = bisect.bisect_right(ts, t0 + post_s)
    w_post = ts[i1:i2]
    seq = [w_pre[-1]] + w_post + [t0 + post_s]
    max_gap = max(seq[k + 1] - seq[k] for k in range(len(seq) - 1))
    pause = 1 if max_gap > max(2.5, 3.0 * pre_ici) else 0

    post_seq = [w_pre[-1]] + w_post
    valid = [post_seq[k + 1] - post_seq[k] for k in range(len(post_seq) - 1)]
    valid = [g for g in valid if 0.20 <= g <= 3.00]
    pace = math.log(statistics.median(valid) / pre_ici) if len(valid) >= 2 else None
    return pre_ici, z0, dz0, pause, pace


def exact_p(vals: list[float]) -> float:
    n = len(vals)
    obs = sum(vals) / n
    hits = 0
    for signs in itertools.product((-1.0, 1.0), repeat=n):
        if sum(v * s for v, s in zip(vals, signs)) / n >= obs - 1e-12:
            hits += 1
    return hits / (1 << n)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--compare-json", type=Path)
    args = ap.parse_args()

    for name, digest in EXPECTED_SHA256.items():
        check_sha(args.data_dir / name, digest)

    coda_date: dict[int, str] = {}
    with (args.data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            c = row.get("codaNUM2018", "").strip()
            if c and c.lower() != "nan":
                coda_date[int(float(c))] = norm_date(row["Date"])

    tag_all_codas: dict[str, list[float]] = defaultdict(list)
    tag_f0: dict[str, list[float]] = defaultdict(list)
    tag_date_votes: dict[str, Counter] = defaultdict(Counter)
    with (args.data_dir / "S19A.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            tag = row.get("Tag", "").strip()
            if not tag or tag in EXCLUDED:
                continue
            c = row.get("codaNUM2018", "").strip()
            if c and c.lower() != "nan":
                ci = int(float(c))
                if ci in coda_date:
                    tag_date_votes[tag][coda_date[ci]] += 1
            t_str = row.get("TsTo", "").strip()
            if not t_str or t_str.lower() == "nan":
                continue
            t0 = float(t_str)
            tag_all_codas[tag].append(t0)
            foc = row.get("Focal", "").strip()
            if foc in ("0", "0.0"):
                tag_f0[tag].append(t0)

    tag_dates = {t: cnt.most_common(1)[0][0] for t, cnt in tag_date_votes.items() if cnt}
    keep_tags = set(tag_all_codas.keys())

    clicks_raw: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with (args.data_dir / "clall.txt").open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) < 4:
                continue
            tname = p[2].strip('"')
            if not tname.startswith(("sw14_", "sw15_", "sw16_")):
                continue
            short = "sw" + tname.split("_")[1]
            if short not in keep_tags:
                continue
            sss = float(p[1])
            if short == "sw091a" and sss > 6432.0:
                sss -= 11.23
            z = float(p[3]) if p[3] != "NA" else math.nan
            clicks_raw[short].append((sss, z))

    by_date_p1: dict[str, list[float]] = defaultdict(list)
    by_date_p2: dict[str, list[float]] = defaultdict(list)
    n_events = 0
    n_p2 = 0
    tiers = Counter()

    for tag in sorted(clicks_raw):
        rows = sorted(clicks_raw[tag], key=lambda x: x[0])
        ts = [r[0] for r in rows]
        zs = [r[1] for r in rows]
        all_c = sorted(tag_all_codas[tag])

        evs = []
        for t0 in sorted(tag_f0[tag]):
            w = score_window(ts, zs, t0)
            if w is not None:
                evs.append((t0, w))
        if not evs:
            continue

        # Control grid every 10.0 s
        ctrls = []
        tc = ts[0] + 15.0
        t_max = ts[-1] - 15.0
        k = 0
        while tc <= t_max + 1e-9:
            idx = bisect.bisect_left(all_c, tc)
            dl = abs(tc - all_c[idx - 1]) if idx > 0 else math.inf
            dr = abs(all_c[idx] - tc) if idx < len(all_c) else math.inf
            if min(dl, dr) >= 60.0:
                cw = score_window(ts, zs, tc)
                if cw is not None:
                    ctrls.append(cw)
            k += 1
            tc = ts[0] + 15.0 + 10.0 * k

        d = tag_dates[tag]
        for _, (pre_ici, z0, dz0, pause, pace) in evs:
            m1 = [c for c in ctrls if abs(c[1] - z0) <= 50.0 and abs(c[2] - dz0) <= 0.40 and abs(math.log(c[0] / pre_ici)) <= 0.25]
            if len(m1) >= 5:
                sub, tier = m1, 1
            else:
                m2 = [c for c in ctrls if abs(c[1] - z0) <= 100.0 and abs(c[2] - dz0) <= 0.80 and abs(math.log(c[0] / pre_ici)) <= 0.40]
                if len(m2) >= 5:
                    sub, tier = m2, 2
                else:
                    m3 = [c for c in ctrls if abs(math.log(c[0] / pre_ici)) <= 0.40]
                    sub, tier = (m3, 3) if len(m3) >= 5 else (ctrls, 4)
            tiers[tier] += 1
            c_pause = sum(c[3] for c in sub) / len(sub)
            by_date_p1[d].append(pause - c_pause)
            n_events += 1
            if pace is not None:
                c_paces = [c[4] for c in sub if c[4] is not None]
                if c_paces:
                    by_date_p2[d].append(pace - (sum(c_paces) / len(c_paces)))
                    n_p2 += 1

    d_p1 = [sum(v) / len(v) for _, v in sorted(by_date_p1.items())]
    d_p2 = [sum(v) / len(v) for _, v in sorted(by_date_p2.items())]
    m1_val = sum(d_p1) / len(d_p1)
    m2_val = sum(d_p2) / len(d_p2)
    p1_val = exact_p(d_p1)
    p2_val = exact_p(d_p2)

    print(f"CHECKER P1: n={n_events} ({len(d_p1)} dates), date_mean={m1_val:+.6f}, exact_p={p1_val:.6f}")
    print(f"CHECKER P2: n={n_p2} ({len(d_p2)} dates), date_mean={m2_val:+.6f}, exact_p={p2_val:.6f}")
    print(f"CHECKER Tiers: {dict(sorted(tiers.items()))}")

    if args.compare_json:
        ref = json.loads(args.compare_json.read_text(encoding="utf-8"))
        r1 = ref["primary_10s"]["pause"]
        r2 = ref["primary_10s"]["pace"]
        assert n_events == r1["n_events"], f"P1 n mismatch: {n_events} vs {r1['n_events']}"
        assert n_p2 == r2["n_events"], f"P2 n mismatch: {n_p2} vs {r2['n_events']}"
        assert abs(m1_val - r1["date_mean"]) < 1e-9, f"P1 mean mismatch: {m1_val} vs {r1['date_mean']}"
        assert abs(m2_val - r2["date_mean"]) < 1e-9, f"P2 mean mismatch: {m2_val} vs {r2['date_mean']}"
        assert abs(p1_val - r1["p_exact"]) < 1e-12, f"P1 p mismatch: {p1_val} vs {r1['p_exact']}"
        assert abs(p2_val - r2["p_exact"]) < 1e-12, f"P2 p mismatch: {p2_val} vs {r2['p_exact']}"
        print("INDEPENDENT_CHECK PASS (exact agreement < 1e-9)")


if __name__ == "__main__":
    main()
