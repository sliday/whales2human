"""Independent arithmetic and source-manifest check for task_role_control.py."""
import argparse
import csv
import hashlib
import zipfile
from collections import Counter

SHA = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
GROUPS = ("q4ec", "q6nc", "q1nc", "q3nc", "q8ec", "q2ec", "q5nc", "q6ec")


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def summary(rs):
    valid = [r for r in rs if int(r["ok"])]
    if not valid:
        return 0.0
    return sum(int(r["hit_gf"]) for r in valid) / len(valid), \
           sum(int(r["hit_fg"]) for r in valid) / len(valid)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--archive", required=True)
    p.add_argument("--turns", type=int, default=99)
    p.add_argument("--samples", default="experiments/task-role-control-samples.csv")
    p.add_argument("--loo", default="experiments/task-role-control-loo.csv")
    a = p.parse_args()
    if a.turns != 99:
        raise SystemExit("frozen plan requires 99 turns")
    if hashlib.sha256(open(a.archive, "rb").read()).hexdigest() != SHA:
        raise SystemExit("archive SHA mismatch")
    with zipfile.ZipFile(a.archive) as z:
        names = z.namelist()
        role_files = [n for n in names if "/Data/timed-units/" in n and n.endswith((".g.timed-units.xml", ".f.timed-units.xml"))]
        lic = z.read("maptaskv2-2/00LICENSE.txt").decode("utf-8", "replace")
    if len(role_files) != 256 or "Attribution-ShareAlike 4.0" not in lic:
        raise SystemExit("source manifest or licence check failed")
    names200 = sorted({n.rsplit("/", 1)[-1][:4] for n in role_files})
    if len(names200) != 16 or set(GROUPS) - set(names200):
        raise SystemExit("expected Map Task group manifest mismatch")
    full = rows(a.samples)
    loo = rows(a.loo)
    if len(full) != 200 or {int(r["i"]) for r in full} != set(range(200)):
        raise SystemExit("full sample inventory mismatch")
    if sum(int(r["ok"]) for r in full) < 180 or any(int(r["m"]) < 250 or int(r["groups"]) < 6 for r in full if int(r["ok"])):
        raise SystemExit("coverage gate mismatch")
    for r in full:
        if int(r["ok"]):
            for pkey, hkey in (("p_gf", "hit_gf"), ("p_fg", "hit_fg")):
                v = float(r[pkey])
                if not 0.01 <= v <= 1.0 or abs(v * 100 - round(v * 100)) > 1e-7 or int(r[hkey]) != int(v <= .05):
                    raise SystemExit("p-value and hit flag disagree")
    hgf, hfg = summary(full)
    if len(loo) != 1600 or Counter(r["excluded"] for r in loo) != Counter({g: 200 for g in GROUPS}):
        raise SystemExit("leave-one-group-out inventory mismatch")
    diffs = []
    for g in GROUPS:
        part = [r for r in loo if r["excluded"] == g]
        x, y = summary(part)
        diffs.append(x-y)
    same = sum((x > 0) == (hgf > hfg) for x in diffs)
    ordered = sorted(abs(x) for x in diffs)
    median = (ordered[3] + ordered[4]) / 2
    role = len([r for r in full if int(r["ok"])]) >= 180 and abs(hgf-hfg) >= .30 and same >= 6 and median >= .20
    robust = min(hgf, hfg) >= .60 and abs(hgf-hfg) < .20
    verdict = "ROLE_DIRECTION_DEPENDENCE" if role else "ROLE_ROBUST" if robust else "INCONCLUSIVE"
    print("source SHA, terms, role files and 16-group manifest: verified")
    print("samples", sum(int(r["ok"]) for r in full), "/ 200; hit shares", f"{hgf:.3f}", f"{hfg:.3f}")
    print("leave-one-out signed differences", ",".join(f"{x:+.3f}" for x in diffs))
    print("same sign", same, "median absolute difference", f"{median:.3f}", "verdict", verdict)


if __name__ == "__main__":
    main()
