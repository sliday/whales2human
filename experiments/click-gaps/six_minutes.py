"""Run a merged test with another silence between two hunts.   six_minutes.py SECONDS PROGRAM ARGUMENTS

Changes SILENCE in companion_stop.py and, if the program has them, its own SILENCE or SILENT. Stops if nothing was changed that the program uses."""
import importlib
import sys
from pathlib import Path

seconds, program, sys.argv = int(sys.argv[1]), Path(sys.argv[2]).resolve(), sys.argv[2:]
sys.path[:0] = [str(program.parent), str(Path(__file__).resolve().parents[1] / "companion-stop")]
import companion_stop as cs  # noqa: E402

m = importlib.import_module(program.stem)
used = [n for n in ("SILENCE", "SILENT") if hasattr(m, n)]
for n in used:
    print(f"{program.name}: {n} {getattr(m, n)} -> {seconds}")
    setattr(m, n, seconds)
if "cs.Whale" in program.read_text():
    print(f"companion_stop.py: SILENCE {cs.SILENCE} -> {seconds}")
    cs.SILENCE, used = seconds, used + ["cs"]
if not used:
    sys.exit("this program uses no silence between hunts")
m.main()
