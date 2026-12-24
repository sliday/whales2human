"""Source readers and shared date statistics. Written from the text of the pages."""
import csv, datetime, glob, hashlib, math, os, re
import numpy as np

DEV = {"2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31"}
SEED = 20261223


def verify(root, manifest):
    want = {}
    for line in open(manifest):
        h, p = line.split(maxsplit=1)
        want[p.strip()] = h
    n = 0
    for p, h in want.items():
        f = os.path.join(root, p)
        if p[:3] in ("S01", "S02", "S03", "S04", "S05") and p.endswith((".csv", ".xls")):
            if hashlib.sha256(open(f, "rb").read()).hexdigest() != h:
                raise SystemExit(f"checksum mismatch: {p}")
            n += 1
    return n


def num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return 0.0
    return v if math.isfinite(v) else 0.0


def leading(vals):
    out = []
    for v in vals:
        if v <= 0:
            break
        out.append(v)
    return out


YEAR = {"106": 2014, "114": 2014, "119": 2014, "115": 2016, "133": 2016, "134": 2016}


def tagdate(rec):
    """REC such as sw061b001_12 holds the day of year. The year follows the date list in experiments/README.md."""
    m = re.match(r"sw(\d{3})([a-z])", rec)
    d = datetime.date(YEAR.get(m[1], 2015), 1, 1) + datetime.timedelta(int(m[1]) - 1)
    return d.isoformat(), m[1] + m[2]


def dedupe(rows, tol=0.002):
    """Mark later copies: same day, same length, another tag, every gap closer than tol."""
    seen, keep, pairs = {}, [], []
    for r in rows:
        key = (r["date"], len(r["g"]))
        twin = next((q for q in seen.get(key, []) if q["tag"] != r["tag"]
                     and all(abs(a - b) < tol for a, b in zip(q["g"], r["g"]))), None)
        if twin:
            pairs.append((twin, r))
            continue
        seen.setdefault(key, []).append(r)
        keep.append(r)
    return keep, pairs


def table(path):
    return list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))


def counted(rows, col, bad):
    for i, r in enumerate(rows, 1):
        g = [num(v) for k, v in r.items() if re.fullmatch(r"ICI\d+", k or "")]
        lead = leading(g)
        n = int(num(r[col]))
        if len(lead) != n - 1:
            bad.append(i)
            continue
        yield i, r, lead


