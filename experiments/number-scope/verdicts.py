"""The verdict each command prints on the three tables, and every printed p that changes its side of .05. Added after a review.

python3 -I experiments/number-scope/verdicts.py OUT > experiments/number-scope/verdicts.txt
OUT holds NN-file.txt, NN-callers.txt and NN-conversation.txt, written by run.py.
A command counts as having a verdict only if a line below matches. "supports" in trio_replies.py is a clock label and does not count.
"""
import pathlib
import re
import sys

out, here = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).resolve().parent
VERDICT = re.compile(r"(?:^|\s)(?:verdict|REVISED PRIMARY VERDICT|READING(?: \(fixed in Revision 1\))?|Decision \(frozen rule\)): *(.+)|^(failed) \{|^(\{'concordance'.*?\})|-> (inconclusive|supported|failed)|\| (two voices|one voice|one direction only|inconclusive, no contrast)$", re.M)
P = re.compile(r"\bp(?:[ _-]?(?:value|one|two|perm|boot|sided|shuffle|date))*[\"']?\s*(?:=|:|<|≤|\s)\s*(0?\.\d+|0|1(?:\.0+)?)(?![\d%])", re.I)
MAIN = {3: r"held-out gain: (\S+)|two-sided p=(\S+?);", 4: r"held-out gain: (\S+)|two-sided p=(\S+?);", 31: r"contrast late: real minus placebo (.*)", 34: r"^dev mean bits .*gain (\S+)", 41: r"^PRIMARY.*\ngain (\S+)"}
TABLES = "file", "callers", "conversation"
have = none = 0
crossing = []
for n, line in enumerate((here / "commands.tsv").read_text(encoding="utf8").splitlines(), 1):
    program = line.split("\t")[1].split("/")[-1]
    paths = [out / f"{n:02}-{t}.txt" for t in TABLES]
    if any(p.with_suffix(".err").exists() for p in paths):
        print(f"{n:2} {program}: no output on a changed table")
        continue
    text = [p.read_text(encoding="utf8", errors="replace") for p in paths]
    v = [" / ".join(next(g for g in m.groups() if g).strip()[:60] for m in VERDICT.finditer(t)) for t in text]
    if v[0]:
        have += 1
        print(f"{n:2} {program}: {v[0]}" + "".join(f" | {t}: {'same' if w == v[0] else w}" for t, w in zip(TABLES[1:], v[1:])))
    else:
        none += 1
        main = [" and p ".join(next(g for g in m.groups() if g) for m in re.finditer(MAIN[n], t, re.M)) for t in text]
        print(f"{n:2} {program}: prints no verdict. Main figure: " + " | ".join(f"{t} {x}" for t, x in zip(TABLES, main)))
    lines = [t.splitlines() for t in text]
    for t, other in zip(TABLES[1:], lines[1:]):
        if len(other) != len(lines[0]):
            a, b = ([x for x in k if P.search(x)] for k in (lines[0], other))
        else:
            a, b = lines[0], other
        if len(a) != len(b):
            crossing.append(f"{n:2} {program} | {t}: other number of lines with a p, not paired")
            continue
        for x, y in zip(a, b):
            for i, (u, w) in enumerate(zip(P.findall(x), P.findall(y))):
                if (float(u) <= .05) != (float(w) <= .05):
                    crossing.append(f"{n:2} {program} | {t}: {u} -> {w} | {x.strip()[:110]}")
print(f"commands with a verdict: {have}, without: {none}")
print("p values that change their side of .05:")
print(*crossing, sep="\n")
