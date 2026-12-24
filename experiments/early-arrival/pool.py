"""Recover #1647's screened-in finds in the 19 launch clips with two labelled roles.
The output includes private times. Never export it from the temporary directory.
"""

from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import csv
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import P, load, checked, manifest


def csv_rows(name):
    with (P / "missed-codas" / name).open() as f:
        return {x["recording"]: x for x in csv.DictReader(f)}


def recover(root, out):
    prior = load("missed-codas/find")
    answers = csv_rows("answers.csv")
    ref = csv_rows("recordings.csv")
    weights = json.loads((P / "missed-codas/weights.json").read_text())
    pins = manifest("missed-codas/inputs.sha256")
    names = sorted(
        k
        for k, v in ref.items()
        if v["wearer_marked"] == "1" and v["launch_sheet"] == "1"
    )
    assert len(names) == 19
    with TemporaryDirectory() as loc, (out / "candidates-private.csv").open("x") as w:
        wtr = csv.writer(w)
        wtr.writerow(["record", "frames", "review", "samples"])
        for alias, src in [
            ("s19a.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv"),
            ("DominicaCodas.csv", "S01/DominicaCodas.csv"),
        ]:
            (Path(loc) / alias).symlink_to(checked(root / src, pins[alias]).resolve())
        book = prior.rhythms(loc)
        assert len(book) == 270
        total = accepted = yes = 0
        for name in names:
            for ext in (".xls", ".flac"):
                file = "S04/" + name + ext
                path = checked(root / file, pins[file])
            key, back, secs, sizes, items = prior.search(
                (str(path), False, book, weights[name[2:5]])
            )
            assert key == name and not back
            match = sorted(
                [x for x in items if x["score"] >= 0 and not x["screened"]],
                key=lambda x: (x["t0"], x["t1"]),
            )
            judge = answers[name]["second_judge"]
            n = sum(j in "yp" for j in judge)
            assert len(match) == len(judge) == int(ref[name]["finds_judged"])
            assert n == sum(
                int(ref[name]["accepted_" + q])
                for q in ["u25", "25_40", "40_55", "o55"]
            )
            assert judge.count("y") == int(ref[name]["accepted_yes_only"])
            assert len(sizes) == sum(
                int(ref[name]["listed_" + q]) for q in ["u25", "25_40", "40_55", "o55"]
            )
            samples = round(secs * 60000)
            wtr.writerow([name, samples, "meta", ""])
            if match:
                times = prior.clicks(str(path))[0]
                for x, k in zip(match, judge):
                    idx = [round(float(times[j]) * 60000) for j in x["clicks"]]
                    assert len(idx) == x["n"] and all(
                        a < b for a, b in zip(idx, idx[1:])
                    )
                    assert idx[0] / 60000 == x["t0"] and idx[-1] / 60000 == x["t1"]
                    assert 0 <= idx[0] < idx[-1] < samples and k in "ypns"
                    wtr.writerow([name, samples, k, " ".join(map(str, idx))])
            total += len(match)
            accepted += n
            yes += judge.count("y")
        assert accepted == 32
        print("checked", len(names), total, accepted, yes, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    recover(args.root, args.out)
