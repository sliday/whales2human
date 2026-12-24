"""Sources that a page calls open or unmerged although they have been merged. Added after reading, not planned.

python3 -I experiments/stale-quotes/open.py [REVISION]
"""
import pathlib
import re
import sys

source = (pathlib.Path(__file__).parent / "search.py").read_text(encoding="utf8").split("out = csv.writer")[0]
exec(compile(source, "search.py", "exec"))                                  # same pages as part 1
merged = set(re.findall(r"Merge pull request #(\d+)", git("log", "--first-parent", "--format=%s", rev).decode()))
LABEL = re.compile(r"\bopen(?:,? unmerged)?(?: (?:PR|pull request|audit|draft))?,? \[(?:PR )?#(\d+)\]"
                   r"|\[(?:PR |T-)?#?(\d+)[^\]]*\]\([^)]*\)[^.;\[\]()]{0,3}\((?:still )?open\b"
                   r"|(?:open|unmerged) (?:PR|pull request) \[?#?(\d+)", re.I)
found, late = 0, []
for path, blob in sorted(today.items()):
    if path != "README.md" and path not in pages:
        continue
    for k, line in enumerate(text[blob].split("\n"), 1):
        for m in LABEL.finditer(line):
            n = m[1] or m[2] or m[3]
            found += 1
            if n in merged:
                late.append((path, k, n))
print("called open:", found, "of these merged:", len(late), "on pages:", len({x[0] for x in late}))
for path, k, n in late:
    print(f"{path}:{k} #{n}")
