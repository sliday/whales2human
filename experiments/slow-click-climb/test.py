"""The 13 whole-record pages of 2019, scored once.

python3 -I test.py HERE FOLDER_WITH_SVG"""
import sys

sys.path.insert(0, sys.argv[1])
from plots import read
from rule import report

PAGES = dict(zip("sw19_241a sw19_241b sw19_243a sw19_244a sw19_245a sw19_248ab sw19_250ab sw19_253ab sw19_253c sw19_254a sw19_255ab sw19_255c sw19_259b".split(),
                 (182, 195, 208, 218, 230, 240, 256, 268, 275, 285, 298, 311, 331)))

if __name__ == "__main__":
    C, s = report({w: read(f"{sys.argv[2]}/{n}.svg") for w, n in PAGES.items()})
    enough = s and s["cases"] >= 10 and s["whales"] >= 3
    held = enough and s["seen"] > s["others"] and s["p"] < .05 and s["without"] > 0
    print("\n" + ("HELD" if held else "NOT HELD") if enough else "\nNO DECISION: too few climbs")
