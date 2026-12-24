"""Replay the two-tag control and the b19 find order from #1647 to check prior overlap."""

import json
import csv
import importlib.util
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import xlrd
from hashlib import sha256

P = Path(__file__).resolve().parents[1] / "missed-codas"


def build(root):
    sp = importlib.util.spec_from_file_location("old", P / "find.py")
    prior = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(prior)
    with TemporaryDirectory() as d:
        run = Path(d)
        for n, q in [
            ("DominicaCodas.csv", "S01/DominicaCodas.csv"),
            ("s19a.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv"),
            ("S04", "S04"),
        ]:
            (run / n).symlink_to((root / q).resolve())
        hashes = {
            line.split()[1]: line.split()[0]
            for line in (P / "inputs.sha256").read_text().splitlines()
        }
        stems = ("sw140a_Coda_15", "sw140a_Coda_16", "sw140b_Coda_19", "sw140b_Coda_21")
        for file in [
            "s19a.csv",
            "DominicaCodas.csv",
            *[f"S04/{s}.{ext}" for s in stems for ext in ["xls", "flac"]],
        ]:
            assert sha256((run / file).read_bytes()).hexdigest() == hashes[file]

        def rownums(stem):
            book = xlrd.open_workbook(str(run / f"S04/{stem}.xls")).sheet_by_index(0)
            mapping = {}
            for i in range(1, book.nrows):
                marks = tuple(
                    sorted(
                        x
                        for x in book.row_values(i)[4:]
                        if isinstance(x, float) and x > 0
                    )
                )
                if len(marks) >= 2:
                    assert marks not in mapping
                    mapping[marks] = i + 1
            return mapping

        counts = prior.two_tags(str(run))
        assert counts == (64, 4), counts
        found = []
        newrows = {}
        for a, b in [(stems[0], stems[2]), (stems[1], stems[3])]:
            A, B = [prior.marks(str(run / f"S04/{k}.xls")) for k in (a, b)]
            ds = [
                y[0] - x[0]
                for x in A
                for y in B
                if len(x) == len(y) >= 4
                and np.max(np.abs(np.diff(x) - np.diff(y))) < 0.003
            ]
            d = np.median([q for q in ds if abs(q - np.median(ds)) < 0.05])
            for x, y, k, target, lag in [(A, B, a, b, d), (B, A, b, a, -d)]:
                t, lv, q, sp, dur = prior.clicks(str(run / f"S04/{target}.flac"))
                lookup = rownums(k)
                for m in x:
                    i = lookup[tuple(m)]
                    shifted = m + lag
                    if len(m) < 3 or shifted[0] < 0.5 or shifted[-1] > dur - 0.5:
                        continue
                    coverage = max(
                        np.mean([min(abs(yy - v)) < 0.012 for v in shifted]) for yy in y
                    )
                    peaks = np.sum([np.min(abs(t - v)) < 0.005 for v in shifted])
                    if k == stems[0] and i in (8, 9, 16):
                        newrows[i] = dict(
                            clicks=len(m),
                            peaks=int(peaks),
                            max_list_fraction=float(coverage),
                            lag=float(lag),
                        )
                    if coverage < 0.6 and peaks >= 0.75 * len(m):
                        found.append(
                            dict(
                                source=k,
                                line=i,
                                target=target,
                                clicks=len(m),
                                hits=int(peaks),
                            )
                        )
        assert len(found) == counts[1]
        name = stems[2]
        book = prior.rhythms(str(run))
        weights = json.loads((P / "weights.json").read_text())["140"]
        items = prior.search((str(run / f"S04/{name}.flac"), False, book, weights))[-1]
        accepted = next(
            r["second_judge"]
            for r in csv.DictReader((P / "answers.csv").open())
            if r["recording"] == name
        )
        clean = sorted(
            [x for x in items if x["score"] >= 0 and not x["screened"]],
            key=lambda x: (x["t0"], x["t1"]),
        )
        assert len(clean) == len(accepted)
        t = prior.clicks(str(run / f"S04/{name}.flac"))[0]
        orig = {n: np.array(z) for z, n in rownums(stems[0]).items()}
        similarity = {}
        for n in (8, 9, 16):
            a = orig[n] + 1.19045
            matches = [
                sum(np.min(np.abs(t[r["clicks"]] - u)) < 0.005 for u in a)
                for r in clean
            ]
            similarity[n] = dict(
                total=len(a),
                best_clean=int(max(matches)),
                accepted_hits=[
                    int(x) for x, label in zip(matches, accepted) if label in "yp"
                ],
            )
        return dict(
            both=counts[0],
            prior=found,
            source_lines=newrows,
            worksheet19=dict(
                reviewed=len(clean),
                accepted=sum(c in "yp" for c in accepted),
                matching=similarity,
            ),
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    r = build(args.root)
    print(r)
    (args.out / "overlap1647.json").write_text(
        json.dumps(r, indent=2, sort_keys=True, default=lambda v: v.item()) + "\n"
    )
