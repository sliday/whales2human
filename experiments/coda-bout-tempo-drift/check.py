#!/usr/bin/env python3
"""Independent pure-Python stdlib verification for coda-bout-tempo-drift.

Zero shared code with score.py; uses only Python stdlib (no numpy/scipy).
Verifies SHA-256 digests, bout/date/transition counts, P1 slopes, and P2 LODO
ridge MSEs (via Gaussian elimination) to < 1e-9.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

SHA_19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SHA_01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def sha_ok(p: Path, exp: str) -> None:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != exp:
        raise SystemExit(f"SHA mismatch: {p.name}")


def parse_dt(s: str) -> str | None:
    s = (s or "").strip()
    if not s:
        return None
    sep = "-" if "-" in s else "/"
    p = s.split(sep)
    if len(p) == 3 and all(x.isdigit() for x in p):
        if len(p[0]) == 4:
            y, m, d = map(int, p)
        else:
            a, b, y = map(int, p)
            if y < 100:
                y += 2000 if y < 70 else 1900
            m, d = (a, b) if (b > 12 and a <= 12) else (b, a)
        if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{m:02d}-{d:02d}"
    return None


def valid_ct(s: str) -> str | None:
    t = (s or "").strip()
    u = t.upper()
    if not t or u in {"NOISE", "*NOISE*", "#N/A", "NA", "NAN"} or "NOISE" in u:
        return None
    return t


def gauss(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= d
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def ridge(Xtr: list[list[float]], ytr: list[float], Xte: list[list[float]], lam: float = 1.0) -> list[float]:
    n = len(Xtr)
    p = len(Xtr[0])
    mu = [sum(Xtr[i][j] for i in range(n)) / n for j in range(p)]
    sd = [math.sqrt(sum((Xtr[i][j] - mu[j]) ** 2 for i in range(n)) / (n - 1)) for j in range(p)]
    sd = [s if s > 0.0 else 1.0 for s in sd]
    Ztr = [[(Xtr[i][j] - mu[j]) / sd[j] for j in range(p)] for i in range(n)]
    Zte = [[(Xte[i][j] - mu[j]) / sd[j] for j in range(p)] for i in range(len(Xte))]
    ym = sum(ytr) / n
    yc = [v - ym for v in ytr]
    A = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
    b = [0.0] * p
    for i in range(n):
        zi = Ztr[i]
        yi = yc[i]
        for r in range(p):
            zr = zi[r]
            b[r] += zr * yi
            for c in range(p):
                A[r][c] += zr * zi[c]
    beta = gauss(A, b)
    return [ym + sum(z[j] * beta[j] for j in range(p)) for z in Zte]


def seg_bouts(recs, max_dt: float, excl: set[str] | None = None):
    by_tag = defaultdict(list)
    for r in recs:
        if excl and r[3] in excl:
            continue
        by_tag[r[1]].append(r)
    bouts = []
    for tag in sorted(by_tag):
        arr = sorted(by_tag[tag], key=lambda x: x[2])
        cur = [arr[0]]
        for r in arr[1:]:
            dt = r[2] - cur[-1][2]
            if r[3] == cur[-1][3] and 0.0 < dt <= max_dt:
                cur.append(r)
            else:
                if len(cur) >= 5:
                    bouts.append(cur)
                cur = [r]
        if len(cur) >= 5:
            bouts.append(cur)
    return bouts


def p1_py(bouts):
    by_d = defaultdict(list)
    for b in bouts:
        L = len(b)
        xs = [k / (L - 1) for k in range(L)]
        ys = [c[4] for c in b]
        mx = 0.5
        my = sum(ys) / L
        num = sum((a - mx) * (y - my) for a, y in zip(xs, ys))
        den = sum((a - mx) ** 2 for a in xs)
        by_d[b[0][0]].append(num / den)
    bd = sum(sum(v) / len(v) for v in by_d.values()) / len(by_d)
    return len(bouts), sum(len(b) for b in bouts), len(by_d), bd


def p2_py(bouts, fut: bool = False):
    tr_all = []
    for b in bouts:
        L = len(b)
        for t in range(1, L - 1):
            dp = b[t][2] - b[t - 1][2]
            dn = b[t + 1][2] - b[t][2]
            if dp <= 0.0 or dn <= 0.0:
                continue
            tr_all.append((b[0][0], [b[t - 1][4], t / (L - 1)], b[t][4] - b[t - 1][4], math.log(dn if fut else dp)))
    dates = sorted({x[0] for x in tr_all})
    m0s, m1s, rels = [], [], []
    for dt in dates:
        tr = [x for x in tr_all if x[0] != dt]
        te = [x for x in tr_all if x[0] == dt]
        p0 = ridge([x[1] for x in tr], [x[2] for x in tr], [x[1] for x in te])
        p1 = ridge([x[1] + [x[3]] for x in tr], [x[2] for x in tr], [x[1] + [x[3]] for x in te])
        yt = [x[2] for x in te]
        m0 = sum((a - b) ** 2 for a, b in zip(yt, p0)) / len(yt)
        m1 = sum((a - b) ** 2 for a, b in zip(yt, p1)) / len(yt)
        m0s.append(m0)
        m1s.append(m1)
        rels.append(100.0 * (m0 - m1) / m0)
    return len(tr_all), len(dates), sum(m0s) / len(dates), sum(m1s) / len(dates), sum(rels) / len(dates)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--score-json", type=str, required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.score_json).read_text(encoding="utf-8"))
    d = Path(args.data_dir)
    sha_ok(d / "S19A.csv", SHA_19)
    sha_ok(d / "DominicaCodas.csv", SHA_01)

    cnum = {}
    with (d / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_dt(r.get("Date", ""))
            cn = (r.get("codaNUM2018", "") or "").strip()
            if dt and cn:
                cnum[cn] = dt

    raw = []
    td = defaultdict(Counter)
    with (d / "S19A.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("Focal", "") or "").strip() not in ("1", "1.0"):
                continue
            tag = (r.get("Tag", "") or "").strip()
            cn = (r.get("codaNUM2018", "") or "").strip()
            if tag and cn in cnum:
                td[tag][cnum[cn]] += 1
            ct = valid_ct(r.get("guy_coda_type", ""))
            if not tag or not ct:
                continue
            try:
                tsto = float((r.get("TsTo", "") or "").strip())
            except ValueError:
                continue
            if not math.isfinite(tsto):
                continue
            icis = []
            for k in range(1, 41):
                sv = (r.get(f"ICI{k}", "") or "").strip()
                if not sv:
                    break
                try:
                    v = float(sv)
                except ValueError:
                    break
                if not math.isfinite(v) or v <= 0.0:
                    break
                icis.append(v)
            if len(icis) >= 2:
                raw.append((tag, tsto, ct, sum(math.log(v) for v in icis) / len(icis), icis))

    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    dated = [(modal[t], t, ts, ct, tmp, icis) for t, ts, ct, tmp, icis in raw if t in modal]
    dated.sort(key=lambda x: (x[0], len(x[5]), x[1], x[2]))
    by_dm = defaultdict(list)
    for idx, item in enumerate(dated):
        by_dm[(item[0], len(item[5]))].append(idx)
    bad = [False] * len(dated)
    for idxs in by_dm.values():
        k = len(idxs)
        for ai in range(k):
            ia = idxs[ai]
            for bi in range(ai + 1, k):
                ib = idxs[bi]
                if dated[ia][1] != dated[ib][1] and max(abs(a - b) for a, b in zip(dated[ia][5], dated[ib][5])) <= 0.002:
                    bad[ia] = True
                    bad[ib] = True
    ded = [(dt, tag, ts, ct, tmp) for idx, (dt, tag, ts, ct, tmp, _) in enumerate(dated) if not bad[idx]]

    b_all = seg_bouts(ded, 30.0)
    b_g1 = seg_bouts(ded, 30.0, {"1+1+3"})
    b_g2 = seg_bouts(ded, 10.0)

    md = 0.0
    for name, b in (("p1", b_all), ("p1_g1", b_g1), ("p1_g2", b_g2)):
        nb, nc, nd, bd = p1_py(b)
        exp = ref[name]
        assert nb == exp["n_bouts"] and nc == exp["n_codas"] and nd == exp["n_dates"]
        diff = abs(bd - exp["b_date"])
        md = max(md, diff)
        assert diff < 1e-9, f"{name} diff {diff}"

    for name, b, fut in (("p2", b_all, False), ("p2_fut", b_all, True), ("p2_g1", b_g1, False), ("p2_g2", b_g2, False)):
        nt, nd, m0, m1, rel = p2_py(b, fut)
        exp = ref[name]
        assert nt == exp["n_trans"] and nd == exp["n_dates"]
        for x, y in ((m0, exp["eq_mse0"]), (m1, exp["eq_mse1"]), (rel, exp["eq_rel_gain"])):
            diff = abs(x - y)
            md = max(md, diff)
            assert diff < 1e-9, f"{name} diff {diff}"

    print(f"check.py PASSED (7 evaluations verified, max abs diff = {md:.3e} < 1e-9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
