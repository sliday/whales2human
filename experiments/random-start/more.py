"""Run a program with 20 times as many random draws and other starts (last step of plan.md).

python3 -I experiments/random-start/more.py OLD NEW FIRST LAST PROGRAM ARGUMENTS
OLD must stand exactly once in the program as a number. A changed copy beside the program is run and then removed.
"""
import pathlib
import re
import subprocess
import sys

old, new, first, last, program, *words = sys.argv[1:]
source = pathlib.Path(program)
text, n = re.subn(rf"(?<![\w.]){old}(?![\w.])", new, source.read_text(encoding="utf8"))
if n != 1:
    sys.exit(f"{old} stands {n} times in {program}")
for k in range(int(first), int(last) + 1):
    copy = source.with_name(f"{source.stem}_more_{k}.py")
    copy.write_text(text, encoding="utf8", newline="\n")
    try:
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(pathlib.Path(__file__).with_name("seeds.py")), str(k), copy.as_posix(), *words], capture_output=True)
    finally:
        copy.unlink()
    if r.returncode:
        sys.exit(r.stderr.decode("utf8", "replace")[-1500:])
    print(f"### start {k}, {new} draws")
    print(r.stdout.decode("utf8", "replace"), flush=True)
