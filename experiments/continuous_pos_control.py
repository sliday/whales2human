"""Primary scorer for the continuous positive control across S23, S148M (2016-17), and S160W (2019).

Implements experiments/continuous-pos-control-plan.md using Python + NumPy only.
Parses RDX2/RDX3 (.Rd/.Rdata) directly with a minimal pure-Python XDR reader; no
provider R code is executed and no objects are unpickled.

Usage:
    python3 -I experiments/continuous_pos_control.py --selftest
    python3 -I experiments/continuous_pos_control.py <inputs_dir> [--write-tsv <out_dir>]
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import math
import random
import struct
import sys
from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

EXPECTED_SHA = {
    "S23/spermwhale_sonar_state_series.csv": "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797",
    "S148M/Manuscript_mtab_etab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "S148M/README.txt": "8606fbf638d88f5d49b99e3ed9c5ddeda60530c1aabe3a26ef2734bbcf49b1bd",
    "S160W/Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
}

S23_ACTIVE = {"SON 05", "MFAS", "LFAS", "LFAS-DS", "Killer whale sound PB"}
S23_CONTROL = {"Control approach", "Noise control PB"}
S148M_ACTIVE = {"CAS", "CAS2", "MPAS", "HPAS"}
S148M_CONTROL = {"NS"}

S23_CLUSTER = {
    "sw05_196a": "sw05_196a",
    "sw05_199a": "sw05_199",
    "sw05_199b": "sw05_199",
    "sw05_199c": "sw05_199",
    "sw08_152a": "sw08_152a",
    "sw09_141a": "sw09_141a",
    "sw09_142a": "sw09_142a",
    "sw09_153a": "sw09_153a",
    "sw09_160a": "sw09_160a",
    "sw10_147a": "sw10_147a",
    "sw10_149a": "sw10_149a",
    "sw10_150a": "sw10_150a",
}

S148M_CLUSTER = {
    "sw16_126a": "sw16_126a",
    "sw16_130a": "sw16_130a",
    "sw16_131a": "sw16_131a",
    "sw16_134a": "sw16_134a",
    "sw16_134b": "sw16_134b",
    "sw16_135a": "sw16_135a",
    "sw16_136a": "sw16_136a",
    "sw17_179a": "sw17_179a",
    "sw17_180a": "sw17_180a",
    "sw17_182a": "sw17_182",
    "sw17_182b": "sw17_182",
    "sw17_184a": "sw17_184a",
    "sw17_186a": "sw17_186",
    "sw17_186b": "sw17_186",
    "sw17_188a": "sw17_188a",
    "sw17_191a": "sw17_191a",
}

S160W_CLUSTER = {
    "sw19_241a": "241",
    "sw19_241b": "241",
    "sw19_243a": "243",
    "sw19_244a": "244-245",
    "sw19_245a": "244-245",
    "sw19_248b": "248",
    "sw19_250a": "250",
    "sw19_253b": "253",
    "sw19_253c": "253",
    "sw19_254a": "254",
    "sw19_255b": "255",
    "sw19_255c": "255",
    "sw19_255d": "255",
    "sw19_259a": "259",
    "sw19_259b": "259",
}


# ---------------------------------------------------------------------------
# Pure-Python RDX2 / RDX3 reader (read-only data parsing; zero R execution)
# ---------------------------------------------------------------------------

class _RReader:
    def __init__(self, data: bytes) -> None:
        self.d = data
        hdr = data[:5]
        if hdr not in (b"RDX2\n", b"RDX3\n"):
            raise ValueError(f"Unsupported RData header: {hdr!r}")
        if data[5:7] != b"X\n":
            raise ValueError("Only XDR RData files are supported")
        self.p = 7
        self.refs: List[object] = []
        fmt_ver = self._u32()
        self._u32()  # writer version
        self._u32()  # min reader version
        if fmt_ver >= 3:
            enc_len = self._u32()
            self.p += enc_len

    def _u32(self) -> int:
        v = struct.unpack_from(">I", self.d, self.p)[0]
        self.p += 4
        return v

    def _i32(self) -> int:
        v = struct.unpack_from(">i", self.d, self.p)[0]
        self.p += 4
        return v

    def read_obj(self):
        flags = self._u32()
        st = flags & 0xFF
        has_attr = (flags >> 9) & 1
        has_tag = (flags >> 10) & 1
        if st == 254:  # NILVALUE_SXP
            return None
        if st == 255:  # REFSXP
            idx = flags >> 8
            if idx == 0:
                idx = self._u32()
            return self.refs[idx - 1]
        if st in (253, 251, 242, 241, 250):
            return ("SPECIAL", st)
        if st == 1:  # SYMSXP
            name = self.read_obj()
            self.refs.append(name)
            return name
        if st == 9:  # CHARSXP
            n = self._i32()
            if n == -1:
                return None
            s = self.d[self.p : self.p + n].decode("utf-8", "replace")
            self.p += n
            return s
        if st in (10, 13):  # LGLSXP / INTSXP
            n = self._i32()
            raw = struct.unpack_from(f">{n}i", self.d, self.p)
            self.p += 4 * n
            if st == 10:
                vals = [None if v == -2147483648 else bool(v) for v in raw]
                t = "LGL"
            else:
                vals = [None if v == -2147483648 else v for v in raw]
                t = "INT"
            attrs = self.read_obj() if has_attr else None
            return {"vals": vals, "attrs": attrs, "type": t}
        if st == 14:  # REALSXP
            n = self._i32()
            vals = list(struct.unpack_from(f">{n}d", self.d, self.p))
            self.p += 8 * n
            attrs = self.read_obj() if has_attr else None
            return {"vals": vals, "attrs": attrs, "type": "REAL"}
        if st == 16:  # STRSXP
            n = self._i32()
            vals = [self.read_obj() for _ in range(n)]
            attrs = self.read_obj() if has_attr else None
            return {"vals": vals, "attrs": attrs, "type": "STR"}
        if st == 19:  # VECSXP
            n = self._i32()
            vals = [self.read_obj() for _ in range(n)]
            attrs = self.read_obj() if has_attr else None
            return {"vals": vals, "attrs": attrs, "type": "VEC"}
        if st in (2, 6, 4):  # LISTSXP / LANGSXP / ENVSXP(legacy)
            tag = self.read_obj() if has_tag else None
            car = self.read_obj()
            cdr = self.read_obj()
            attrs = self.read_obj() if has_attr else None
            return {"tag": tag, "car": car, "cdr": cdr, "attrs": attrs, "type": "PAIRLIST"}
        raise ValueError(f"Unsupported R SEXPTYPE {st} at offset {self.p - 4}")


def _pairlist_to_dict(pl) -> dict:
    out = {}
    cur = pl
    while isinstance(cur, dict) and cur.get("type") == "PAIRLIST":
        out[cur["tag"]] = cur["car"]
        cur = cur["cdr"]
    return out


def _unpack_df(obj: dict) -> Dict[str, list]:
    attrs = _pairlist_to_dict(obj["attrs"])
    names = attrs["names"]["vals"]
    cols: Dict[str, list] = {}
    for k, v in zip(names, obj["vals"]):
        if v.get("type") == "INT" and v.get("attrs"):
            ca = _pairlist_to_dict(v["attrs"])
            if "levels" in ca:
                lv = ca["levels"]["vals"]
                cols[k] = [None if x is None else lv[x - 1] for x in v["vals"]]
                continue
        cols[k] = v["vals"]
    return cols


def _read_rdata(path: Path) -> dict:
    raw = gzip.decompress(path.read_bytes())
    return _pairlist_to_dict(_RReader(raw).read_obj())


# ---------------------------------------------------------------------------
# Data structures & loaders
# ---------------------------------------------------------------------------

@dataclass
class MinuteRow:
    t_sec: float          # numeric timestamp in seconds (minute grid)
    t_step_ok: bool       # consecutive (+60s +/- 1s) from previous kept row on same tag
    buzz: int             # 0 or 1
    depth: float          # metres (positive downward)
    label: str            # "baseline", "active", "control", "excluded"
    raw_session: str      # original session/experiment label
    dose: Optional[float] # finite RL / SELmax_incr / SEL_max_incr if available
    focal: bool = True    # False only for S148M non-focal companion tags 182a/186a


@dataclass
class TagSeries:
    dataset: str
    cluster: str
    tag: str
    rows: List[MinuteRow]


@dataclass
class Episode:
    dataset: str
    cluster: str
    tag: str
    episode_id: str
    kind: str             # "active" or "control"
    raw_session: str
    start_idx: int
    end_idx: int          # exclusive
    observable_start: bool
    duration_min: int
    scored_indices: List[int]
    stratum: str          # "0", "1", "2+", or "NA"
    focal: bool
    order_on_tag: int     # 1-based order among active runs on tag (0 for control)
    max_dose: Optional[float]
    shift_indices: List[int]  # pre-onset baseline shift indices (empty if ineligible)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_inputs(inputs_dir: Path) -> None:
    for rel, expected in EXPECTED_SHA.items():
        p = inputs_dir / rel
        if not p.is_file():
            raise SystemExit(f"Missing input file: {p}")
        got = _sha256(p)
        if got != expected:
            raise SystemExit(f"SHA-256 mismatch for {rel}: got {got}, expected {expected}")


def _is_finite(x) -> bool:
    return x is not None and not isinstance(x, bool) and math.isfinite(float(x))


def load_s23(path: Path) -> List[TagSeries]:
    by_tag: Dict[str, List[dict]] = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            by_tag[r["tagid"]].append(r)
    series: List[TagSeries] = []
    for tag in sorted(by_tag):
        rs = sorted(by_tag[tag], key=lambda x: float(x["sfromtot"]))
        rows: List[MinuteRow] = []
        prev_m: Optional[int] = None
        for r in rs:
            m = int(round(float(r["sfromtot"]) / 60.0))
            step_ok = prev_m is not None and (m - prev_m) == 1
            prev_m = m
            exp = r["experiment"]
            if exp in S23_ACTIVE:
                lab = "active"
            elif exp in S23_CONTROL:
                lab = "control"
            elif exp == "Baseline":
                lab = "baseline"
            else:
                lab = "excluded"
            rl_str = r.get("RL", "")
            dose = None
            if rl_str not in ("", "NA", "NaN", "nan", "None"):
                v = float(rl_str)
                if math.isfinite(v):
                    dose = v
            rows.append(
                MinuteRow(
                    t_sec=float(m * 60),
                    t_step_ok=step_ok,
                    buzz=1 if r["buzz"] == "1" else 0,
                    depth=float(r["depth"]),
                    label=lab,
                    raw_session=exp,
                    dose=dose,
                    focal=True,
                )
            )
        series.append(TagSeries("S23", S23_CLUSTER[tag], tag, rows))
    return series


def load_s148m_1617(path: Path) -> List[TagSeries]:
    top = _read_rdata(path)
    mt = _unpack_df(top["mtab"])
    et = _unpack_df(top["etab"])
    non_focal_tags = set()
    for t, f in zip(et["Tag_ID"], et["Focal"]):
        if str(t).startswith(("sw16_", "sw17_")) and not bool(f):
            non_focal_tags.add(str(t))
    by_tag: Dict[str, List[int]] = defaultdict(list)
    for i, t in enumerate(mt["Tag_ID"]):
        ts = str(t)
        if ts.startswith(("sw16_", "sw17_")):
            by_tag[ts].append(i)
    series: List[TagSeries] = []
    for tag in sorted(by_tag):
        idxs = sorted(by_tag[tag], key=lambda i: float(mt["Start_UTC"][i]))
        rows: List[MinuteRow] = []
        prev_u: Optional[float] = None
        for i in idxs:
            u = float(mt["Start_UTC"][i])
            nb = mt["nBUZZ"][i]
            dp = mt["depth_first"][i]
            if not _is_finite(nb) or not _is_finite(dp):
                prev_u = None  # missing annotation breaks continuity
                continue
            step_ok = prev_u is not None and abs((u - prev_u) - 60.0) <= 1.0
            prev_u = u
            sess = str(mt["Session"][i])
            if sess in S148M_ACTIVE:
                lab = "active"
            elif sess in S148M_CONTROL:
                lab = "control"
            elif sess == "Baseline":
                lab = "baseline"
            else:
                lab = "excluded"
            sel = mt["SELmax_incr"][i]
            dose = float(sel) if _is_finite(sel) else None
            rows.append(
                MinuteRow(
                    t_sec=u,
                    t_step_ok=step_ok,
                    buzz=1 if float(nb) > 0 else 0,
                    depth=float(dp),
                    label=lab,
                    raw_session=sess,
                    dose=dose,
                    focal=(tag not in non_focal_tags),
                )
            )
        series.append(TagSeries("S148M_1617", S148M_CLUSTER[tag], tag, rows))
    return series


def load_s160w(path: Path) -> List[TagSeries]:
    top = _read_rdata(path)
    mt = _unpack_df(top["mtab"])
    fb = top["fitBool_baseline"]["vals"]
    fe = top["fitBool_exposures"]["vals"]
    by_tag: Dict[str, List[int]] = defaultdict(list)
    for i, t in enumerate(mt["ind"]):
        by_tag[str(t)].append(i)
    series: List[TagSeries] = []
    for tag in sorted(by_tag):
        idxs = by_tag[tag]
        if not any(bool(fb[i]) or bool(fe[i]) for i in idxs):
            continue  # excludes double tags sw19_248a and sw19_250b
        idxs.sort(key=lambda i: float(mt["datetime"][i]))
        # Determine first active/control row in the tag's full sorted record
        first_event = len(idxs)
        for k, i in enumerate(idxs):
            sel = mt["SEL_max_incr"][i]
            is_act = _is_finite(sel) and float(sel) > 0.0
            is_ctl = bool(mt["NS"][i]) and not is_act
            if is_act or is_ctl:
                first_event = k
                break
        rows: List[MinuteRow] = []
        prev_u: Optional[float] = None
        for k, i in enumerate(idxs):
            u = float(mt["datetime"][i])
            bz = mt["BUZZ_pres"][i]
            dp = mt["depth_first"][i]
            if not _is_finite(bz) or not _is_finite(dp):
                prev_u = None
                continue
            step_ok = prev_u is not None and abs((u - prev_u) - 60.0) <= 1.0
            prev_u = u
            sel = mt["SEL_max_incr"][i]
            is_act = _is_finite(sel) and float(sel) > 0.0
            is_ctl = bool(mt["NS"][i]) and not is_act
            ts_flag = bool(mt["TS"][i])
            if is_act:
                lab, raw = "active", "SON"
            elif is_ctl:
                lab, raw = "control", "NS"
            elif bool(fb[i]) and not ts_flag and k < first_event:
                lab, raw = "baseline", "Baseline"
            else:
                lab, raw = "excluded", "Other"
            dose = float(sel) if _is_finite(sel) else None
            focal = bool(mt["SL_hrange_min"][i] is not None and _is_finite(mt["SL_hrange_min"][i])) if is_act else True
            rows.append(
                MinuteRow(
                    t_sec=u,
                    t_step_ok=step_ok,
                    buzz=1 if float(bz) > 0 else 0,
                    depth=float(dp),
                    label=lab,
                    raw_session=raw,
                    dose=dose,
                    focal=focal,
                )
            )
        series.append(TagSeries("S160W", S160W_CLUSTER[tag], tag, rows))
    return series


# ---------------------------------------------------------------------------
# Feature extraction & episode builders
# ---------------------------------------------------------------------------

def has_five_prior(rows: List[MinuteRow], idx: int, require_baseline: bool = False) -> bool:
    if idx < 5:
        return False
    # Need consecutive transitions at idx-4..idx
    for j in range(idx - 4, idx + 1):
        if not rows[j].t_step_ok:
            return False
    if require_baseline:
        for j in range(idx - 5, idx + 1):
            if rows[j].label != "baseline":
                return False
    return True


def raw_features(rows: List[MinuteRow], idx: int) -> Tuple[float, ...]:
    b1 = float(rows[idx - 1].buzz)
    b2 = float(rows[idx - 2].buzz)
    b3_5 = (rows[idx - 3].buzz + rows[idx - 4].buzz + rows[idx - 5].buzz) / 3.0
    d1 = max(0.0, rows[idx - 1].depth)
    d2 = max(0.0, rows[idx - 2].depth)
    d5 = max(0.0, rows[idx - 5].depth)
    ld = math.log1p(d1)
    v1 = (d1 - d2) / 100.0
    v4 = (d1 - d5) / 400.0
    abs_v1 = abs(d1 - d2) / 100.0
    return (b1, b2, b3_5, ld, v1, v4, abs_v1)


def build_design(feats: np.ndarray, mean_ld: float, mode: str) -> np.ndarray:
    """Build unstandardized matrix from 7-col raw features:
    (b1, b2, b3_5, ld, v1, v4, abs_v1)."""
    if mode == "buzz":
        return feats[:, :3]
    ld = feats[:, 3:4]
    ld2 = (ld - mean_ld) ** 2
    if mode == "full":
        return np.hstack([feats[:, :4], ld2, feats[:, 4:7]])
    if mode == "vel":
        # (v1, v4, abs_v1, ld, ld2, b1, b2, b3_5)
        return np.hstack([feats[:, 4:7], ld, ld2, feats[:, :3]])
    raise ValueError(mode)


def prior_stratum(rows: List[MinuteRow], start_idx: int) -> str:
    if start_idx < 5 or not all(rows[j].t_step_ok for j in range(start_idx - 4, start_idx + 1)):
        return "NA"
    s = sum(rows[j].buzz for j in range(start_idx - 5, start_idx))
    return str(s) if s < 2 else "2+"


def extract_episodes(series_list: List[TagSeries]) -> List[Episode]:
    eps: List[Episode] = []
    for ts in series_list:
        rows = ts.rows
        n = len(rows)
        i = 0
        act_order = 0
        ep_num = 0
        while i < n:
            if rows[i].label not in ("active", "control"):
                i += 1
                continue
            lab = rows[i].label
            raw = rows[i].raw_session
            j = i + 1
            while j < n and rows[j].label == lab and rows[j].raw_session == raw and rows[j].t_step_ok:
                j += 1
            ep_num += 1
            if lab == "active":
                act_order += 1
                ord_val = act_order
            else:
                ord_val = 0
            obs_start = i > 0 and rows[i].t_step_ok
            scored = [k for k in range(i, j) if has_five_prior(rows, k, require_baseline=False)]
            dur = j - i
            doses = [rows[k].dose for k in range(i, j) if rows[k].dose is not None]
            max_dose = max(doses) if doses else None
            # Pre-onset shifted placebo: [i - dur - 10, i - 11], requiring [i - dur - 15, i - 11] all baseline & consecutive
            sh_lo = i - dur - 10
            sh_hi = i - 10  # exclusive -> ends at i - 11
            shift_idx: List[int] = []
            if sh_lo - 5 >= 0:
                ok_shift = all(rows[k].label == "baseline" for k in range(sh_lo - 5, sh_hi))
                ok_shift = ok_shift and all(rows[k].t_step_ok for k in range(sh_lo - 4, sh_hi))
                if ok_shift:
                    shift_idx = list(range(sh_lo, sh_hi))
            eps.append(
                Episode(
                    dataset=ts.dataset,
                    cluster=ts.cluster,
                    tag=ts.tag,
                    episode_id=f"{ts.dataset}:{ts.tag}:{lab[0].upper()}{ep_num:02d}",
                    kind=lab,
                    raw_session=raw,
                    start_idx=i,
                    end_idx=j,
                    observable_start=obs_start,
                    duration_min=dur,
                    scored_indices=scored,
                    stratum=prior_stratum(rows, i),
                    focal=rows[i].focal,
                    order_on_tag=ord_val,
                    max_dose=max_dose,
                    shift_indices=shift_idx,
                )
            )
            i = j
    return eps


# ---------------------------------------------------------------------------
# Convex L2 Logistic Regression & Ridge OLS (Newton-Raphson, exact)
# ---------------------------------------------------------------------------

def sigmoid(z: np.ndarray) -> np.ndarray:
    z = np.clip(z, -35.0, 35.0)
    return 1.0 / (1.0 + np.exp(-z))


@dataclass
class LogisticModel:
    mean_ld: float
    mu: np.ndarray
    sd: np.ndarray
    keep: np.ndarray
    w: np.ndarray  # [intercept, slopes...]
    mode: str

    def predict_proba(self, raw_feats: np.ndarray) -> np.ndarray:
        X = build_design(raw_feats, self.mean_ld, self.mode)[:, self.keep]
        Xs = (X - self.mu) / self.sd
        z = self.w[0] + Xs @ self.w[1:]
        return sigmoid(z)

    def predict_logit(self, raw_feats: np.ndarray) -> np.ndarray:
        X = build_design(raw_feats, self.mean_ld, self.mode)[:, self.keep]
        Xs = (X - self.mu) / self.sd
        return np.clip(self.w[0] + Xs @ self.w[1:], -35.0, 35.0)


def fit_logistic(raw_feats: np.ndarray, y: np.ndarray, lam: float = 1.0, mode: str = "full") -> LogisticModel:
    mean_ld = float(np.mean(raw_feats[:, 3]))
    X0 = build_design(raw_feats, mean_ld, mode)
    sd0 = np.std(X0, axis=0)
    keep = sd0 > 1e-12
    X = X0[:, keep]
    mu = np.mean(X, axis=0)
    sd = np.std(X, axis=0)
    Xs = (X - mu) / sd
    n, d = Xs.shape
    Xa = np.hstack([np.ones((n, 1)), Xs])
    w = np.zeros(d + 1, dtype=float)
    pen = np.diag([0.0] + [lam] * d)
    for _ in range(60):
        p = sigmoid(Xa @ w)
        grad = Xa.T @ (p - y) + np.r_[0.0, lam * w[1:]]
        if float(np.max(np.abs(grad))) < 1e-10:
            break
        wt = np.maximum(p * (1.0 - p), 1e-12)
        H = (Xa.T * wt) @ Xa + pen
        step = np.linalg.solve(H, grad)
        # Backtracking line search for guaranteed convergence
        def obj(wv: np.ndarray) -> float:
            z = Xa @ wv
            # stable softplus
            nll = np.sum(np.logaddexp(0.0, z) - y * z)
            return float(nll + 0.5 * lam * np.dot(wv[1:], wv[1:]))

        cur_obj = obj(w)
        alpha = 1.0
        while alpha > 1e-8 and obj(w - alpha * step) > cur_obj + 1e-12:
            alpha *= 0.5
        w = w - alpha * step
    return LogisticModel(mean_ld=mean_ld, mu=mu, sd=sd, keep=keep, w=w, mode=mode)


def fit_offset_slope(offset: np.ndarray, x: Optional[np.ndarray], y: np.ndarray, lam: float = 1.0) -> float:
    """Fit single scalar slope beta in logit(p) = offset + beta * x (or x == 1 if x is None)."""
    xv = np.ones_like(y) if x is None else x
    b = 0.0
    for _ in range(60):
        p = sigmoid(offset + b * xv)
        g = float(np.sum((p - y) * xv) + lam * b)
        if abs(g) < 1e-10:
            break
        h = float(np.sum(np.maximum(p * (1.0 - p), 1e-12) * xv * xv) + lam)
        step = g / h
        def obj(bv: float) -> float:
            z = offset + bv * xv
            return float(np.sum(np.logaddexp(0.0, z) - y * z) + 0.5 * lam * bv * bv)
        cur = obj(b)
        alpha = 1.0
        while alpha > 1e-8 and obj(b - alpha * step) > cur + 1e-12:
            alpha *= 0.5
        b -= alpha * step
    return b


def bernoulli_nll(p: np.ndarray, y: np.ndarray) -> float:
    pc = np.clip(p, 1e-12, 1.0 - 1e-12)
    return float(-np.sum(y * np.log(pc) + (1.0 - y) * np.log(1.0 - pc)))


@dataclass
class RidgeOLS:
    mean_ld: float
    mu: np.ndarray
    sd: np.ndarray
    keep: np.ndarray
    w: np.ndarray

    def predict(self, raw_feats: np.ndarray) -> np.ndarray:
        X = build_design(raw_feats, self.mean_ld, "vel")[:, self.keep]
        return self.w[0] + ((X - self.mu) / self.sd) @ self.w[1:]


def fit_ridge(raw_feats: np.ndarray, y: np.ndarray, lam: float = 1.0) -> RidgeOLS:
    mean_ld = float(np.mean(raw_feats[:, 3]))
    X0 = build_design(raw_feats, mean_ld, "vel")
    sd0 = np.std(X0, axis=0)
    keep = sd0 > 1e-12
    X = X0[:, keep]
    mu = np.mean(X, axis=0)
    sd = np.std(X, axis=0)
    Xs = (X - mu) / sd
    Xa = np.hstack([np.ones((Xs.shape[0], 1)), Xs])
    pen = np.diag([0.0] + [lam] * Xs.shape[1])
    w = np.linalg.solve(Xa.T @ Xa + pen, Xa.T @ y)
    return RidgeOLS(mean_ld=mean_ld, mu=mu, sd=sd, keep=keep, w=w)


# ---------------------------------------------------------------------------
# Statistical inference (cluster sign-flip, bootstrap, leave-one-cluster-out)
# ---------------------------------------------------------------------------

def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    ph = k / n
    denom = 1.0 + z * z / n
    ctr = (ph + z * z / (2.0 * n)) / denom
    half = z * math.sqrt(ph * (1.0 - ph) / n + z * z / (4.0 * n * n)) / denom
    lo = 0.0 if k == 0 else max(0.0, ctr - half)
    hi = 1.0 if k == n else min(1.0, ctr + half)
    return (lo, hi)


def cluster_stats(
    cluster_rows: Dict[str, Tuple[float, float, float, float, float, int]],
    two_sided: bool = False,
    seed: int = 0,
    n_boot: int = 10000,
    n_mc_flip: int = 100000,
) -> dict:
    """cluster_rows maps cluster -> (O, E, V, LL0, LL1, n_min)."""
    keys = sorted(cluster_rows)
    if not keys:
        return {"n_clusters": 0, "n_min": 0, "O": 0.0, "E": 0.0, "ratio": float("nan"),
                "p": float("nan"), "boot_lo": float("nan"), "boot_hi": float("nan"),
                "loo_min": float("nan"), "loo_max": float("nan"), "dll": float("nan"),
                "excess_per_40": float("nan"), "zero_var": []}
    Os = np.array([cluster_rows[k][0] for k in keys], dtype=float)
    Es = np.array([cluster_rows[k][1] for k in keys], dtype=float)
    Vs = np.array([cluster_rows[k][2] for k in keys], dtype=float)
    L0 = sum(cluster_rows[k][3] for k in keys)
    L1 = sum(cluster_rows[k][4] for k in keys)
    n_min = sum(cluster_rows[k][5] for k in keys)
    tot_O, tot_E = float(Os.sum()), float(Es.sum())
    ratio = tot_O / tot_E if tot_E > 0 else float("nan")

    zero_var = [keys[i] for i in range(len(keys)) if Vs[i] <= 0.0]
    zs = np.array([(Os[i] - Es[i]) / math.sqrt(Vs[i]) for i in range(len(keys)) if Vs[i] > 0.0], dtype=float)
    k_z = len(zs)
    if k_z == 0:
        p_val = float("nan")
    elif k_z <= 16:
        obs = float(zs.sum())
        cnt = 0
        tot = 1 << k_z
        for s in product((-1.0, 1.0), repeat=k_z):
            val = sum(a * b for a, b in zip(s, zs))
            if two_sided:
                if abs(val) >= abs(obs) - 1e-12:
                    cnt += 1
            else:
                if val <= obs + 1e-12:
                    cnt += 1
        p_val = cnt / tot
    else:
        rng_f = np.random.default_rng(seed)
        obs = float(zs.sum())
        signs = rng_f.choice([-1.0, 1.0], size=(n_mc_flip, k_z))
        sums = signs @ zs
        if two_sided:
            p_val = float(np.mean(np.abs(sums) >= abs(obs) - 1e-12))
        else:
            p_val = float(np.mean(sums <= obs + 1e-12))

    rng = np.random.default_rng(seed)
    k = len(keys)
    idx = rng.integers(0, k, size=(n_boot, k))
    bO = Os[idx].sum(axis=1)
    bE = Es[idx].sum(axis=1)
    valid = bE > 0
    rats = bO[valid] / bE[valid]
    boot_lo, boot_hi = (float(np.quantile(rats, 0.025)), float(np.quantile(rats, 0.975))) if len(rats) else (float("nan"), float("nan"))

    if k > 1:
        loos = [(tot_O - Os[i]) / (tot_E - Es[i]) for i in range(k) if (tot_E - Es[i]) > 0]
        loo_min, loo_max = min(loos), max(loos)
    else:
        loo_min, loo_max = float("nan"), float("nan")

    return {
        "n_clusters": k,
        "n_min": n_min,
        "O": tot_O,
        "E": tot_E,
        "V": float(Vs.sum()),
        "ratio": ratio,
        "p": p_val,
        "boot_lo": boot_lo,
        "boot_hi": boot_hi,
        "loo_min": loo_min,
        "loo_max": loo_max,
        "dll": (L0 - L1) / n_min if n_min > 0 else float("nan"),
        "excess_per_40": 40.0 * (tot_O - tot_E) / n_min if n_min > 0 else float("nan"),
        "zero_var": zero_var,
    }


def passes_detection(st: dict, require_dll: bool = True) -> bool:
    if st["n_clusters"] == 0 or not math.isfinite(st["ratio"]) or not math.isfinite(st["p"]):
        return False
    ok = (
        st["ratio"] < 1.0
        and st["p"] < 0.05
        and math.isfinite(st["boot_hi"]) and st["boot_hi"] < 1.0
        and math.isfinite(st["loo_max"]) and st["loo_max"] < 1.0
    )
    if require_dll:
        ok = ok and math.isfinite(st["dll"]) and st["dll"] > 0.0
    return ok


# ---------------------------------------------------------------------------
# Dataset evaluation pipeline
# ---------------------------------------------------------------------------

def collect_baseline_arrays(series_list: List[TagSeries]) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return (raw_feats, y_buzz, y_absv, clusters) for all pure-baseline eligible rows."""
    fs, yb, yv, cs = [], [], [], []
    for ts in series_list:
        rows = ts.rows
        for i in range(len(rows)):
            if has_five_prior(rows, i, require_baseline=True):
                fs.append(raw_features(rows, i))
                yb.append(float(rows[i].buzz))
                yv.append(abs(rows[i].depth - rows[i - 1].depth) / 100.0)
                cs.append(ts.cluster)
    return (
        np.array(fs, dtype=float),
        np.array(yb, dtype=float),
        np.array(yv, dtype=float),
        np.array(cs, dtype=object),
    )


