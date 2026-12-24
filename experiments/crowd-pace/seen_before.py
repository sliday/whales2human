"""Off Virginia to Florida without the recorders whose lone whales were already known to click more slowly. Asked for in review, after the score, no vote.   python3 seen_before.py

The development of the shared pace (#1978) had shown on six recorders of 2018 to 2020 that a whale with no other in the recording clicks 7 to 8% more slowly.
Two more, of 2019 to 2020, had been in the first look at paces there (experiments/adeon/pace-plan.md)."""
import warnings

import numpy as np

from crowd import slope
from even import atlantic, read_atlantic

SEEN = "bleAMAR384", "bleAMAR705", "hatAMAR378", "vacAMAR510", "jaxAMAR495", "chbAMAR706"
FIRST = "savAMAR679", "wilAMAR532"
PLACE = "Off Virginia to Florida"


def show(name, y, n, unit, day, k):
    r = slope(y[k].astype(float), n[k].astype(float), unit[k], day[k], 98.33)
    print(f"  {name:58s} {r[0]:+.2f}% ({r[1]:+.2f} to {r[2]:+.2f}), {r[3]} whales, {r[4]} days, {len(set(unit[k]))} recorders")


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    print(f"{PLACE}, interval for each doubling of the whales in the recording, 98.33% intervals")
    for name, (y, n, unit, day) in (("all tracks", read_atlantic()[PLACE]), ("only even tracks", atlantic()[PLACE][:4])):
        seen, first = np.isin(unit, SEEN), np.isin(unit, FIRST)
        print(f" {name}: {seen.sum()} of {len(y)} whales come from the six recorders")
        show("as scored", y, n, unit, day, seen | ~seen)
        show("the six recorders alone", y, n, unit, day, seen)
        show("without them", y, n, unit, day, ~seen)
        show("without them and the two of the first look", y, n, unit, day, ~seen & ~first)
