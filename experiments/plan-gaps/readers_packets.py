"""Build the packets of readers-plan.md from files in this repository and print every change made to a text.

    python3 -I experiments/plan-gaps/readers_packets.py OUT_FOLDER
"""
import re
import sys
from pathlib import Path

E = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1])


def text(path, *changes):
    """A file of the repository with exact replacements. Each must be found the stated number of times."""
    s = (E / path).read_text(encoding="utf-8")
    for old, new, times in changes:
        assert s.count(old) == times, (path, old, s.count(old))
        s = s.replace(old, new)
        print(f"{path}: {old!r} -> {new!r}")
    return s


def cut(s, start, stop):
    a = s.index(start)
    return s[a:s.index(stop, a)]


def packet(number, ask, **files):
    folder = OUT / number
    folder.mkdir(parents=True)
    for name, s in files.items():
        (folder / f"{name}.md").write_text(s, encoding="utf-8")
    (folder / "ASK.md").write_text(ask.strip() + "\n", encoding="utf-8")


# Release times in seconds, read from the program the plan links
flags = dict(re.findall(r'"(sw\d+\w)": (\d+)', cut((E / "dive.py").read_text(encoding="utf-8"), '"sw061b"', "}")))
packet("01", """
Input: data/S01/sperm-whale-dialogues.csv
The plan takes the times of suspected release from a linked file. They are, in seconds of the tag's own time:
""" + ", ".join(f"{t} {s}" for t, s in flags.items()) + """. Tags not listed have none.

Report: the number of issues, the number of measured targets (scored turns), exclusions by reason,
the equal-date error of the context fit and of the fit with the cue, and the verdict.
""", plan=text("gap-reordering/plan.md"))

page = (E.parent / "theories/failed/companion-depth.md").read_text(encoding="utf-8")
said = "In 90 of these dives the companion had not started its next hunt when the first whale left the surface."
assert page.count(said) == 1
print("companion-depth.md: one sentence used, its count masked")
clocks = cut(text("companion-stop/plan.md"), "**Groups**, with the seconds", "\n## ")
packet("02", """
Input: data/S429C/clall.txt
clocks.md is the table the plan links for the seconds to add to each tag's own time.

After the plan was scored, its authors added a check and described it in this sentence:
"In [N] of these dives the companion had not started its next hunt when the first whale left the surface."
They then ran the plan's regression on those dives twice, with the latest hunt as the cue and with that next hunt as the cue.

Report: the plan's number of cases, N, the two slopes on those N dives, and which of the two hunts tells more.
""", plan=text("companion-depth/plan.md"), clocks=clocks)

food = text("stay-for-food/plan.md",
            ("| T-1284 | 15 |", "| T-1284 | [masked] |", 1), ("| T-1229 | 11 |", "| T-1229 | [masked] |", 1),
            ("| T-1328 | 16 |", "| T-1328 | [masked] |", 1), ("| T-1229 | 4 |", "| T-1229 | [masked] |", 1),
            ("46 hunts of 8 listeners.", "[masked] hunts of 8 listeners.", 1))
packet("03", """
Inputs: data/S429C/clall.txt, data/S148M/Manuscript_mtab_etab.Rd, data/S160W/Supplementary_data.Rdata
parent.md is the plan of T-1229, which this plan builds on. Clocks that the plan names without printing, in seconds to add
to each tag's own time: sw03_253a 0, b 582.55, c 2,363.91; sw19_241a 0, b 4,230. The others are in parent.md.
Counts of cases are masked in the plan. Do not try to guess them.

Report: the number of hunts by date and in all, exclusions by reason, the slope, its one-sided p and the verdict.
The near dates decide. The far pair, the pauses and the other reported checks are not needed.
""", plan=food, parent=text("companion-stop/plan.md"))

packet("04", """
Inputs: data/S06/sw16_133aprh10.mat, data/S06/sw16_133bprh13.mat, data/S19A/dswp-2014-2016-retagged-maor-2025.csv
(in that table the two tags are called sw133a and sw133b).
parent.md is the plan of T-1405, whose definitions this plan takes over.

Report: the number of stays with both whales up, for each the time between the two departures,
how many departures are joint, how many stays are set aside, and the verdict on both predictions.
""", plan=text("last-minute-new-pair/plan.md"), parent=text("last-minute/plan.md"))
print("packets written")