def load(root, may_drop=()):
    import xlrd
    bad = {}
    out = {}
    b = bad.setdefault("dominica", [])
    dom = []
    for i, r, g in counted(table(f"{root}/S01/sperm-whale-dialogues.csv"), "nClicks", b):
        d, tag = tagdate(r["REC"])
        dom.append(dict(coll="dominica", date=d, tag=tag, rec=r["REC"], who=r["Whale"], t=num(r["TsTo"]), g=g, row=i))
    out["later"] = [r for r in dom if r["date"] not in DEV]
    out["dominica"], dup = dedupe([r for r in dom if r["date"] in DEV])
    out["dominica_pairs"] = dup
    b = bad.setdefault("old", [])
    old = []
    for i, r, g in counted(table(f"{root}/S01/DominicaCodas.csv"), "nClicks", b):
        d, m, y = re.split("[/-]", r["Date"])
        old.append(dict(coll="old", date=f"{y}-{int(m):02d}-{int(d):02d}", tag="", rec=r["Date"], who=r["IDN"],
                        unit=r["Unit"], clan=r["Clan"], type=r["CodaType"], g=g, row=i, t=0.0))
    out["old_all"] = old
    out["old"] = [r for r in old if "2005" <= r["date"][:4] <= "2012"]
    b = bad.setdefault("pacific", [])
    out["pacific"] = [dict(coll="pacific", date=r["date"], tag="", rec=r["date"], who="", clan=r["clan_name"],
                           type=r["coda_type"], loc=r["loc"], unit=r["grpvar"], g=g, row=i, t=0.0)
                      for i, r, g in counted(table(f"{root}/S02/pacific_coda_data.csv"), "nclicks", b)]
    out["galapagos"] = [dict(coll="galapagos", date=r["date"], tag="", rec=r["date"], who="", row=i, t=0.0,
                             g=leading([num(v) for k, v in r.items() if re.fullmatch(r"ICI\d+", k)]))
                        for i, r in enumerate(table(f"{root}/S03/codasp.galapagos.20260423.csv"), 1)]
    out["birth"] = [dict(coll="birth", date="2023-07-08", tag="", rec=r["Recording"], who=r["SegmentWhale"], row=i,
                         seg=(r["Recording"]), t=num(r["TfS"]), coda=r["Coda"],
                         g=leading([num(v) for k, v in r.items() if re.fullmatch(r"ICI\d+", k)]))
                    for i, r in enumerate(table(f"{root}/S05/Haifa_annotations.csv"), 1)]
    may, b = [], bad.setdefault("may", [])
    names = [f"sw140a_Coda_{k}" for k in (2, 3, 15, 16)] + \
            [f"sw140b_Coda_{k}" for k in (7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38)] + \
            [f"sw143a_Coda_{k}" for k in range(1, 10)]
    for name in names:
        if name in may_drop:
            continue
        s = xlrd.open_workbook(f"{root}/S04/{name}.xls").sheet_by_index(0)
        head = [str(x).strip() for x in s.row_values(0)]
        for q in range(1, s.nrows):
            v = s.row_values(q)
            t = [x for x in v[4:] if isinstance(x, float) and math.isfinite(x) and x > 0]
            if not t:
                continue
            day = {"140": "2018-05-20", "143": "2018-05-23"}[name[2:5]]
            may.append(dict(coll="may", date=day, tag=name[:6], rec=name, who=str(v[1]), row=q, t=t[0], head=head,
                            declared=v[0], g=[b2 - a for a, b2 in zip(t, t[1:])]))
    out["may"], out["may_pairs"] = dedupe(may)
    out["bad"] = bad
    return out


def signflip(diffs, rng=None):
    """Two-sided p for sum(diffs) under independent sign flips. Exact up to 20 nonzero dates."""
    d = np.array([x for x in diffs if abs(x) > 1e-12])
    k = len(d)
    if k == 0:
        return 1.0, 0
    obs = abs(d.sum())
    if k <= 20:
        s = np.zeros(1)
        for x in d:
            s = np.concatenate([s + x, s - x])
        return float(np.mean(np.abs(s) >= obs - 1e-9)), k
    rng = rng or np.random.default_rng(SEED)
    s = rng.choice([-1, 1], size=(100000, k)) @ d
    return float((1 + np.sum(np.abs(s) >= obs - 1e-9)) / 100001), k


def by_date(cases, exp="e"):
    """cases: dicts with date, hit, e. Returns {date: (n, O, E)} over cases with an expectation."""
    out = {}
    for c in cases:
        if c.get(exp) is None:
            continue
        n, o, e = out.get((c["coll"], c["date"]), (0, 0, 0.0))
        out[(c["coll"], c["date"])] = (n + 1, o + c["hit"], e + c[exp])
    return out


def date_report(cases, exp="e", label=""):
    d = by_date(cases, exp)
    if not d:
        return f"{label:34s} no matched cases"
    v = np.array(list(d.values()), float)
    diff = v[:, 1] - v[:, 2]
    p, k = signflip(diff)
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(v), size=(10000, len(v)))
    lo, hi = np.percentile(diff[idx].sum(1), [2.5, 97.5])
    eq = np.mean(diff / v[:, 0])
    elo, ehi = np.percentile((diff / v[:, 0])[idx].mean(1), [2.5, 97.5])
    top = diff.sum() - diff.max()
    up, dn = int((diff > 1e-9).sum()), int((diff < -1e-9).sum())
    return (f"{label:34s} n={int(v[:,0].sum()):4d} O={int(v[:,1].sum()):4d} E={v[:,2].sum():7.2f} O-E={diff.sum():+7.2f} "
            f"[{lo:+.1f},{hi:+.1f}] dates={len(v)} up/tie/down={up}/{len(v)-up-dn}/{dn} flip p={p:.4f} (k={k}) "
            f"equal-date={eq:+.3f} [{elo:+.3f},{ehi:+.3f}] without top date={top:+.2f}")
