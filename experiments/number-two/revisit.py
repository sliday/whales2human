"""Two results that we found after the review. Plan: last section of plan.md.   python3 -I revisit.py D

The authors' programs run unchanged on renamed tables, as in rerun.py."""
import json, pathlib, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rerun as r  # noqa: E402

D = pathlib.Path(sys.argv[1]).resolve()
T = r.conversations(D)


def output(program, args, how, seed=0):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / "d"
        swap = r.write(d, D, [(f, [dict(x) for x in rows]) for f, rows in T], how, seed)
        q = subprocess.run([sys.executable, "-I", r.__file__, "_script", program, json.dumps([a.replace("@", str(d)) for a in args]), json.dumps(swap)], capture_output=True, text=True)
        return q.stdout.replace(t, "") if not q.returncode else "ERROR " + q.stderr.strip().split("\n")[-1]


def shortage(how, seed=0):
    """T-138, whole windows. x: 1 - ratio. The author's limit for a shortage is a ratio of 0.8 or less."""
    t = output("reply_gap_anchor.py", ["@", "--sample", "s01", "--v1"], how, seed)
    n, o, e, ratio, start = re.search(r"^primary: pairs (\d+), end O/E (\d+)/([\d.]+) = ([\d.]+), start O/E \S+ = ([\d.]+)", t, re.M).groups()
    day = re.search(r"^date 20150302: pairs (\d+), end (\S+),", t, re.M)
    return dict(x=1 - int(o) / float(e), yes=int(o) / float(e) <= .8, n=int(o), pairs=int(n),
                show=f"{n} pairs, {o} against {e}, ratio {ratio} (counted from the first click {start}); 2 March {day[1]} pairs, {day[2]}; last or first click: {re.search(r'^primary.*-> (.*)$', t, re.M)[1]}")


print("T-138. Another number starts 0.25 to 2 s after the last click of a coda, against its own row turned within the file")
old, new, day, parts = (shortage(h) for h in ("published", "talk", "2 March", "split"))
for lab, q in (("as published", old), ("by conversation", new), ("2 March only", day), ("file split", parts)):
    print(f"  {lab:16s} {q['show']}")
with ThreadPoolExecutor(r.PROCS) as pool:
    w = list(pool.map(lambda s: shortage("wrong", s), range(r.DRAWS)))
x = sorted(1 - q["x"] for q in w)
print(f"  wrong cuts       {len(w)} draws, ratio {x[0]:.3f} to {x[-1]:.3f}, middle {x[len(x) // 2]:.3f}, shortage no larger than with the real cuts in {sum(q['x'] <= new['x'] for q in w)}")
print(f"  effect {old['x']:+.4f} -> {new['x']:+.4f}. READING: {r.reading(old, new, w)}")

def plain(line):
    """The line with 702 written as 2 again, so that only a real change of the result is left."""
    if "role" not in line:
        return line
    return re.sub(r"(?<=roles )\d+/\d+|(?<=role )\d+|(?<=and )\d+(?= on B)", lambda m: "/".join(str(int(n) % 100) for n in m[0].split("/")), line)


print("\nT-395. Lines of the output that change when the numbers are renamed, with 702 printed as 2")
for how in ("talk", "split"):
    a, b = ([plain(l) for l in output("role_arrival.py", ["@/" + r.S01], h).split("\n")] for h in ("published", how))
    diff = [(p, q) for p, q in zip(a, b) if p != q]
    print(f"  {how}: {len(a)} lines, {len(diff) + abs(len(a) - len(b))} differ" + (f" [{b[0][:200]}]" if b[0].startswith("ERROR") else ""))
    for p, q in diff[:6]:
        print("   -", p[:220], "\n   +", q[:220])
