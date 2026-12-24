"""Added after the plan: does any wording change with the start, whatever the word? Numbers are masked first.

python3 -I experiments/random-start/text.py OUT
compare.py knows a fixed list of verdict words. This looks for the other ones.
"""
import collections
import pathlib
import re
import sys

out = pathlib.Path(sys.argv[1])
listed = (pathlib.Path(__file__).resolve().parent / "commands.tsv").read_text(encoding="utf8").splitlines()
NUMBER = re.compile(r"[-+−]?(?:\d[\d,]*\.?\d*|\.\d+)(?:e[-+]?\d+)?|\b(?:nan|inf)\b", re.I)


def mask(text):
    return [re.sub(r"[\s#]+", " ", NUMBER.sub("#", line)).strip() for line in text.splitlines()]


for n, line in enumerate(listed, 1):
    folder = out / f"{n:03}"
    good = {int(f.stem): mask(f.read_text(encoding="utf8", errors="replace")) for f in sorted(folder.glob("*.txt")) if not f.with_suffix(".err").exists()}
    if 0 not in good:
        continue
    base = collections.Counter(good.pop(0))
    lost, new, changed = collections.Counter(), collections.Counter(), 0
    for other in good.values():
        other = collections.Counter(other)
        changed += other != base
        lost.update(set(base - other))
        new.update(set(other - base))
    if changed:
        print(f"\n#### {n} {line.split(chr(9))[1]}: other wording with {changed} of {len(good)} starts")
        for sign, found in (("-", lost), ("+", new)):
            for text, c in found.most_common(4):
                print(f"  {sign} {c:3} x | {text[:170]}")
