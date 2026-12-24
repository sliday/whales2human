"""Compare the outputs of run.py between starts. Plan: plan.md.

python3 -I experiments/random-start/compare.py OUT [--table FILE] [--lines]
word: the verdict words of an output, in order. limit: the side of .05 of every printed p.
"""
import collections
import pathlib
import re
import sys

out = pathlib.Path(sys.argv[1])
here = pathlib.Path(__file__).resolve().parent
WORD = re.compile(r"\b(HOLDS|FAILS?|SUPPORT(?:ED|S)?|UNRESOLVED|INCONCLUSIVE|PASS(?:ES|ED)?|NOT SHOWN|not supported|supported|inconclusive|unresolved|KILLED|DROP|UNDECIDED|SURVIVES?)\b")
P = re.compile(r"\bp(?:[ _-]?(?:value|one|two|perm|boot|sided|shuffle|date))*[\"']?\s*(?:=|:|<|≤|\s)\s*(0?\.\d+|0|1(?:\.0+)?)(?![\d%])", re.I)
SELFTEST = ("--self-test", "--selftest", "--self-check")


def reason(words, err):
    """Why a command gave no output, without the folders of this computer."""
    if any(w in words for w in SELFTEST):
        return "self-test, left out by the plan"
    if err.startswith("exit time"):
        return "longer than 3 minutes"
    last = (err.strip().split("\n") or [""])[-1].replace("\\\\", "/").replace("\\", "/")
    last = re.sub(r"['\"]?(?:/+\?/+)?[A-Za-z]:/[^'\"]*?([^/'\"]*)(['\"]|$)", r"\1", last)
    return last[:120]


rows = []
for n, line in enumerate((here / "commands.tsv").read_text(encoding="utf8").splitlines(), 1):
    section, program, words = (line.split("\t") + [""])[:3]
    folder = out / f"{n:03}"
    good = {int(f.stem): f.read_text(encoding="utf8", errors="replace") for f in sorted(folder.glob("*.txt")) if not f.with_suffix(".err").exists()}
    if 0 not in good:
        err = folder / "000.err"
        rows.append((n, section, program, "not run", reason(words, err.read_text(encoding="utf8", errors="replace") if err.exists() else ""), "", "", "", "", ""))
        continue
    base = good.pop(0)
    word = lambda t: tuple(WORD.findall(t))
    side = lambda t: tuple(float(x) <= .05 for x in P.findall(t))
    same_text = all(t == base for t in good.values())
    changed = [k for k, t in good.items() if word(t) != word(base)]
    refused = sum(1 for f in folder.glob("*.err") if f.stem != "000" and not f.read_text(encoding="utf8", errors="replace").startswith("exit time"))
    crossed = [k for k, t in good.items() if len(side(t)) == len(side(base)) and side(t) != side(base)]
    kind = "published start only" if not good else "same text" if same_text else "no word" if not word(base) else "random"
    rows.append((n, section, program, kind, " ".join(f"{w}:{c}" for w, c in collections.Counter(word(base)).items()), len(good), len(changed), len(crossed), len(side(base)), refused))
    if "--lines" in sys.argv and changed:
        print(f"\n#### {n} {section} | {program} {words}: other words with {len(changed)} of {len(good)} starts")
        a = base.splitlines()
        seen = collections.Counter()
        for k in good:
            b = good[k].splitlines()
            for x, y in zip(a, b):
                if word(x) != word(y):
                    seen[x[:230], " ".join(word(y)) or "-"] += 1
            if len(a) != len(b):
                seen["(other number of lines)", ""] += 1
        for (x, y), c in seen.most_common(12):
            print(f"  {c:3} x -> {y} | {x}")
if "--table" in sys.argv:
    pathlib.Path(sys.argv[sys.argv.index("--table") + 1]).write_text(
        "command\tsection\tprogram\tkind\twords or reason\tstarts\tother words\tp crosses .05\tp values\tstopped with an error\n" + "".join("\t".join(map(str, r)).rstrip() + "\n" for r in rows), encoding="utf8", newline="\n")
print(collections.Counter(r[3] for r in rows), "| changed word:", [(r[0], r[6]) for r in rows if r[6]], "| crossed:", [(r[0], r[7]) for r in rows if r[7]], "| stopped:", [(r[0], r[9]) for r in rows if r[9]])
