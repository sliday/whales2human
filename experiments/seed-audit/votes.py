"""The deciding number of a study with 24 other sets of random numbers.

  python3 votes.py INPUTS OUT.csv [STUDY ...]

Start it in the root of a checkout of main. K = 0 is the published run, K = 1 to 24 change every seed (see seeded.py). OUT.csv gets one
line per run: study, K, the deciding number and the verdict that the study's own rule gives it. The summary goes to the screen.
AUDIT_SETS changes the 24, AUDIT_JOBS is the number of runs at a time (5)."""
import csv
import os
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETS = int(os.environ.get("AUDIT_SETS", 24))
CLICKS, TAGS, OWNERS = "{D}/clall.txt", "{D}/S06", "{D}/retag.csv"


def p(find, limit):
    """[(number, on the passing side)] for the first line that matches."""
    def read(text):
        x = float(re.search(find, text)[1])
        return [(x, x <= limit)]
    return read


def grid(text):
    """Each reading of the plan: its place among the placebos in %, and whether all four criteria hold."""
    rows = list(csv.DictReader(text.splitlines()))
    return [(float(r["placebo_share"].rstrip("%")), r["verdict"] == "SUPPORTED") for r in rows]


# study: (program and arguments, how to read it, names of the numbers)
STUDIES = {
    "T-1171": (["experiments/beat_never_met.py"], p(r"real pairs, as published: .*p (\S+)", 1 / 60), ["push on the beat"]),
    "T-1229": (["experiments/companion-stop/companion_stop.py", CLICKS], p(r"measured clocks \(decides\).*  p (\S+)", .05), ["step 1"]),
    "T-1406": (["experiments/which-ear/score.py", "{D}/retagged/codas.csv", TAGS, "--real"], p(r"E3 calls of others .*? p (\S+)", 1 / 60), ["E3"]),
    "T-1577": (["experiments/next-move/next_move.py", TAGS, OWNERS], p(r"leave:[\s\S]*?sound:.*?, p (\S+) ->", .025), ["sound, leaving"]),
    "T-1642": (["experiments/company-below/company_below.py", CLICKS], lambda t: [*p(r"planned score .*  p (\S+)", .05)(t), *p(r"start moved -10 min .*  p (\S+)", .05)(t)],
               ["planned score", "from 10 min before"]),
    "T-1667": (["experiments/listener-map/listener_map.py", TAGS, CLICKS, OWNERS], p(r"p of the whole map (\S+)", .05), ["whole map"]),
    "T-2405": (["experiments/up-together/up_together.py", "score"],
               lambda t: [*p(r"hour 3 \(decides\).*? apart .*?p (\S+)", .025)(t), *p(r"set of T-1434: .* p (\S+)", .05)(t)], ["begun apart", "pairs of T-1434"]),
    "T-2405 mended": (["experiments/up-together/after.py"], p(r"no dive outlasts the next start.*?p (\S+)", .025), ["begun apart"]),
    "T-369": (["experiments/rare_turn.py", "{D}", "--grid"], grid, None),
}


def one(study, k, inputs):
    command, read, names = STUDIES[study]
    with tempfile.TemporaryDirectory() as t:
        log = Path(t) / "log"
        log.touch()
        r = subprocess.run([sys.executable, "-B", str(HERE / "seeded.py"), str(k), *[c.format(D=inputs) for c in command]], capture_output=True, text=True,
                           env={**os.environ, "MENDED_LOG": str(log), "AUDIT_SERIAL": "1", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"})
        if r.returncode or "[seeded]" not in log.read_text():
            raise SystemExit(f"{study} {k}: {r.stderr[-400:] or 'no seed is set'}")
    found = read(r.stdout)
    print(study, k, *[x for x, _ in found][:8], flush=True)
    return [(study, (names or [f"reading {n + 1}" for n in range(len(found))])[n], k, x, "passes" if ok else "fails") for n, (x, ok) in enumerate(found)]


def main():
    inputs, out, studies = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), sys.argv[3:] or list(STUDIES)
    with ThreadPoolExecutor(int(os.environ.get("AUDIT_JOBS", 5))) as ex:
        rows = [r for f in [ex.submit(one, s, k, inputs) for k in range(SETS + 1) for s in studies] for r in f.result()]
    rows.sort(key=lambda r: (r[0], studies.index(r[0]), [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", r[1])], r[2]))
    with out.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["study", "number", "seeds", "value", "rule"])
        w.writerows(rows)
    runs = defaultdict(list)
    for study, name, k, x, rule in rows:
        runs[study, name].append((x, rule))
    for (study, name), v in runs.items():
        new = v[1:]
        other = sum(r != v[0][1] for _, r in new)
        print(f"{study:13s} {name:20s} published {v[0][0]:g} {v[0][1]:6s}  mean of {len(v)} {sum(x for x, _ in v) / len(v):.4f}  "
              f"range {min(x for x, _ in v):g} to {max(x for x, _ in v):g}  other verdict in {other} of {len(new)}")


if __name__ == "__main__":
    main()
