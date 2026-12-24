"""T-1815 frozen prefix-rich transfer to S782M.

python3 -I experiments/prefix_rich_transfer.py DATA_DIR --gate
python3 -I experiments/prefix_rich_transfer.py DATA_DIR
"""
import csv
import hashlib
import runpy
import statistics
import sys
from collections import defaultdict
from pathlib import Path

PC = runpy.run_path(str(Path(__file__).with_name("prefix_code.py")))
NAME = "S782M/data_MedSpermWhales_AnalysedCodas.csv"
SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"


def load(root, min_calls=5):
    path = Path(root) / NAME
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S782M input")
    grouped, dates = defaultdict(list), defaultdict(set)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            clan, typ = r["dialectname"].strip(), r["codatype"].strip()
            n = int(r["nclicks"])
            if (r["codacontam"].strip() != "clean" or clan in PC["UNKNOWN"]
                    or typ in PC["UNKNOWN"] or not 2 <= n <= 10):
                continue
            gaps = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            if any(g <= 0 for g in gaps):
                continue
            grouped[(clan, typ)].append(gaps)
            dates[(clan, typ)].add(r["date"].strip())
    templates, mixed = {}, []
    for key, rows in grouped.items():
        if len({len(x) for x in rows}) != 1:
            mixed.append(key)
        elif len(rows) >= min_calls and len(dates[key]) >= 2:
            templates[key] = tuple(statistics.median(x) for x in zip(*rows))
    if mixed:
        print(f"Excluded mixed-click-count groups: {mixed}")
    return templates


def evaluate(templates, tolerance=.10, details=False):
    ps = PC["pairs"](templates)
    if not ps:
        return None
    hits = PC["count"](templates, ps, tolerance)
    real = len(hits) / len(ps)
    ds = PC["decoys"](templates, ps, tolerance=tolerance)
    median = statistics.median(ds)
    p95 = ds[min(len(ds) - 1, int(.95 * len(ds)))]
    tail = sum(x >= real - 1e-15 for x in ds) / len(ds)
    excess = (real - median) / median if median else None
    print(f"templates {len(templates)}, dialects {len({k[0] for k in templates})}, pairs {len(ps)}, "
          f"collisions {len(hits)}; real {real:.9f}; decoy median {median:.9f}, "
          f"p95 {p95:.9f}; relative excess {excess if excess is not None else float('nan'):+.3%}; "
          f"decoys >= real {tail:.3f}")
    if details:
        for h in hits:
            print("  collision", h)
    return dict(real=real, median=median, p95=p95, tail=tail, excess=excess,
                hits=hits, pairs=ps, decoys=ds)


def main(root, gate=False):
    templates = load(root)
    ps = PC["pairs"](templates)
    print(f"S782M: templates {len(templates)}, dialects {len({k[0] for k in templates})}, pairs {len(ps)}")
    if gate:
        return
    result = evaluate(templates, details=True)
    omissions = []
    for clan in sorted({k[0] for k in templates}):
        original_pairs = [p for p in ps if p[0][0] == clan]
        if len(original_pairs) < 5:
            continue
        sub = {k: v for k, v in templates.items() if k[0] != clan}
        sp = PC["pairs"](sub)
        if not sp:
            continue
        hits = PC["count"](sub, sp)
        real = len(hits) / len(sp)
        ds = PC["decoys"](sub, sp)
        med = statistics.median(ds)
        p95 = ds[min(len(ds) - 1, int(.95 * len(ds)))]
        ok = real > med and real >= p95
        omissions.append(ok)
        print(f"omit {clan}: pairs {len(sp)}, real {real:.9f}, median {med:.9f}, "
              f"p95 {p95:.9f}, pass {ok}")
    coverage = len({k[0] for k in templates}) >= 2 and len(ps) >= 20
    g1 = coverage and result["excess"] is not None and result["excess"] >= .15
    g2 = coverage and result["tail"] <= .05
    g3 = coverage and omissions and all(omissions)
    print(f"Gates: coverage {coverage}; G1 {g1}; G2 {g2}; G3 {g3}")
    if coverage and result["real"] <= result["median"]:
        verdict = "failed transfer"
    elif g1 and g2 and g3:
        verdict = "prefix-rich structure transferred (exploratory)"
    else:
        verdict = "inconclusive"
    print(f"VERDICT: {verdict}")
    for tol in (.05, .15):
        print(f"Sensitivity tolerance {tol}")
        evaluate(templates, tol)
    print("Sensitivity >=10 calls")
    evaluate(load(root, 10))


if __name__ == "__main__":
    main(sys.argv[1], "--gate" in sys.argv)
