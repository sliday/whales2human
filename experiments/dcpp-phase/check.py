"""Independent stdlib check from the rounded forecast rows rather than the bins."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
from statistics import mean, pstdev
import subprocess

FILE = "dclde15-pace-coupling-rows.tsv"
SOURCE = ("https://raw.githubusercontent.com/meowfield/whales2human/"
          "81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/" + FILE)
SHA = "e96d8e0cd4a75f5273e34875b2ab2c9d7bb2f9d4a9611abedb74fa431640bde4"
DAYS = (11, 12, 14)


def read(folder):
    data = ((folder / FILE).read_bytes() if folder else
            subprocess.check_output(["curl", "-q", "--proto", "=https", "-fsSL",
                                     "--max-time", "60", "--max-filesize", "300000", SOURCE]))
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Check input version")
    rows = {}
    for r in csv.DictReader(io.StringIO(data.decode()), delimiter="\t"):
        if (r["date_utc"] in ("2012-12-11", "2012-12-12", "2012-12-14")
                and r["direction"] == "A_to_B" and r["site"] == "DCPP-C"
                and r["split"] == "EVAL" and not int(r["echo_veto_6"])):
            key = int(r["date_utc"][-2:]), int(r["bin_k"])
            assert key not in rows and float(r["t_bin_s"]) == 10 * key[1]
            rows[key] = tuple(float(r[k]) for k in (
                "dlog_ici_B_next", "dlog_ici_B_prev", "log_ici_B_prev", "dlog_ici_A_prev"))
    return rows


def fit(rows, n):
    # Raw centered coordinates. Unit ridge after scaling adds variance on the diagonal.
    m = [mean(c) for c in zip(*rows)]
    v = [pstdev(c)**2 for c in zip(*rows)]
    assert min(v[1:]) > 1e-24
    z = [[x-y for x, y in zip(row, m)] for row in rows]
    mat = [[sum(r[i]*r[j] for r in z) + (v[i] if i == j else 0)
            for j in [*range(1, n+1), 0]] for i in range(1, n+1)]
    for i in range(n):
        mat[i] = [x/mat[i][i] for x in mat[i]]
        for j in range(n):
            if i != j:
                mat[j] = [x-mat[j][i]*y for x, y in zip(mat[j], mat[i])]
    return lambda r: (r[0]-m[0]-sum(mat[i][-1]*(r[i+1]-m[i+1]) for i in range(n)))**2


def losses(rows):
    out = {}
    for day in DAYS:
        tr = [r for (d, _), r in rows.items() if d != day]
        base, plus = fit(tr, 2), fit(tr, 3)
        for key, r in rows.items():
            if key[0] == day:
                out[key] = (base(r), plus(r))
    return out


def skill(err):
    b, f = [mean(mean(v[j] for (d, _), v in err.items() if d == day)
                 for day in DAYS) for j in (0, 1)]
    return 100 * (1-f/b)


def clean(key, length=3, shift=0):
    # Over 150 seconds the centers lie in bins 0 and 7. Rotate by whole bins.
    return all((key[1] - j - shift) % 15 not in (0, 7) for j in range(length))


def contrast(err, shift):
    return mean(mean(b-f for k, (b, f) in err.items() if k[0] == d and clean(k, 3, shift))
                - mean(b-f for k, (b, f) in err.items() if k[0] == d and not clean(k, 3, shift))
                for d in DAYS)


def main(folder):
    rows = read(folder)
    err = losses(rows)
    outside = {k: v for k, v in rows.items() if clean(k)}
    contrasts = [contrast(err, j) for j in range(15)]
    print("counts", len(rows), len(outside), "D", round(contrasts[0], 7),
          "rank", sum(v >= contrasts[0] for v in contrasts))
    print("relative skill, percent")
    print("original", round(skill(err), 3),
          "outside", round(skill({k: err[k] for k in outside}), 3),
          "refit", round(skill(losses(outside)), 3))
    # Two consecutive published rows give all required levels and differences.
    delayed = {(d, k): (r[0], *rows[d, k-1][1:]) for (d, k), r in rows.items()
               if (d, k-1) in rows and clean((d, k), 4)}
    leave_one = {key: skill(losses({k: r for k, r in delayed.items() if k != key}))
                 for key in delayed}
    print("delayed outside", len(delayed), round(skill(losses(delayed)), 3))
    print("single omissions reversing sign (day, bin)",
          [(k, round(s, 3)) for k, s in leave_one.items() if s < 0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", type=Path)
    main(parser.parse_args().offline)
