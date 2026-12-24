"""Write the corrected T-1815 real prefix-collision list for all three archives.

python3 -I experiments/prefix_collision_list.py DATA_DIR OUTPUT.csv
"""
import csv
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PC = runpy.run_path(str(HERE / "prefix_code.py"))
PT = runpy.run_path(str(HERE / "prefix_rich_transfer.py"))


def main(root, output):
    root = Path(root)
    panels = [(archive, PC["load"](root, archive)) for archive in ("S02", "S01")]
    panels.append(("S782M", PT["load"](root)))
    with Path(output).open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["archive", "clan_or_dialect", "short_type", "short_gaps",
                         "long_type", "long_gaps", "scale"])
        for archive, templates in panels:
            pairs = PC["pairs"](templates)
            for (ca, ta), (cb, tb), short_gaps, long_gaps, scale in PC["count"](templates, pairs):
                writer.writerow([archive, ca, ta, short_gaps, tb, long_gaps, f"{scale:.12f}"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
