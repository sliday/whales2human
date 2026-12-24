"""Checks chosen after the score. python3 -I after.py D [part]   (parts: switch ranges pause episodes)"""
import json, pathlib, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rerun as r  # noqa: E402

D = pathlib.Path(sys.argv[1]).resolve()
T = r.conversations(D)


def copy():
    return [(f, [dict(x) for x in rows]) for f, rows in T]


def output(program, args, tables, how, seed=0):
    """What the author's program prints for one version of the tables. "@" stands for the folder."""
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / "d"
        swap = r.write(d, D, tables, how, seed)
        q = subprocess.run([sys.executable, "-I", r.__file__, "_script", program, json.dumps([a.replace("@", str(d)) for a in args]), json.dumps(swap)], capture_output=True, text=True)
        return q.stdout if not q.returncode else "ERROR " + q.stderr.strip().split("\n")[-1]


def switch():
    print("T-1752. Whose row of codas is cut between two conversations?")
    wearer = copy()
    for _, rows in wearer:
        for x in rows:
            if x["Whale"].strip() == "1":
                x["Whale"] = str(100 * x["talk"] + 1)
    for lab, t, how in (("nobody's, as published", copy(), "published"), ("only the other whales'", copy(), "talk"),
                        ("only the wearer's", wearer, "published"), ("everybody's, as T-2595", copy(), "split")):
        text = output("joint_switch.py", ["--dialogues", "@/" + r.S01], t, how).split("\n")
        n = re.search(r"(\d+) pairs", text[0])[1]
        day = re.search(r"'sw061': (\d+)", text[0])[1]
        cor = re.search(r"correlation (\S+);.*p (\S+)$", text[1])
        print(f"  {lab:26s} {n} pairs, {day} on 2 March 2015; correlation {cor[1]}, p {cor[2]}; by date {text[4].strip()}")


def ranges():
    print("T-1935. The widened range of T-548 (Student t over dates and over wearers), with the numbers renamed")
    args = ["@", "T-548"]
    for lab, how, extra in (("as published", "published", ["--days", "--tau", "0.6", "--procs", "3"]), ("by conversation", "talk", ["--days", "--tau", "0.6", "--procs", "3"])):
        print(f" {lab}\n" + "\n".join("   " + x for x in output("one_whale_ranges_check.py", args + extra, copy(), how).strip().split("\n")))
    with ThreadPoolExecutor(r.PROCS) as pool:
        got = list(pool.map(lambda s: output("one_whale_ranges_check.py", args, copy(), "wrong", s), range(r.DRAWS)))
    low = sorted(min(float(x) for x in re.findall(r"t +SE \S+ +(\S+) to", g)) for g in got)
    print(f" wrong cuts, lower end of the wider range: {low[0]:.3f} to {low[-1]:.3f}, middle {low[len(low) // 2]:.3f}, above 1 in {sum(x > 1 for x in low)} of {len(low)}")


def pause():
    print("Numbers trusted only until the next pause in the file of more than 10 s or 4 s, wherever the annotators drew their conversations")
    for limit in (10., 4.):
        def cut(rows, rng, level):
            end = {}
            for x in sorted(rows, key=lambda x: (x["file"], float(x["TsTo"]))):
                t, k = end.get(x["file"], (None, 1))
                k += t is not None and float(x["TsTo"]) - t > limit
                x["part"] = k
                end[x["file"]] = max(t or 0, float(x["TsTo"]) + float(x["Duration"])), k
        r.cut_wrong = cut
        for name in r.PROGRAMS:
            if name == "direction":                  # its key is the date, and these parts are numbered inside a file
                continue
            got = r.run(name, D, copy(), "wrong", 0, 2 if name == "windows" else 0)
            for key, q in got.items():
                print(f"  {limit:.0f} s, {key}: " + (str(q) if key == "error" else f'{q["show"]} [own verdict holds: {q.get("no", q["yes"])}]'), flush=True)


def episodes():
    print("T-1560 and T-1866, which T-2595 read with a conversation in place of a file. Here only the numbers are renamed")
    for how in ("published", "talk", "split"):
        a = output("agreement_scale.py", ["--dialogues", "@/" + r.S01], copy(), how).split("\n")
        print(f" T-1560 {how}: " + " | ".join(x.strip() for x in a[1:3] + a[6:8]))
        b = output("tempo-agreement-scale/score.py", ["@/" + r.S01, "@/" + r.S19], copy(), how).split("\n")
        for i, x in enumerate(b):
            if x.startswith(("S01_cross_tag_dedup:kind", "S19A:kind")):
                print(f" T-1866 {how}: {x.split('|')[0].strip()} {b[i + 1].strip()}", flush=True)


for part in sys.argv[2:] or ("switch", "ranges", "pause", "episodes"):
    globals()[part]()
