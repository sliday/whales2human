"""Check 9 of plan.md: the planned score on tracks with even clicks only.

    python3 even.py DATA STEPS SITE [SITE ...]

STEPS: folder with the steps-SITE.csv of #2560 at 7dd4861ca. A track is even if its unevenness is below 0.10, the limit of dolphins.py there."""
import csv
import shutil
import sys
import tempfile

import joint_silence as js


def main(data, steps, sites):
    with tempfile.TemporaryDirectory() as out:
        shutil.copy(f"{data}/inputs.csv", out)
        for s in sites:
            even = {q["whale"]: float(q["unevenness"]) < 0.10 for q in csv.DictReader(open(f"{steps}/steps-{s}.csv"))}
            for name in ("whales", "pairs"):
                rows = list(csv.DictReader(open(f"{data}/{name}-{s}.csv")))
                if name == "whales":
                    assert [q["whale"] for q in rows] == list(even)
                    print(f"{s}: {len(even) - sum(even.values())} of {len(even)} tracks are not even")
                with open(f"{out}/{name}-{s}.csv", "w", newline="") as h:
                    w = csv.DictWriter(h, rows[0])
                    w.writeheader()
                    w.writerows(q for q in rows if even[q["whale"]] and even[q.get("other", q["whale"])])
        F, _ = js.load(out, sites)
        print("even tracks only:", js.text(js.result(*js.tables(F, [f[2] for f in F])[1:])))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
