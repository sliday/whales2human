"""Independent zero-shared-code verifier for experiments/continuous-pos-control-plan.md.

Does NOT import continuous_pos_control.py. Uses SciPy L-BFGS-B optimization instead
of Newton-Raphson, an independently written RData XDR decoder, and independent
episode, placebo, control, shift, and cluster inference logic.

Usage:
    python3 -I experiments/continuous_pos_control_check.py <inputs_dir> [--tsv-dir <dir>]
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import itertools
import math
import struct
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit

DIGESTS = {
    "S23/spermwhale_sonar_state_series.csv": "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797",
    "S148M/Manuscript_mtab_etab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "S148M/README.txt": "8606fbf638d88f5d49b99e3ed9c5ddeda60530c1aabe3a26ef2734bbcf49b1bd",
    "S160W/Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
}


# Independent minimal XDR reader (functional style)
def decode_rdata(file_path: Path) -> dict:
    buf = gzip.decompress(file_path.read_bytes())
    assert buf[:5] in (b"RDX2\n", b"RDX3\n") and buf[5:7] == b"X\n"
    pos = [7]
    syms = []

    def take_u32() -> int:
        val = struct.unpack_from(">I", buf, pos[0])[0]
        pos[0] += 4
        return val

    def take_i32() -> int:
        val = struct.unpack_from(">i", buf, pos[0])[0]
        pos[0] += 4
        return val

    fmt = take_u32()
    take_u32()
    take_u32()
    if fmt >= 3:
        enc_n = take_u32()
        pos[0] += enc_n

    def parse():
        hdr = take_u32()
        code = hdr & 255
        attr_flag = (hdr & 512) != 0
        tag_flag = (hdr & 1024) != 0
        if code == 254:
            return None
        if code == 255:
            ref = hdr >> 8
            if ref == 0:
                ref = take_u32()
            return syms[ref - 1]
        if code in (241, 242, 250, 251, 253):
            return ("__env__", code)
        if code == 1:
            nm = parse()
            syms.append(nm)
            return nm
        if code == 9:
            sz = take_i32()
            if sz == -1:
                return None
            txt = buf[pos[0] : pos[0] + sz].decode("utf-8", "replace")
            pos[0] += sz
            return txt
        if code == 10 or code == 13:
            sz = take_i32()
            arr = struct.unpack_from(f">{sz}i", buf, pos[0])
            pos[0] += 4 * sz
            vals = [None if x == -2147483648 else (x != 0 if code == 10 else x) for x in arr]
            at = parse() if attr_flag else None
            return ("vec", vals, at)
        if code == 14:
            sz = take_i32()
            vals = list(struct.unpack_from(f">{sz}d", buf, pos[0]))
            pos[0] += 8 * sz
            at = parse() if attr_flag else None
            return ("vec", vals, at)
        if code == 16:
            sz = take_i32()
            vals = [parse() for _ in range(sz)]
            at = parse() if attr_flag else None
            return ("vec", vals, at)
        if code == 19:
            sz = take_i32()
            vals = [parse() for _ in range(sz)]
            at = parse() if attr_flag else None
            return ("list", vals, at)
        if code in (2, 4, 6):
            tg = parse() if tag_flag else None
            head = parse()
            tail = parse()
            at = parse() if attr_flag else None
            return ("pair", tg, head, tail, at)
        raise RuntimeError(f"Unexpected SEXPTYPE {code}")

    def pl_dict(node):
        d = {}
        while isinstance(node, tuple) and node[0] == "pair":
            d[node[1]] = node[2]
            node = node[3]
        return d

    top = pl_dict(parse())
    out = {}
    for k, v in top.items():
        if isinstance(v, tuple) and v[0] == "list":
            a = pl_dict(v[2])
            cols = {}
            for cname, cobj in zip(a["names"][1], v[1]):
                ca = pl_dict(cobj[2]) if cobj[2] is not None else {}
                if "levels" in ca:
                    lv = ca["levels"][1]
                    cols[cname] = [None if x is None else lv[x - 1] for x in cobj[1]]
                else:
                    cols[cname] = cobj[1]
            out[k] = cols
        elif isinstance(v, tuple) and v[0] == "vec":
            out[k] = v[1]
    return out


def finite_num(x) -> bool:
    return x is not None and not isinstance(x, bool) and math.isfinite(float(x))


def load_all(root: Path):
    for rel, sha in DIGESTS.items():
        got = hashlib.sha256((root / rel).read_bytes()).hexdigest()
        assert got == sha, f"Checksum mismatch on {rel}"

    # 1. S23
    s23_act = {"SON 05", "MFAS", "LFAS", "LFAS-DS", "Killer whale sound PB"}
    s23_ctl = {"Control approach", "Noise control PB"}
    s23_raw = defaultdict(list)
    with open(root / "S23/spermwhale_sonar_state_series.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s23_raw[row["tagid"]].append(row)
    s23 = {}
    for tag, rows in sorted(s23_raw.items()):
        rows.sort(key=lambda r: float(r["sfromtot"]))
        cl = "sw05_199" if tag in ("sw05_199a", "sw05_199b", "sw05_199c") else tag
        recs = []
        pm = None
        for r in rows:
            m = int(round(float(r["sfromtot"]) / 60.0))
            ok = (pm is not None) and (m - pm == 1)
            pm = m
            e = r["experiment"]
            kind = "active" if e in s23_act else "control" if e in s23_ctl else "baseline" if e == "Baseline" else "excluded"
            recs.append((m * 60.0, ok, 1 if r["buzz"] == "1" else 0, float(r["depth"]), kind, e))
        s23[tag] = (cl, recs)

    # 2. S148M 2016-2017
    d148 = decode_rdata(root / "S148M/Manuscript_mtab_etab.Rd")
    mt = d148["mtab"]
    by148 = defaultdict(list)
    for i, t in enumerate(mt["Tag_ID"]):
        if str(t).startswith(("sw16_", "sw17_")):
            by148[str(t)].append(i)
    s148_act = {"CAS", "CAS2", "MPAS", "HPAS"}
    s148 = {}
    for tag, idxs in sorted(by148.items()):
        idxs.sort(key=lambda i: float(mt["Start_UTC"][i]))
        cl = "sw17_182" if tag in ("sw17_182a", "sw17_182b") else "sw17_186" if tag in ("sw17_186a", "sw17_186b") else tag
        recs = []
        pu = None
        for i in idxs:
            nb = mt["nBUZZ"][i]
            dp = mt["depth_first"][i]
            if not finite_num(nb) or not finite_num(dp):
                pu = None
                continue
            u = float(mt["Start_UTC"][i])
            ok = (pu is not None) and (abs(u - pu - 60.0) <= 1.0)
            pu = u
            s = str(mt["Session"][i])
            kind = "active" if s in s148_act else "control" if s == "NS" else "baseline" if s == "Baseline" else "excluded"
            recs.append((u, ok, 1 if float(nb) > 0 else 0, float(dp), kind, s))
        s148[tag] = (cl, recs)

    # 3. S160W
    d160 = decode_rdata(root / "S160W/Supplementary_data.Rdata")
    m160 = d160["mtab"]
    fb = d160["fitBool_baseline"]
    fe = d160["fitBool_exposures"]
    cmap160 = {
        "sw19_241a": "241", "sw19_241b": "241", "sw19_243a": "243",
        "sw19_244a": "244-245", "sw19_245a": "244-245", "sw19_248b": "248",
        "sw19_250a": "250", "sw19_253b": "253", "sw19_253c": "253",
        "sw19_254a": "254", "sw19_255b": "255", "sw19_255c": "255", "sw19_255d": "255",
        "sw19_259a": "259", "sw19_259b": "259",
    }
    by160 = defaultdict(list)
    for i, t in enumerate(m160["ind"]):
        by160[str(t)].append(i)
    s160 = {}
    for tag, idxs in sorted(by160.items()):
        if not any(bool(fb[i]) or bool(fe[i]) for i in idxs):
            continue
        idxs.sort(key=lambda i: float(m160["datetime"][i]))
        first_ev = len(idxs)
        for k, i in enumerate(idxs):
            sel = m160["SEL_max_incr"][i]
            if (finite_num(sel) and float(sel) > 0.0) or bool(m160["NS"][i]):
                first_ev = k
                break
        recs = []
        pu = None
        for k, i in enumerate(idxs):
            bz = m160["BUZZ_pres"][i]
            dp = m160["depth_first"][i]
            if not finite_num(bz) or not finite_num(dp):
                pu = None
                continue
            u = float(m160["datetime"][i])
            ok = (pu is not None) and (abs(u - pu - 60.0) <= 1.0)
            pu = u
            sel = m160["SEL_max_incr"][i]
            is_act = finite_num(sel) and float(sel) > 0.0
            is_ctl = bool(m160["NS"][i]) and not is_act
            if is_act:
                kind, sess = "active", "SON"
            elif is_ctl:
                kind, sess = "control", "NS"
            elif bool(fb[i]) and not bool(m160["TS"][i]) and k < first_ev:
                kind, sess = "baseline", "Baseline"
            else:
                kind, sess = "excluded", "Other"
            recs.append((u, ok, 1 if float(bz) > 0 else 0, float(dp), kind, sess))
        s160[tag] = (cmap160[tag], recs)

    return {"S23": s23, "S148M_1617": s148, "S160W": s160}


def feat_row(recs, i):
    b1 = float(recs[i - 1][2])
    b2 = float(recs[i - 2][2])
    b35 = (recs[i - 3][2] + recs[i - 4][2] + recs[i - 5][2]) / 3.0
    d1 = max(0.0, recs[i - 1][3])
    d2 = max(0.0, recs[i - 2][3])
    d5 = max(0.0, recs[i - 5][3])
    ld = math.log1p(d1)
    return (b1, b2, b35, ld, (d1 - d2) / 100.0, (d1 - d5) / 400.0, abs(d1 - d2) / 100.0)


def five_ok(recs, i, base_only):
    if i < 5:
        return False
    if not all(recs[k][1] for k in range(i - 4, i + 1)):
        return False
    if base_only and not all(recs[k][4] == "baseline" for k in range(i - 5, i + 1)):
        return False
    return True


def make_x(raw, mean_ld):
    ld = raw[:, 3:4]
    return np.hstack([raw[:, :4], (ld - mean_ld) ** 2, raw[:, 4:7]])


def fit_lbfgs(raw, y, lam=1.0):
    mld = float(raw[:, 3].mean())
    X0 = make_x(raw, mld)
    keep = X0.std(axis=0) > 1e-12
    X = X0[:, keep]
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    Xs = (X - mu) / sd

    def loss_and_grad(params):
        b = params[0]
        w = params[1:]
        z = np.clip(b + Xs @ w, -35.0, 35.0)
        p = expit(z)
        nll = np.sum(np.logaddexp(0.0, z) - y * z) + 0.5 * lam * np.dot(w, w)
        diff = p - y
        gb = np.sum(diff)
        gw = Xs.T @ diff + lam * w
        return float(nll), np.r_[gb, gw]

    res = minimize(loss_and_grad, np.zeros(Xs.shape[1] + 1), jac=True, method="L-BFGS-B", options={"gtol": 1e-10, "ftol": 1e-15})
    assert res.success or res.status == 0 or np.max(np.abs(res.jac)) < 1e-7, res.message
    return mld, keep, mu, sd, res.x


def pred_logit(model, raw):
    mld, keep, mu, sd, params = model
    Xs = (make_x(raw, mld)[:, keep] - mu) / sd
    return np.clip(params[0] + Xs @ params[1:], -35.0, 35.0)


def fit_beta_lbfgs(off, y, lam=1.0):
    def fg(b_arr):
        b = float(b_arr[0])
        z = np.clip(off + b, -35.0, 35.0)
        p = expit(z)
        val = float(np.sum(np.logaddexp(0.0, z) - y * z) + 0.5 * lam * b * b)
        g = float(np.sum(p - y) + lam * b)
        return val, np.array([g])

    res = minimize(fg, np.array([0.0]), jac=True, method="L-BFGS-B", options={"gtol": 1e-10})
    return float(res.x[0])


def check_dataset(name, data_dict, tsv_rows):
    clusters = sorted({cl for cl, _ in data_dict.values()})
    bf, by, bc = [], [], []
    for tag, (cl, recs) in data_dict.items():
        for i in range(len(recs)):
            if five_ok(recs, i, True):
                bf.append(feat_row(recs, i))
                by.append(float(recs[i][2]))
                bc.append(cl)
    bf = np.array(bf); by = np.array(by); bc = np.array(bc, dtype=object)

    models = {c: fit_lbfgs(bf[bc != c], by[bc != c], 1.0) for c in clusters}

    # Build episodes independently
    eps = []
    for tag, (cl, recs) in sorted(data_dict.items()):
        i = 0; n = len(recs)
        while i < n:
            if recs[i][4] not in ("active", "control"):
                i += 1; continue
            kind, sess = recs[i][4], recs[i][5]
            j = i + 1
            while j < n and recs[j][4] == kind and recs[j][5] == sess and recs[j][1]:
                j += 1
            scored = [k for k in range(i, j) if five_ok(recs, k, False)]
            eps.append((cl, tag, kind, sess, i, j, scored))
            i = j

    # OOF active logits for beta
    act_l = {}
    for c in clusters:
        ls, ys = [], []
        for cl, tag, kind, sess, i, j, scored in eps:
            if cl == c and kind == "active" and scored:
                recs = data_dict[tag][1]
                rf = np.array([feat_row(recs, k) for k in scored])
                ls.append(pred_logit(models[c], rf))
                ys.append(np.array([float(recs[k][2]) for k in scored]))
        if ls:
            act_l[c] = (np.concatenate(ls), np.concatenate(ys))
    betas = {}
    for c in clusters:
        o_l = [v[0] for k, v in act_l.items() if k != c]
        o_y = [v[1] for k, v in act_l.items() if k != c]
        betas[c] = fit_beta_lbfgs(np.concatenate(o_l), np.concatenate(o_y), 1.0) if o_l else 0.0

    # Score episodes and compare against TSV
    act_cl = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0])
    ctl_cl = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0])
    n_act = sum(1 for e in eps if e[2] == "active")
    n_act_sc = sum(1 for e in eps if e[2] == "active" and e[6])
    n_ctl = sum(1 for e in eps if e[2] == "control")
    n_ctl_sc = sum(1 for e in eps if e[2] == "control" and e[6])

    max_diff = 0.0
    sub_tsv = [r for r in tsv_rows if r["dataset"] == name]
    assert len(sub_tsv) == len(eps), f"{name}: episode count mismatch {len(sub_tsv)} vs {len(eps)}"
    for e, tr in zip(eps, sub_tsv):
        cl, tag, kind, sess, i, j, scored = e
        assert tr["tag"] == tag and tr["kind"] == kind and tr["raw_session"] == sess and int(tr["duration_min"]) == (j - i)
        assert int(tr["n_scored"]) == len(scored)
        if not scored:
            continue
        recs = data_dict[tag][1]
        rf = np.array([feat_row(recs, k) for k in scored])
        yy = np.array([float(recs[k][2]) for k in scored])
        l0 = pred_logit(models[cl], rf)
        p0 = expit(l0)
        p1 = expit(l0 + betas[cl])
        O = float(yy.sum()); E = float(p0.sum()); V = float(np.sum(p0 * (1.0 - p0)))
        ll0 = float(-np.sum(yy * np.log(np.clip(p0, 1e-12, 1 - 1e-12)) + (1 - yy) * np.log(np.clip(1 - p0, 1e-12, 1 - 1e-12))))
        ll1 = float(-np.sum(yy * np.log(np.clip(p1, 1e-12, 1 - 1e-12)) + (1 - yy) * np.log(np.clip(1 - p1, 1e-12, 1 - 1e-12))))
        for col, val in [("O_buzz", O), ("E_buzz", E), ("V_buzz", V), ("ll0", ll0), ("ll1", ll1)]:
            diff = abs(float(tr[col]) - val)
            if diff > max_diff:
                max_diff = diff
        d = act_cl[cl] if kind == "active" else ctl_cl[cl]
        d[0] += O; d[1] += E; d[2] += V; d[3] += ll0; d[4] += ll1; d[5] += len(scored)

    # Check exact 41-min placebo windows
    pl_O = pl_E = 0.0; pl_w = 0
    for tag, (cl, recs) in sorted(data_dict.items()):
        i = 0; n = len(recs)
        while i < n:
            if recs[i][4] != "baseline":
                i += 1; continue
            j = i + 1
            while j < n and recs[j][4] == "baseline" and recs[j][1]:
                j += 1
            a = i + 5
            while a + 41 <= j:
                rf = np.array([feat_row(recs, k) for k in range(a, a + 41)])
                ps = expit(pred_logit(models[cl], rf))
                pl_O += sum(recs[k][2] for k in range(a, a + 41))
                pl_E += float(ps.sum())
                pl_w += 1
                a += 41
            i = j

    tO = sum(v[0] for v in act_cl.values())
    tE = sum(v[1] for v in act_cl.values())
    tL0 = sum(v[3] for v in act_cl.values())
    tL1 = sum(v[4] for v in act_cl.values())
    tN = sum(v[5] for v in act_cl.values())
    zs = [(v[0] - v[1]) / math.sqrt(v[2]) for _, v in sorted(act_cl.items()) if v[2] > 0]
    obs = sum(zs)
    p = sum(1 for s in itertools.product((-1.0, 1.0), repeat=len(zs)) if sum(a * b for a, b in zip(s, zs)) <= obs + 1e-12) / (1 << len(zs))
    print(f"CHECK {name:10s}: active={n_act_sc}/{n_act} ctl={n_ctl_sc}/{n_ctl} O={tO:.0f} E={tE:.4f} O/E={tO/tE:.4f} p={p:.5f} dLL={(tL0-tL1)/tN:+.5f} placebo={pl_w}w O/E={pl_O/pl_E:.4f} max_diff_vs_tsv={max_diff:.2e}")
    assert max_diff < 1e-4, f"{name}: max_diff_vs_tsv={max_diff}"
    return act_cl


def main():
    root = Path(sys.argv[1])
    tsv_dir = Path(sys.argv[sys.argv.index("--tsv-dir") + 1]) if "--tsv-dir" in sys.argv else Path("experiments")
    with open(tsv_dir / "continuous-pos-control-rows.tsv", newline="", encoding="utf-8") as f:
        tsv_rows = list(csv.DictReader(f, delimiter="\t"))
    data = load_all(root)
    pooled = {}
    for name in ("S23", "S148M_1617", "S160W"):
        cl_d = check_dataset(name, data[name], tsv_rows)
        for k, v in cl_d.items():
            pooled[f"{name}:{k}"] = v
    pO = sum(v[0] for v in pooled.values())
    pE = sum(v[1] for v in pooled.values())
    pL0 = sum(v[3] for v in pooled.values())
    pL1 = sum(v[4] for v in pooled.values())
    pN = sum(v[5] for v in pooled.values())
    print(f"CHECK POOLED    : clusters={len(pooled)} min={pN} O={pO:.0f} E={pE:.4f} O/E={pO/pE:.4f} dLL={(pL0-pL1)/pN:+.5f}")
    print("INDEPENDENT_CHECK_OK")


if __name__ == "__main__":
    main()
