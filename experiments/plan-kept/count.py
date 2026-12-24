"""Check every quote in promises.txt against the files at the drawn state and count the marks.

Usage: python3 -I experiments/plan-kept/count.py        (from the root of a full clone, standard library)
"""
import collections, csv, math, pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
STATE = "c22340f67"
MARKS = ("page", "elsewhere", "said", "missing")


def show(commit, path):
    return subprocess.run(["git", "show", f"{commit}:{path}"], capture_output=True, check=True, cwd=HERE).stdout.decode("utf-8")


def flat(text):
    """Without line breaks, emphasis, code marks and link targets"""
    text = re.sub(r"\]\([^)\s]*\)", "", text).replace("[", "").replace("]", "")
    return " ".join(re.sub(r"[*`_]", "", text).replace("|", " ").split())


def wilson(k, n, z=1.96):
    mid, half = (k / n + z * z / 2 / n), z * math.sqrt(k / n * (1 - k / n) / n + z * z / 4 / n / n)
    return (mid - half) / (1 + z * z / n), (mid + half) / (1 + z * z / n)


drawn = {r["rank"]: r for r in csv.DictReader((HERE / "draw.csv").open(encoding="utf-8")) if r["taken"] == "yes"}
plans = {k: flat(show(r["first commit"], r["plan"])) for k, r in drawn.items()}
pages = {k: flat(show(STATE, r["page"])) for k, r in drawn.items()}
bad, per, how = 0, collections.defaultdict(collections.Counter), collections.Counter()
for number, line in enumerate((HERE / "promises.txt").read_text(encoding="utf-8").splitlines(), 1):
    if not line or line[0] == "#":
        continue
    rank, mark, quote, answer = line.split("|", 3)
    assert mark in MARKS, line
    wrong = []
    if flat(quote) not in plans[rank]:
        wrong.append("plan")
    if mark in ("page", "said") and flat(answer) not in pages[rank]:
        wrong.append("page")
    if mark == "elsewhere":
        path, words = answer.split(" :: ")
        if flat(words) not in flat(show(STATE, path)):
            wrong.append(path)
    if mark == "missing":
        how[answer.split("|")[0].split(":")[0]] += 1
    if wrong:
        bad += 1
        print("NOT FOUND line", number, wrong, line[:150])
    per[rank][mark] += 1
total = sum(per.values(), collections.Counter())
print("rank  page  elsewhere  said  missing  plan")
for k in drawn:
    print(f"{k:>4} {per[k]['page']:5} {per[k]['elsewhere']:10} {per[k]['said']:5} {per[k]['missing']:8}  {drawn[k]['plan']}")
n = sum(total.values())
short = [k for k in drawn if per[k]["missing"]]
print("quotes not found:", bad)
print("promises", n, dict(total), f"page or elsewhere {100 * (total['page'] + total['elsewhere']) / n:.1f}%")
print("missing, by where the number is:", dict(how))
print(f"plans with a missing promise: {len(short)} of {len(drawn)}, Wilson 95% {wilson(len(short), len(drawn))[0]:.2f} to {wilson(len(short), len(drawn))[1]:.2f}: ranks {', '.join(short)}")
sys.exit(bool(bad))