def build_placebo_windows(series_list: List[TagSeries], width: int = 41) -> List[Tuple[str, str, str, List[int]]]:
    """Tile every contiguous run of pure baseline (after first 5 rows) into non-overlapping 41-min windows.
    Returns list of (cluster, tag, stratum, indices)."""
    wins = []
    for ts in series_list:
        rows = ts.rows
        n = len(rows)
        i = 0
        while i < n:
            if rows[i].label != "baseline":
                i += 1
                continue
            j = i + 1
            while j < n and rows[j].label == "baseline" and rows[j].t_step_ok:
                j += 1
            a = i + 5
            while a + width <= j:
                s = prior_stratum(rows, a)
                wins.append((ts.cluster, ts.tag, s, list(range(a, a + width))))
                a += width
            i = j
    return wins


def evaluate_dataset(
    name: str,
    series_list: List[TagSeries],
    mode: str = "full",
    cluster_override: Optional[Dict[str, str]] = None,
) -> dict:
    if cluster_override is not None:
        series_list = [TagSeries(ts.dataset, cluster_override.get(ts.tag, ts.cluster), ts.tag, ts.rows) for ts in series_list]
    by_tag = {ts.tag: ts for ts in series_list}
    eps = extract_episodes(series_list)
    clusters = sorted({ts.cluster for ts in series_list})

    # Precompute pure baseline arrays
    bf, by, bv, bc = collect_baseline_arrays(series_list)

    # Fit out-of-cluster H0 models (one per held-out cluster)
    h0_models: Dict[str, LogisticModel] = {}
    h0_buzz_models: Dict[str, LogisticModel] = {}
    vel_models: Dict[str, RidgeOLS] = {}
    for c in clusters:
        mask = bc != c
        h0_models[c] = fit_logistic(bf[mask], by[mask], lam=1.0, mode=mode)
        if mode == "full":
            h0_buzz_models[c] = fit_logistic(bf[mask], by[mask], lam=1.0, mode="buzz")
            vel_models[c] = fit_ridge(bf[mask], bv[mask], lam=1.0)

    # Compute out-of-cluster logits on every active minute (needed for OOF beta in H1_exp)
    act_rows_by_cluster: Dict[str, Tuple[np.ndarray, np.ndarray]] = {}
    for c in clusters:
        offs, ys = [], []
        for ep in eps:
            if ep.cluster == c and ep.kind == "active" and ep.scored_indices:
                rows = by_tag[ep.tag].rows
                rf = np.array([raw_features(rows, k) for k in ep.scored_indices], dtype=float)
                offs.append(h0_models[c].predict_logit(rf))
                ys.append(np.array([float(rows[k].buzz) for k in ep.scored_indices], dtype=float))
        if offs:
            act_rows_by_cluster[c] = (np.concatenate(offs), np.concatenate(ys))

    # Fit OOF beta (exposure logit shift) strictly on OTHER exposed clusters
    betas: Dict[str, float] = {}
    for c in clusters:
        other_off = [v[0] for k, v in act_rows_by_cluster.items() if k != c]
        other_y = [v[1] for k, v in act_rows_by_cluster.items() if k != c]
        if other_off:
            betas[c] = fit_offset_slope(np.concatenate(other_off), None, np.concatenate(other_y), lam=1.0)
        else:
            betas[c] = 0.0

    # Score every episode (primary, shift, buzz-only, velocity)
    ep_records = []
    for ep in eps:
        rows = by_tag[ep.tag].rows
        m = h0_models[ep.cluster]
        beta = betas[ep.cluster]
        rec = {
            "dataset": ep.dataset,
            "cluster": ep.cluster,
            "tag": ep.tag,
            "episode_id": ep.episode_id,
            "kind": ep.kind,
            "raw_session": ep.raw_session,
            "observable_start": int(ep.observable_start),
            "focal": int(ep.focal),
            "order_on_tag": ep.order_on_tag,
            "duration_min": ep.duration_min,
            "n_scored": len(ep.scored_indices),
            "stratum": ep.stratum,
            "max_dose": "" if ep.max_dose is None else f"{ep.max_dose:.3f}",
            "O_buzz": 0.0, "E_buzz": 0.0, "V_buzz": 0.0, "ll0": 0.0, "ll1": 0.0,
            "E_buzz_only": 0.0, "V_buzz_only": 0.0,
            "O_absv": 0.0, "E_absv": 0.0, "se0_absv": 0.0,
            "n_shift": len(ep.shift_indices),
            "O_shift": 0.0, "E_shift": 0.0, "V_shift": 0.0, "ll0_shift": 0.0, "ll1_shift": 0.0,
            "dose_arr": [], "logit0_arr": [], "y_arr": [],
        }
        if ep.scored_indices:
            rf = np.array([raw_features(rows, k) for k in ep.scored_indices], dtype=float)
            yy = np.array([float(rows[k].buzz) for k in ep.scored_indices], dtype=float)
            logit0 = m.predict_logit(rf)
            p0 = sigmoid(logit0)
            p1 = sigmoid(logit0 + beta)
            rec["O_buzz"] = float(yy.sum())
            rec["E_buzz"] = float(p0.sum())
            rec["V_buzz"] = float(np.sum(p0 * (1.0 - p0)))
            rec["ll0"] = bernoulli_nll(p0, yy)
            rec["ll1"] = bernoulli_nll(p1, yy)
            if mode == "full":
                pb = h0_buzz_models[ep.cluster].predict_proba(rf)
                rec["E_buzz_only"] = float(pb.sum())
                rec["V_buzz_only"] = float(np.sum(pb * (1.0 - pb)))
                yv = np.array([abs(rows[k].depth - rows[k - 1].depth) / 100.0 for k in ep.scored_indices], dtype=float)
                pv = vel_models[ep.cluster].predict(rf)
                rec["O_absv"] = float(yv.sum())
                rec["E_absv"] = float(pv.sum())
                rec["se0_absv"] = float(np.sum((yv - pv) ** 2))
            if ep.kind == "active":
                for j, k in enumerate(ep.scored_indices):
                    if rows[k].dose is not None:
                        rec["dose_arr"].append(float(rows[k].dose))
                        rec["logit0_arr"].append(float(logit0[j]))
                        rec["y_arr"].append(float(yy[j]))
        if ep.shift_indices:
            rfs = np.array([raw_features(rows, k) for k in ep.shift_indices], dtype=float)
            ys = np.array([float(rows[k].buzz) for k in ep.shift_indices], dtype=float)
            l0s = m.predict_logit(rfs)
            p0s = sigmoid(l0s)
            p1s = sigmoid(l0s + beta)
            rec["O_shift"] = float(ys.sum())
            rec["E_shift"] = float(p0s.sum())
            rec["V_shift"] = float(np.sum(p0s * (1.0 - p0s)))
            rec["ll0_shift"] = bernoulli_nll(p0s, ys)
            rec["ll1_shift"] = bernoulli_nll(p1s, ys)
        ep_records.append(rec)

    def agg_by_cluster(recs: List[dict], key_prefix: str = "buzz") -> Dict[str, Tuple[float, float, float, float, float, int]]:
        d: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0])
        for r in recs:
            n_k = r["n_shift"] if key_prefix == "shift" else r["n_scored"]
            if n_k <= 0:
                continue
            a = d[r["cluster"]]
            if key_prefix == "buzz":
                a[0] += r["O_buzz"]; a[1] += r["E_buzz"]; a[2] += r["V_buzz"]
                a[3] += r["ll0"]; a[4] += r["ll1"]
            elif key_prefix == "shift":
                a[0] += r["O_shift"]; a[1] += r["E_shift"]; a[2] += r["V_shift"]
                a[3] += r["ll0_shift"]; a[4] += r["ll1_shift"]
            elif key_prefix == "buzz_only":
                a[0] += r["O_buzz"]; a[1] += r["E_buzz_only"]; a[2] += r["V_buzz_only"]
            a[5] += n_k
        return {k: (v[0], v[1], v[2], v[3], v[4], int(v[5])) for k, v in d.items()}

    act_recs = [r for r in ep_records if r["kind"] == "active"]
    ctl_recs = [r for r in ep_records if r["kind"] == "control"]
    act_agg = agg_by_cluster(act_recs, "buzz")
    ctl_agg = agg_by_cluster(ctl_recs, "buzz")
    sh_agg = agg_by_cluster(act_recs, "shift")
    bo_agg = agg_by_cluster(act_recs, "buzz_only")

    # 41-min pure baseline placebo windows (OOF H0, plus T-478 flat 5-min stratum comparison!)
    wins = build_placebo_windows(series_list, width=41)
    # Precompute baseline OOF predicted probs per row
    oof_p0: Dict[Tuple[str, int], float] = {}
    oof_pv: Dict[Tuple[str, int], float] = {}
    for ts in series_list:
        rows = ts.rows
        m = h0_models[ts.cluster]
        vm = vel_models[ts.cluster] if mode == "full" else None
        idxs = [k for k in range(len(rows)) if has_five_prior(rows, k, require_baseline=True)]
        if idxs:
            rf = np.array([raw_features(rows, k) for k in idxs], dtype=float)
            ps = m.predict_proba(rf)
            for k, p in zip(idxs, ps):
                oof_p0[(ts.tag, k)] = float(p)
            if vm is not None:
                pvs = vm.predict(rf)
                for k, p in zip(idxs, pvs):
                    oof_pv[(ts.tag, k)] = float(p)

    placebo_by_stratum = defaultdict(lambda: {"windows": 0, "O": 0.0, "E": 0.0, "V": 0.0, "E_flat": 0.0, "O_vel": 0.0, "E_vel": 0.0})
    placebo_by_cluster: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0])
    # Flat past-only 5-min stratum rates per tag (exact T-478 style)
    for cl, tag, st, idxs in wins:
        rows = by_tag[tag].rows
        O = sum(rows[k].buzz for k in idxs)
        E = sum(oof_p0[(tag, k)] for k in idxs)
        V = sum(oof_p0[(tag, k)] * (1.0 - oof_p0[(tag, k)]) for k in idxs)
        # Flat past-only baseline rate in same stratum (min 20 ref rows)
        start = idxs[0]
        ref_bz = []
        for k in range(5, start):
            if has_five_prior(rows, k, require_baseline=True) and prior_stratum(rows, k) == st:
                ref_bz.append(rows[k].buzz)
        ef = (len(idxs) * (sum(ref_bz) + 1.0) / (len(ref_bz) + 2.0)) if len(ref_bz) >= 20 else float("nan")
        ps_d = placebo_by_stratum[st]
        ps_d["windows"] += 1
        ps_d["O"] += O
        ps_d["E"] += E
        ps_d["V"] += V
        if math.isfinite(ef):
            ps_d["E_flat"] += ef
            ps_d.setdefault("O_flat", 0.0)
            ps_d["O_flat"] += O
            ps_d.setdefault("w_flat", 0)
            ps_d["w_flat"] += 1
        if mode == "full":
            ov = sum(abs(rows[k].depth - rows[k - 1].depth) / 100.0 for k in idxs)
            ev = sum(oof_pv[(tag, k)] for k in idxs)
            ps_d["O_vel"] += ov
            ps_d["E_vel"] += ev
        pc = placebo_by_cluster[cl]
        pc[0] += O; pc[1] += E; pc[2] += V; pc[5] += len(idxs)

    # Random quiet-period pseudo-exposure FPR (1,000 draws, seed 0)
    # One pseudo-exposure per baseline-eligible active tag matching median active length (capped 41)
    rng_fpr = random.Random(0)
    tag_base_starts: List[Tuple[str, str, int, List[int]]] = []
    for ts in series_list:
        act_lens = [r["duration_min"] for r in act_recs if r["tag"] == ts.tag]
        if not act_lens:
            continue
        L = min(41, int(sorted(act_lens)[len(act_lens) // 2]))
        L = max(10, L)
        rows = ts.rows
        cands = []
        n = len(rows)
        i = 0
        while i < n:
            if rows[i].label != "baseline":
                i += 1
                continue
            j = i + 1
            while j < n and rows[j].label == "baseline" and rows[j].t_step_ok:
                j += 1
            for s0 in range(i + 5, j - L + 1):
                cands.append(s0)
            i = j
        if cands:
            tag_base_starts.append((ts.cluster, ts.tag, L, cands))

    fpr_hits = 0
    fpr_n = 1000
    fpr_clusters = len({x[0] for x in tag_base_starts})
    if fpr_clusters >= 5:
        for rep in range(fpr_n):
            cd: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
            for cl, tag, L, cands in tag_base_starts:
                s0 = rng_fpr.choice(cands)
                rows = by_tag[tag].rows
                for k in range(s0, s0 + L):
                    p = oof_p0[(tag, k)]
                    cd[cl][0] += rows[k].buzz
                    cd[cl][1] += p
                    cd[cl][2] += p * (1.0 - p)
                    cd[cl][3] += 1
            c_map = {k: (v[0], v[1], v[2], 0.0, 0.0, int(v[3])) for k, v in cd.items()}
            # Use fast deterministic sign-flip + bootstrap (1000 boot for speed inside FPR loop; exact LOCO)
            st_r = cluster_stats(c_map, two_sided=False, seed=rep, n_boot=1000, n_mc_flip=10000)
            if passes_detection(st_r, require_dll=False):
                fpr_hits += 1
        fpr = fpr_hits / fpr_n
    else:
        fpr = float("nan")

    # Velocity secondary test
    vel_res = None
    if mode == "full":
        vel_by_c: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
        for r in act_recs:
            if r["n_scored"] > 0:
                vc = vel_by_c[r["cluster"]]
                vc[0] += r["O_absv"]
                vc[1] += r["E_absv"]
                vc[2] += r["se0_absv"]
                vc[3] += r["n_scored"]
        diffs = np.array([(v[0] - v[1]) / v[3] for k, v in sorted(vel_by_c.items())], dtype=float)
        if len(diffs) >= 2:
            obs_d = float(diffs.sum())
            if len(diffs) <= 16:
                cnt = sum(1 for s in product((-1.0, 1.0), repeat=len(diffs)) if abs(sum(a * b for a, b in zip(s, diffs))) >= abs(obs_d) - 1e-12)
                vp = cnt / (1 << len(diffs))
            else:
                r_v = np.random.default_rng(0)
                ss = r_v.choice([-1.0, 1.0], size=(100000, len(diffs))) @ diffs
                vp = float(np.mean(np.abs(ss) >= abs(obs_d) - 1e-12))
            n_m = int(sum(v[3] for v in vel_by_c.values()))
            tot_ov = sum(v[0] for v in vel_by_c.values())
            tot_ev = sum(v[1] for v in vel_by_c.values())
            rmse0 = math.sqrt(sum(v[2] for v in vel_by_c.values()) / n_m)
            vel_res = {"n_clusters": len(diffs), "n_min": n_m, "mean_obs": tot_ov / n_m, "mean_exp": tot_ev / n_m,
                       "diff": (tot_ov - tot_ev) / n_m, "rmse0": rmse0, "p_two_sided": vp}

    # Secondary received-level dose analysis (within active minutes that have finite dose)
    dose_res = None
    d_all = np.concatenate([np.array(r["dose_arr"]) for r in act_recs if r["dose_arr"]]) if any(r["dose_arr"] for r in act_recs) else np.array([])
    if len(d_all) >= 50 and float(np.std(d_all)) > 1e-9:
        med_d = float(np.median(d_all))
        d_mu, d_sd = float(np.mean(d_all)), float(np.std(d_all))
        # OOF slope gamma on standardized dose
        low_c: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
        high_c: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
        gammas = []
        dll_dose = 0.0
        n_dose = 0
        act_by_c_d = {}
        for r in act_recs:
            if r["dose_arr"]:
                c = r["cluster"]
                act_by_c_d.setdefault(c, [[], [], []])
                act_by_c_d[c][0].extend(r["dose_arr"])
                act_by_c_d[c][1].extend(r["logit0_arr"])
                act_by_c_d[c][2].extend(r["y_arr"])
        for c, (ds, ls, ys) in sorted(act_by_c_d.items()):
            da = np.array(ds); la = np.array(ls); ya = np.array(ys)
            for dv, lv, yv in zip(da, la, ya):
                p0v = float(sigmoid(np.array([lv]))[0])
                tgt = low_c[c] if dv < med_d else high_c[c]
                tgt[0] += yv; tgt[1] += p0v; tgt[2] += p0v * (1.0 - p0v); tgt[3] += 1
            other = [v for k, v in act_by_c_d.items() if k != c]
            if other:
                od = (np.concatenate([v[0] for v in other]) - d_mu) / d_sd
                ol = np.concatenate([v[1] for v in other])
                oy = np.concatenate([v[2] for v in other])
                gm = fit_offset_slope(ol, od, oy, lam=1.0)
                gammas.append(gm)
                xd = (da - d_mu) / d_sd
                dll_dose += bernoulli_nll(sigmoid(la), ya) - bernoulli_nll(sigmoid(la + gm * xd), ya)
                n_dose += len(ya)
        low_map = {k: (v[0], v[1], v[2], 0.0, 0.0, int(v[3])) for k, v in low_c.items()}
        high_map = {k: (v[0], v[1], v[2], 0.0, 0.0, int(v[3])) for k, v in high_c.items()}
        dose_res = {
            "median_dose": med_d,
            "n_dose": n_dose,
            "mean_gamma": float(np.mean(gammas)) if gammas else float("nan"),
            "dll_per_min": dll_dose / n_dose if n_dose else float("nan"),
            "low": cluster_stats(low_map, n_boot=5000),
            "high": cluster_stats(high_map, n_boot=5000),
        }

    # Coverage stats
    n_act_tot = len(act_recs)
    n_act_scored = sum(1 for r in act_recs if r["n_scored"] > 0)
    n_act_obs = sum(1 for r in act_recs if r["observable_start"])
    n_act_obs_scored = sum(1 for r in act_recs if r["observable_start"] and r["n_scored"] > 0)
    n_ctl_tot = len(ctl_recs)
    n_ctl_scored = sum(1 for r in ctl_recs if r["n_scored"] > 0)

    act_st = cluster_stats(act_agg)
    ctl_st = cluster_stats(ctl_agg)
    sh_st = cluster_stats(sh_agg)
    bo_st = cluster_stats(bo_agg)
    pl_map = {k: (v[0], v[1], v[2], 0.0, 0.0, int(v[5])) for k, v in placebo_by_cluster.items()}
    pl_tot_O = sum(v["O"] for v in placebo_by_stratum.values())
    pl_tot_E = sum(v["E"] for v in placebo_by_stratum.values())
    pl_tot_w = sum(v["windows"] for v in placebo_by_stratum.values())
    pl_ratio = pl_tot_O / pl_tot_E if pl_tot_E > 0 else float("nan")

    # Evaluate frozen gates
    g1_cov = (n_act_tot > 0 and n_act_scored / n_act_tot >= 0.80 and (n_act_obs == 0 or n_act_obs_scored / n_act_obs >= 0.80))
    strata_ok = all(
        (0.80 <= (d["O"] / d["E"]) <= 1.20)
        for d in placebo_by_stratum.values()
        if d["windows"] >= 20 and d["E"] > 0
    )
    fpr_ok = True if not math.isfinite(fpr) else (fpr <= 0.08)
    g2_cal = (math.isfinite(pl_ratio) and 0.90 <= pl_ratio <= 1.10 and strata_ok and fpr_ok)
    g3_det = passes_detection(act_st, require_dll=True)
    ctl_pass = passes_detection(ctl_st, require_dll=False)
    sh_pass = (sh_st["n_clusters"] >= 3) and passes_detection(sh_st, require_dll=False)
    g4_spec = (not ctl_pass) and (not sh_pass)

    if not g1_cov:
        verdict = "INCONCLUSIVE_FOR_COVERAGE"
    elif not g2_cal:
        verdict = "FAIL_PLACEBO_CALIBRATION"
    elif not g3_det:
        verdict = "FAIL_DETECTION"
    elif ctl_pass:
        verdict = "CONFOUNDED_OR_VESSEL_EFFECT"
    elif sh_pass:
        verdict = "CONFOUNDED_PRE_ONSET_SHIFT"
    else:
        verdict = "PASS"

    return {
        "name": name,
        "verdict": verdict,
        "gates": {"coverage": g1_cov, "calibration": g2_cal, "detection": g3_det, "specificity": g4_spec},
        "coverage": {"act_scored": n_act_scored, "act_total": n_act_tot, "obs_scored": n_act_obs_scored, "obs_total": n_act_obs,
                     "ctl_scored": n_ctl_scored, "ctl_total": n_ctl_tot},
        "active": act_st,
        "control": ctl_st,
        "shift": sh_st,
        "buzz_only": bo_st,
        "active_agg": act_agg,
        "control_agg": ctl_agg,
        "shift_agg": sh_agg,
        "placebo_strata": dict(placebo_by_stratum),
        "placebo_total": {"windows": pl_tot_w, "O": pl_tot_O, "E": pl_tot_E, "ratio": pl_ratio},
        "placebo_by_cluster": pl_map,
        "fpr": {"hits": fpr_hits if fpr_clusters >= 5 else 0, "n": fpr_n if fpr_clusters >= 5 else 0,
                "clusters": fpr_clusters, "rate": fpr, "ci": wilson_ci(fpr_hits, fpr_n) if fpr_clusters >= 5 else (float("nan"), float("nan"))},
        "velocity": vel_res,
        "dose": dose_res,
        "betas": betas,
        "h0_models": h0_models,
        "full_h0": fit_logistic(bf, by, lam=1.0, mode=mode),
        "full_beta": fit_offset_slope(
            np.concatenate([v[0] for v in act_rows_by_cluster.values()]),
            None,
            np.concatenate([v[1] for v in act_rows_by_cluster.values()]),
            lam=1.0,
        ) if act_rows_by_cluster else 0.0,
        "ep_records": ep_records,
        "oof_p0": oof_p0,
    }


def cross_transfer(src_name: str, src_res: dict, tgt_name: str, tgt_series: List[TagSeries]) -> dict:
    m = src_res["full_h0"]
    beta = src_res["full_beta"]
    eps = extract_episodes(tgt_series)
    by_tag = {ts.tag: ts for ts in tgt_series}
    act_c: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0, 0])
    for ep in eps:
        if ep.kind != "active" or not ep.scored_indices:
            continue
        rows = by_tag[ep.tag].rows
        rf = np.array([raw_features(rows, k) for k in ep.scored_indices], dtype=float)
        yy = np.array([float(rows[k].buzz) for k in ep.scored_indices], dtype=float)
        l0 = m.predict_logit(rf)
        p0 = sigmoid(l0)
        p1 = sigmoid(l0 + beta)
        a = act_c[ep.cluster]
        a[0] += float(yy.sum()); a[1] += float(p0.sum()); a[2] += float(np.sum(p0 * (1.0 - p0)))
        a[3] += bernoulli_nll(p0, yy); a[4] += bernoulli_nll(p1, yy); a[5] += len(ep.scored_indices)
    act_map = {k: (v[0], v[1], v[2], v[3], v[4], int(v[5])) for k, v in act_c.items()}
    # Placebo check under transferred model
    wins = build_placebo_windows(tgt_series, width=41)
    pO, pE = 0.0, 0.0
    for _, tag, _, idxs in wins:
        rows = by_tag[tag].rows
        rf = np.array([raw_features(rows, k) for k in idxs], dtype=float)
        ps = m.predict_proba(rf)
        pO += sum(rows[k].buzz for k in idxs)
        pE += float(ps.sum())
    return {
        "src": src_name,
        "tgt": tgt_name,
        "active": cluster_stats(act_map),
        "placebo_windows": len(wins),
        "placebo_O": pO,
        "placebo_E": pE,
        "placebo_ratio": pO / pE if pE > 0 else float("nan"),
    }


def power_calibration(all_series: List[TagSeries], all_results: Dict[str, dict]) -> Tuple[List[dict], List[dict]]:
    """Planted thinning power & MDE80 on real pure Baseline recordings (with autoregressive propagation)
    plus non-propagated diagnostic."""
    # Gather one baseline window per baseline-eligible tag (up to 41 min, >= 20 min)
    tag_windows: List[Tuple[str, str, TagSeries, int, int]] = []  # (dataset, cluster, ts, start, end)
    for ts in all_series:
        rows = ts.rows
        n = len(rows)
        best = None
        i = 0
        while i < n:
            if rows[i].label != "baseline":
                i += 1
                continue
            j = i + 1
            while j < n and rows[j].label == "baseline" and rows[j].t_step_ok:
                j += 1
            avail = j - (i + 5)
            if avail >= 20:
                if best is None or avail > best[0]:
                    best = (avail, i + 5, min(i + 5 + 41, j))
            i = j
        if best is not None:
            tag_windows.append((ts.dataset, ts.cluster, ts, best[1], best[2]))

    # Group by (dataset, cluster) so each sampled cluster brings all its baseline-eligible tags
    by_dc: Dict[Tuple[str, str], List[Tuple[TagSeries, int, int]]] = defaultdict(list)
    for ds, cl, ts, s0, s1 in tag_windows:
        by_dc[(ds, cl)].append((ts, s0, s1))
    dc_keys = sorted(by_dc)

    def _window_stats_thinned(ts: TagSeries, s0: int, s1: int, m: LogisticModel, ret: float, rng: np.random.Generator, propagate: bool) -> Tuple[float, float, float, int]:
        rows = ts.rows
        # Copy buzz sequence only around [s0-5, s1)
        bz = [rows[k].buzz for k in range(s0 - 5, s1)]
        L = s1 - s0
        # Precompute depth features once
        d_feat = []
        for idx in range(s0, s1):
            d1 = max(0.0, rows[idx - 1].depth)
            d2 = max(0.0, rows[idx - 2].depth)
            d5 = max(0.0, rows[idx - 5].depth)
            ld = math.log1p(d1)
            d_feat.append((ld, (d1 - d2) / 100.0, (d1 - d5) / 400.0, abs(d1 - d2) / 100.0))
        # Fast standardized weights
        keep = m.keep
        mu = m.mu
        sd = m.sd
        w0 = float(m.w[0])
        ws = m.w[1:]
        O = E = V = 0.0
        for off in range(L):
            pos = 5 + off
            if propagate:
                b1, b2 = float(bz[pos - 1]), float(bz[pos - 2])
                b3_5 = (bz[pos - 3] + bz[pos - 4] + bz[pos - 5]) / 3.0
            else:
                orig_idx = s0 + off
                b1, b2 = float(rows[orig_idx - 1].buzz), float(rows[orig_idx - 2].buzz)
                b3_5 = (rows[orig_idx - 3].buzz + rows[orig_idx - 4].buzz + rows[orig_idx - 5].buzz) / 3.0
            ld, v1, v4, av1 = d_feat[off]
            full_x = np.array([b1, b2, b3_5, ld, (ld - m.mean_ld) ** 2, v1, v4, av1], dtype=float)[keep]
            z = max(-35.0, min(35.0, w0 + float(np.dot((full_x - mu) / sd, ws))))
            p = 1.0 / (1.0 + math.exp(-z))
            y = bz[pos]
            if y == 1 and ret < 1.0 and rng.random() >= ret:
                y = 0
                if propagate:
                    bz[pos] = 0
            O += y
            E += p
            V += p * (1.0 - p)
        return (O, E, V, L)

    # Precompute for speed: for each (dc, ret), draw 600 independent realizations
    rets = [1.00, 0.85, 0.70, 0.55, 0.40, 0.25]
    sample_sizes = [5, 8, 12, 20, 28]
    n_reps = 500
    rng = np.random.default_rng(0)

    def _run_grid(propagate: bool) -> List[dict]:
        # Precompute pool of K_pool = 400 realizations per (dc, ret) to keep runtime < 10 s
        pool_n = 250
        cache: Dict[float, Tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
        for ret in rets:
            Om = np.zeros((len(dc_keys), pool_n), dtype=float)
            Em = np.zeros((len(dc_keys), pool_n), dtype=float)
            Vm = np.zeros((len(dc_keys), pool_n), dtype=float)
            for ci, dc in enumerate(dc_keys):
                ds, cl = dc
                m = all_results[ds]["h0_models"][cl]
                items = by_dc[dc]
                for ri in range(pool_n):
                    o_c = e_c = v_c = 0.0
                    for ts, s0, s1 in items:
                        o, e, v, _ = _window_stats_thinned(ts, s0, s1, m, ret, rng, propagate=propagate)
                        o_c += o; e_c += e; v_c += v
                    Om[ci, ri] = o_c
                    Em[ci, ri] = e_c
                    Vm[ci, ri] = v_c
            cache[ret] = (Om, Em, Vm)

        out = []
        for N in sample_sizes:
            for ret in rets:
                Om, Em, Vm = cache[ret]
                hits = 0
                for rep in range(n_reps):
                    c_idx = rng.integers(0, len(dc_keys), size=N)
                    r_idx = rng.integers(0, pool_n, size=N)
                    Os = Om[c_idx, r_idx]
                    Es = Em[c_idx, r_idx]
                    Vs = Vm[c_idx, r_idx]
                    tot_O, tot_E = float(Os.sum()), float(Es.sum())
                    if tot_E <= 0 or tot_O >= tot_E:
                        continue
                    # Fast LOCO max < 1
                    loos_ok = all((tot_O - Os[j]) < (tot_E - Es[j]) for j in range(N) if (tot_E - Es[j]) > 0)
                    if not loos_ok:
                        continue
                    # Fast one-sided cluster sign-flip p < 0.05
                    zs = np.array([(Os[j] - Es[j]) / math.sqrt(Vs[j]) for j in range(N) if Vs[j] > 0.0], dtype=float)
                    if len(zs) == 0:
                        continue
                    obs = float(zs.sum())
                    if len(zs) <= 12:
                        cnt = 0
                        tot = 1 << len(zs)
                        for s in product((-1.0, 1.0), repeat=len(zs)):
                            if sum(a * b for a, b in zip(s, zs)) <= obs + 1e-12:
                                cnt += 1
                        p = cnt / tot
                    else:
                        sg = rng.choice([-1.0, 1.0], size=(4000, len(zs)))
                        p = float(np.mean((sg @ zs) <= obs + 1e-12))
                    if p >= 0.05:
                        continue
                    # Fast cluster bootstrap UB < 1 (1,000 draws)
                    bidx = rng.integers(0, N, size=(1000, N))
                    bO = Os[bidx].sum(axis=1)
                    bE = Es[bidx].sum(axis=1)
                    valid = bE > 0
                    if float(np.quantile(bO[valid] / bE[valid], 0.975)) < 1.0:
                        hits += 1
                lo, hi = wilson_ci(hits, n_reps)
                out.append({"propagate": int(propagate), "N_clusters": N, "retention": ret,
                            "suppression": round(1.0 - ret, 2), "hits": hits, "reps": n_reps,
                            "power": hits / n_reps, "ci_lo": lo, "ci_hi": hi})
        return out

    prop_rows = _run_grid(propagate=True)
    noprop_rows = _run_grid(propagate=False)
    return prop_rows, noprop_rows


def empirical_bootstrap_power(pooled_agg: Dict[str, Tuple[float, float, float, float, float, int]]) -> List[dict]:
    keys = sorted(pooled_agg)
    Os = np.array([pooled_agg[k][0] for k in keys], dtype=float)
    Es = np.array([pooled_agg[k][1] for k in keys], dtype=float)
    Vs = np.array([pooled_agg[k][2] for k in keys], dtype=float)
    rng = np.random.default_rng(0)
    out = []
    for N in [5, 8, 10, 12, 15, 20, 28]:
        hits = 0
        reps = 2000
        for _ in range(reps):
            idx = rng.integers(0, len(keys), size=N)
            o_s, e_s, v_s = Os[idx], Es[idx], Vs[idx]
            tot_O, tot_E = float(o_s.sum()), float(e_s.sum())
            if tot_E <= 0 or tot_O >= tot_E:
                continue
            if not all((tot_O - o_s[j]) < (tot_E - e_s[j]) for j in range(N) if (tot_E - e_s[j]) > 0):
                continue
            zs = np.array([(o_s[j] - e_s[j]) / math.sqrt(v_s[j]) for j in range(N) if v_s[j] > 0], dtype=float)
            if len(zs) == 0:
                continue
            obs = float(zs.sum())
            if len(zs) <= 12:
                cnt = sum(1 for s in product((-1.0, 1.0), repeat=len(zs)) if sum(a * b for a, b in zip(s, zs)) <= obs + 1e-12)
                p = cnt / (1 << len(zs))
            else:
                sg = rng.choice([-1.0, 1.0], size=(4000, len(zs)))
                p = float(np.mean((sg @ zs) <= obs + 1e-12))
            if p >= 0.05:
                continue
            bi = rng.integers(0, N, size=(1000, N))
            bO = o_s[bi].sum(axis=1)
            bE = e_s[bi].sum(axis=1)
            if float(np.quantile(bO[bE > 0] / bE[bE > 0], 0.975)) < 1.0:
                hits += 1
        lo, hi = wilson_ci(hits, reps)
        out.append({"N_clusters": N, "hits": hits, "reps": reps, "power": hits / reps, "ci_lo": lo, "ci_hi": hi})
    return out


# ---------------------------------------------------------------------------
# Self-test (synthetic data only; zero access to real whale records)
# ---------------------------------------------------------------------------

def selftest() -> None:
    # 1. Logistic regression optimality (gradient ~ 0)
    rng = np.random.default_rng(42)
    n = 400
    rf = rng.normal(size=(n, 7))
    rf[:, 0] = rng.integers(0, 2, size=n)
    rf[:, 1] = rng.integers(0, 2, size=n)
    rf[:, 2] = rng.uniform(0, 1, size=n)
    rf[:, 3] = rng.uniform(0, 7, size=n)
    rf[:, 6] = np.abs(rf[:, 4])
    true_p = sigmoid(-1.0 + 1.5 * rf[:, 0] - 0.3 * rf[:, 3])
    y = (rng.uniform(size=n) < true_p).astype(float)
    m = fit_logistic(rf, y, lam=1.0, mode="full")
    X = build_design(rf, m.mean_ld, "full")[:, m.keep]
    Xs = (X - m.mu) / m.sd
    Xa = np.hstack([np.ones((n, 1)), Xs])
    p = sigmoid(Xa @ m.w)
    grad = Xa.T @ (p - y) + np.r_[0.0, 1.0 * m.w[1:]]
    assert float(np.max(np.abs(grad))) < 1e-8, f"Gradient too large: {grad}"

    # 2. Exact sign-flip p-value check
    cm = {f"c{i}": (1.0, 4.0, 3.0, 10.0, 8.0, 20) for i in range(5)}
    st = cluster_stats(cm)
    assert abs(st["p"] - 1.0 / 32.0) < 1e-12, st["p"]
    assert abs(st["ratio"] - 0.25) < 1e-12
    assert passes_detection(st, require_dll=True)

    # 3. Null data calibration (no effect -> unbiased O/E ~ 1)
    O_tot = E_tot = 0.0
    for i in range(20):
        rows = []
        b = 0
        for t in range(100):
            p_b = 0.7 if b == 1 else 0.1
            b = 1 if rng.random() < p_b else 0
            rows.append(MinuteRow(float(t * 60), t > 0, b, 200.0 + 10.0 * rng.normal(), "baseline", "Base", None))
        ts = TagSeries("SYN", f"c{i}", f"t{i}", rows)
        if i == 0:
            syn_list = [ts]
        else:
            syn_list.append(ts)
    bf, by, _, bc = collect_baseline_arrays(syn_list)
    mh = fit_logistic(bf[bc != "c0"], by[bc != "c0"], lam=1.0, mode="full")
    test_rows = syn_list[0].rows
    idxs = [k for k in range(len(test_rows)) if has_five_prior(test_rows, k, require_baseline=True)]
    ps = mh.predict_proba(np.array([raw_features(test_rows, k) for k in idxs]))
    assert 0.05 < float(ps.mean()) < 0.6
    # Verify non-empty baseline array
    assert len(idxs) == 95
    # Verify episode builder scores start-of-record run from offset 5
    ep_rows = [MinuteRow(float(t * 60), t > 0, 0, 100.0, "active", "SON", 150.0) for t in range(10)]
    eps = extract_episodes([TagSeries("SYN", "c0", "t0", ep_rows)])
    assert len(eps) == 1 and not eps[0].observable_start and len(eps[0].scored_indices) == 5
    # Verify wilson_ci bounds
    lo, hi = wilson_ci(0, 100)
    assert lo == 0.0 and 0.03 < hi < 0.04
    print("SELFTEST_OK")


# ---------------------------------------------------------------------------
# Main runner & TSV export
# ---------------------------------------------------------------------------

def _fmt_stat(label: str, st: dict) -> str:
    return (
        f"  {label:22s}: clusters={st['n_clusters']:2d} min={st['n_min']:5d} "
        f"O={st['O']:.1f} E={st['E']:.2f} O/E={st['ratio']:.4f} "
        f"ex/40m={st['excess_per_40']:+.2f} p={st['p']:.5f} "
        f"boot95=[{st['boot_lo']:.4f},{st['boot_hi']:.4f}] "
        f"LOCO=[{st['loo_min']:.4f},{st['loo_max']:.4f}] dLL={st['dll']:+.5f}"
    )


def main(argv: Sequence[str]) -> None:
    if len(argv) >= 2 and argv[1] == "--selftest":
        selftest()
        return
    if len(argv) < 2:
        raise SystemExit("Usage: continuous_pos_control.py <inputs_dir> [--write-tsv <out_dir>]")
    inputs_dir = Path(argv[1])
    out_dir: Optional[Path] = None
    if "--write-tsv" in argv:
        out_dir = Path(argv[argv.index("--write-tsv") + 1])
        out_dir.mkdir(parents=True, exist_ok=True)

    verify_inputs(inputs_dir)
    s23 = load_s23(inputs_dir / "S23/spermwhale_sonar_state_series.csv")
    s148 = load_s148m_1617(inputs_dir / "S148M/Manuscript_mtab_etab.Rd")
    s160 = load_s160w(inputs_dir / "S160W/Supplementary_data.Rdata")

    datasets = [("S23", s23), ("S148M_1617", s148), ("S160W", s160)]
    results: Dict[str, dict] = {}
    for name, sl in datasets:
        res = evaluate_dataset(name, sl, mode="full")
        results[name] = res
        cv = res["coverage"]
        print(f"\n=== {name} · VERDICT: {res['verdict']} · GATES={res['gates']} ===")
        print(
            f"  Coverage: active runs {cv['act_scored']}/{cv['act_total']} "
            f"(observable starts {cv['obs_scored']}/{cv['obs_total']}); "
            f"control runs {cv['ctl_scored']}/{cv['ctl_total']}"
        )
        print(_fmt_stat("Active (primary)", res["active"]))
        print(_fmt_stat("Control (NS/PB/app)", res["control"]))
        print(_fmt_stat("Pre-onset shift", res["shift"]))
        print(_fmt_stat("Active (buzz-only H0)", res["buzz_only"]))
        pt = res["placebo_total"]
        fp = res["fpr"]
        print(
            f"  Placebo 41-min total  : windows={pt['windows']} O={pt['O']:.0f} E={pt['E']:.2f} O/E={pt['ratio']:.4f}"
        )
        for st in ("0", "1", "2+"):
            if st in res["placebo_strata"]:
                d = res["placebo_strata"][st]
                rr = d["O"] / d["E"] if d["E"] > 0 else float("nan")
                rf_s = (
                    f"{d['O_flat'] / d['E_flat']:.4f} (w={d['w_flat']})"
                    if d.get("E_flat", 0) > 0
                    else "n/a"
                )
                print(f"    stratum {st:2s}: w={d['windows']:3d} O={d['O']:.0f} E={d['E']:.2f} O/E={rr:.4f} | T478_flat={rf_s}")
        print(
            f"  Quiet-period FPR      : {fp['hits']}/{fp['n']} ({fp['rate']:.4f}) "
            f"wilson95=[{fp['ci'][0]:.4f},{fp['ci'][1]:.4f}] (clusters={fp['clusters']})"
        )
        if res["velocity"] is not None:
            v = res["velocity"]
            print(
                f"  Velocity |dz/dt|      : clusters={v['n_clusters']} min={v['n_min']} "
                f"O={v['mean_obs']:.4f} E={v['mean_exp']:.4f} diff={v['diff']:+.4f} "
                f"rmse0={v['rmse0']:.4f} p2={v['p_two_sided']:.5f}"
            )
        if res["dose"] is not None:
            dr = res["dose"]
            print(
                f"  Dose (median={dr['median_dose']:.2f}) : n={dr['n_dose']} mean_gamma={dr['mean_gamma']:+.4f} "
                f"dLL={dr['dll_per_min']:+.5f}"
            )
            print(_fmt_stat("  Low dose (<med)", dr["low"]))
            print(_fmt_stat("  High dose (>=med)", dr["high"]))

        # Sub-type breakdown (no vote)
        sub_types = sorted({r["raw_session"] for r in res["ep_records"]})
        print("  By session type:")
        for stype in sub_types:
            sr = [r for r in res["ep_records"] if r["raw_session"] == stype and r["n_scored"] > 0]
            if not sr:
                continue
            o = sum(r["O_buzz"] for r in sr)
            e = sum(r["E_buzz"] for r in sr)
            l0 = sum(r["ll0"] for r in sr)
            l1 = sum(r["ll1"] for r in sr)
            nm = sum(r["n_scored"] for r in sr)
            print(f"    {stype:22s}: eps={len(sr):2d} cl={len({r['cluster'] for r in sr}):2d} min={nm:4d} O={o:.0f} E={e:.2f} O/E={o/e if e else float('nan'):.4f} dLL={(l0-l1)/nm:+.5f}")

        # Focal vs companion & first vs later (S148M / S160W)
        if name in ("S148M_1617", "S160W"):
            for label, pred in [
                ("first active run", lambda r: r["kind"] == "active" and r["order_on_tag"] == 1),
                ("later active runs", lambda r: r["kind"] == "active" and r["order_on_tag"] > 1),
                ("focal=1 active", lambda r: r["kind"] == "active" and r["focal"] == 1),
                ("focal=0 active", lambda r: r["kind"] == "active" and r["focal"] == 0),
            ]:
                sr = [r for r in res["ep_records"] if pred(r) and r["n_scored"] > 0]
                if sr:
                    o = sum(r["O_buzz"] for r in sr); e = sum(r["E_buzz"] for r in sr); nm = sum(r["n_scored"] for r in sr)
                    print(f"    [{label:18s}]: eps={len(sr):2d} cl={len({r['cluster'] for r in sr}):2d} min={nm:4d} O={o:.0f} E={e:.2f} O/E={o/e if e else float('nan'):.4f}")

    # Pooled ensemble across A + B + C (namespaced clusters)
    def _ns(name: str, d: dict) -> dict:
        return {f"{name}:{k}": v for k, v in d.items()}

    p_act, p_ctl, p_sh, p_pl = {}, {}, {}, {}
    p_strata = defaultdict(lambda: {"windows": 0, "O": 0.0, "E": 0.0, "V": 0.0, "O_flat": 0.0, "E_flat": 0.0, "w_flat": 0})
    for name, _ in datasets:
        r = results[name]
        p_act.update(_ns(name, r["active_agg"]))
        p_ctl.update(_ns(name, r["control_agg"]))
        p_sh.update(_ns(name, r["shift_agg"]))
        p_pl.update(_ns(name, r["placebo_by_cluster"]))
        for st, d in r["placebo_strata"].items():
            ps = p_strata[st]
            for k in ("windows", "O", "E", "V"):
                ps[k] += d[k]
            if d.get("E_flat", 0) > 0:
                ps["O_flat"] += d["O_flat"]
                ps["E_flat"] += d["E_flat"]
                ps["w_flat"] += d["w_flat"]

    pa = cluster_stats(p_act)
    pc = cluster_stats(p_ctl)
    ps = cluster_stats(p_sh)
    tot_p_O = sum(d["O"] for d in p_strata.values())
    tot_p_E = sum(d["E"] for d in p_strata.values())
    tot_p_w = sum(d["windows"] for d in p_strata.values())
    tot_p_ratio = tot_p_O / tot_p_E if tot_p_E > 0 else float("nan")
    tot_act_runs = sum(results[n]["coverage"]["act_total"] for n, _ in datasets)
    tot_act_scored = sum(results[n]["coverage"]["act_scored"] for n, _ in datasets)
    tot_obs = sum(results[n]["coverage"]["obs_total"] for n, _ in datasets)
    tot_obs_scored = sum(results[n]["coverage"]["obs_scored"] for n, _ in datasets)

    # Pooled quiet-period FPR (from all baseline-eligible active tags across A+B+C)
    tot_fpr_hits = sum(results[n]["fpr"]["hits"] for n, _ in datasets)
    tot_fpr_n = sum(results[n]["fpr"]["n"] for n, _ in datasets)
    # Also compute true pooled FPR simultaneously across all 3 datasets
    all_series = s23 + s148 + s160
    by_dt_tag = {(ts.dataset, ts.tag): ts for ts in all_series}
    rng_p = random.Random(0)
    pooled_fpr_src = []
    for name, sl in datasets:
        act_r = [r for r in results[name]["ep_records"] if r["kind"] == "active"]
        for ts in sl:
            al = [r["duration_min"] for r in act_r if r["tag"] == ts.tag]
            if not al:
                continue
            L = max(10, min(41, int(sorted(al)[len(al) // 2])))
            rows = ts.rows
            cands = []
            i = 0
            while i < len(rows):
                if rows[i].label != "baseline":
                    i += 1; continue
                j = i + 1
                while j < len(rows) and rows[j].label == "baseline" and rows[j].t_step_ok:
                    j += 1
                cands.extend(range(i + 5, j - L + 1))
                i = j
            if cands:
                pooled_fpr_src.append((name, f"{name}:{ts.cluster}", ts.tag, L, cands))
    p_fpr_hits = 0
    for rep in range(1000):
        cd = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
        for ds, cl, tag, L, cands in pooled_fpr_src:
            s0 = rng_p.choice(cands)
            rows = by_dt_tag[(ds, tag)].rows
            op = results[ds]["oof_p0"]
            for k in range(s0, s0 + L):
                p = op[(tag, k)]
                cd[cl][0] += rows[k].buzz
                cd[cl][1] += p
                cd[cl][2] += p * (1.0 - p)
                cd[cl][3] += 1
        cmap = {k: (v[0], v[1], v[2], 0.0, 0.0, int(v[3])) for k, v in cd.items()}
        if passes_detection(cluster_stats(cmap, seed=rep, n_boot=1000, n_mc_flip=10000), require_dll=False):
            p_fpr_hits += 1
    p_fpr = p_fpr_hits / 1000.0
    p_fpr_ci = wilson_ci(p_fpr_hits, 1000)

    pg1 = (tot_act_scored / tot_act_runs >= 0.80 and tot_obs_scored / tot_obs >= 0.80)
    p_st_ok = all(0.80 <= (d["O"] / d["E"]) <= 1.20 for d in p_strata.values() if d["windows"] >= 20 and d["E"] > 0)
    pg2 = (0.90 <= tot_p_ratio <= 1.10 and p_st_ok and p_fpr <= 0.08)
    pg3 = passes_detection(pa, require_dll=True)
    p_ctl_pass = passes_detection(pc, require_dll=False)
    p_sh_pass = (ps["n_clusters"] >= 3) and passes_detection(ps, require_dll=False)
    pg4 = (not p_ctl_pass) and (not p_sh_pass)
    p_verdict = (
        "INCONCLUSIVE_FOR_COVERAGE" if not pg1
        else "FAIL_PLACEBO_CALIBRATION" if not pg2
        else "FAIL_DETECTION" if not pg3
        else "CONFOUNDED_OR_VESSEL_EFFECT" if p_ctl_pass
        else "CONFOUNDED_PRE_ONSET_SHIFT" if p_sh_pass
        else "PASS"
    )
    print(f"\n=== POOLED (A+B+C) · VERDICT: {p_verdict} · GATES={{'coverage': {pg1}, 'calibration': {pg2}, 'detection': {pg3}, 'specificity': {pg4}}} ===")
    print(f"  Coverage: active runs {tot_act_scored}/{tot_act_runs} (observable starts {tot_obs_scored}/{tot_obs})")
    print(_fmt_stat("Active (pooled)", pa))
    print(_fmt_stat("Control (pooled)", pc))
    print(_fmt_stat("Pre-onset shift", ps))
    print(f"  Placebo 41-min pooled : windows={tot_p_w} O={tot_p_O:.0f} E={tot_p_E:.2f} O/E={tot_p_ratio:.4f}")
    for st in ("0", "1", "2+"):
        d = p_strata[st]
        rf_s = f"{d['O_flat'] / d['E_flat']:.4f} (w={d['w_flat']})" if d["E_flat"] > 0 else "n/a"
        print(f"    stratum {st:2s}: w={d['windows']:3d} O={d['O']:.0f} E={d['E']:.2f} O/E={d['O']/d['E']:.4f} | T478_flat={rf_s}")
    print(f"  Pooled quiet FPR      : {p_fpr_hits}/1000 ({p_fpr:.4f}) wilson95=[{p_fpr_ci[0]:.4f},{p_fpr_ci[1]:.4f}] (clusters={len({x[1] for x in pooled_fpr_src})})")

    # Sensitivities (no vote)
    print("\n=== SENSITIVITIES (no vote) ===")
    s23_no199 = evaluate_dataset("S23_no199", [ts for ts in s23 if ts.cluster != "sw05_199"], mode="full")
    print(_fmt_stat("S23 excl sw05_199", s23_no199["active"]))
    s148_m = evaluate_dataset("S148M_merge134", s148, mode="full", cluster_override={"sw16_134a": "sw16_134", "sw16_134b": "sw16_134"})
    print(_fmt_stat("S148M merge 134a/b", s148_m["active"]))

    # Cross-dataset transfer (6 directed pairs)
    print("\n=== CROSS-DATASET TRANSFER (train H0+beta on source, score target) ===")
    for sn, ssl in datasets:
        for tn, tsl in datasets:
            if sn == tn:
                continue
            tr = cross_transfer(sn, results[sn], tn, tsl)
            print(f"  {sn:10s} -> {tn:10s}: " + _fmt_stat("active", tr["active"]).strip() +
                  f" | placebo w={tr['placebo_windows']} O/E={tr['placebo_ratio']:.4f}")

    # Power & MDE80 calibration on real pure Baseline recordings
    print("\n=== POWER & MDE80 (planted thinning on real pure Baseline, propagated vs non-propagated) ===")
    prop_rows, noprop_rows = power_calibration(all_series, results)
    for label, grid in (("Propagated (realistic)", prop_rows), ("Non-propagated (diag)", noprop_rows)):
        print(f"  {label}:")
        for N in (5, 8, 12, 20, 28):
            sub = [r for r in grid if r["N_clusters"] == N]
            line = " ".join(f"r={r['retention']:.2f}:{r['power']:.3f}" for r in sub)
            # Linear interp MDE80 in suppression = 1 - r
            mde = ">0.75"
            for a, b in zip(sub, sub[1:]):
                if a["power"] < 0.80 <= b["power"]:
                    s = a["suppression"] + (0.80 - a["power"]) / (b["power"] - a["power"]) * (b["suppression"] - a["suppression"])
                    mde = f"{s:.3f}"
                    break
                if a["power"] >= 0.80:
                    mde = f"<={a['suppression']:.2f}"
                    break
            print(f"    N={N:2d}: {line}  | MDE80={mde}")

    emp_rows = empirical_bootstrap_power(p_act)
    print("  Empirical cluster bootstrap power (real pooled exposures):")
    for r in emp_rows:
        print(f"    N={r['N_clusters']:2d}: {r['hits']}/{r['reps']} ({r['power']:.3f}) wilson95=[{r['ci_lo']:.3f},{r['ci_hi']:.3f}]")

    # Export derived TSVs if requested
    if out_dir is not None:
        rows_path = out_dir / "continuous-pos-control-rows.tsv"
        cols = [
            "dataset", "cluster", "tag", "episode_id", "kind", "raw_session",
            "observable_start", "focal", "order_on_tag", "duration_min", "n_scored",
            "stratum", "max_dose", "O_buzz", "E_buzz", "V_buzz", "ll0", "ll1",
            "E_buzz_only", "V_buzz_only", "O_absv", "E_absv", "se0_absv",
            "n_shift", "O_shift", "E_shift", "V_shift", "ll0_shift", "ll1_shift",
        ]
        with open(rows_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n")
            w.writeheader()
            for name, _ in datasets:
                for r in results[name]["ep_records"]:
                    row_out = {c: (f"{r[c]:.8f}" if isinstance(r[c], float) else r[c]) for c in cols}
                    w.writerow(row_out)

        pl_path = out_dir / "continuous-pos-control-placebo.tsv"
        with open(pl_path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["table", "dataset", "stratum_or_N", "param", "windows_or_hits", "reps_or_wflat", "O", "E", "V", "O_flat", "E_flat", "power_or_ratio", "ci_lo", "ci_hi"])
            for name, _ in datasets:
                for st in ("0", "1", "2+"):
                    d = results[name]["placebo_strata"].get(st)
                    if not d:
                        continue
                    w.writerow(["placebo", name, st, "41min", d["windows"], d.get("w_flat", 0),
                                f"{d['O']:.0f}", f"{d['E']:.8f}", f"{d['V']:.8f}",
                                f"{d.get('O_flat', 0.0):.0f}", f"{d.get('E_flat', 0.0):.8f}",
                                f"{d['O']/d['E']:.8f}" if d["E"] > 0 else "nan", "", ""])
                fp = results[name]["fpr"]
                w.writerow(["fpr", name, str(fp["clusters"]), "pseudo_exp", fp["hits"], fp["n"],
                            "", "", "", "", "", f"{fp['rate']:.8f}" if math.isfinite(fp["rate"]) else "nan",
                            f"{fp['ci'][0]:.8f}" if math.isfinite(fp["ci"][0]) else "nan",
                            f"{fp['ci'][1]:.8f}" if math.isfinite(fp["ci"][1]) else "nan"])
            w.writerow(["fpr", "POOLED", str(len({x[1] for x in pooled_fpr_src})), "pseudo_exp", p_fpr_hits, 1000,
                        "", "", "", "", "", f"{p_fpr:.8f}", f"{p_fpr_ci[0]:.8f}", f"{p_fpr_ci[1]:.8f}"])
            for r in prop_rows + noprop_rows:
                w.writerow(["power_thin", "POOLED", str(r["N_clusters"]), f"prop={r['propagate']}_r={r['retention']:.2f}",
                            r["hits"], r["reps"], "", "", "", "", "", f"{r['power']:.8f}", f"{r['ci_lo']:.8f}", f"{r['ci_hi']:.8f}"])
            for r in emp_rows:
                w.writerow(["power_emp", "POOLED", str(r["N_clusters"]), "real_boot",
                            r["hits"], r["reps"], "", "", "", "", "", f"{r['power']:.8f}", f"{r['ci_lo']:.8f}", f"{r['ci_hi']:.8f}"])
        print(f"\nWrote derived tables to {rows_path} and {pl_path}")


if __name__ == "__main__":
    main(sys.argv)
