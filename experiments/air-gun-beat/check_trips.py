"""What trips our check of the click band, the shots or the whale? python3 check_trips.py RECORDS, the test.jsonl of a complete scan.

Written after the verdict. In recordings without regular shots the program still fits moments to the noise, and the check is computed at
those. No shot can be heard at them. Made-up loud whales without echoes do not trip the check, so we do not know what about the clicks does.
"""

import json
import pathlib
import sys

import numpy as np

import air_gun_beat as a

HEIGHTS = ((7, 10), (10, 13), (13, 17), (17, 22), (22, 60))

if __name__ == "__main__":
    rows = [json.loads(x) for x in pathlib.Path(sys.argv[1]).read_text().splitlines()]
    whales = [r for r in rows if a.is_whale(r) and len(r["shots"]) >= 4]
    for name, some in (("with shots", [r for r in whales if a.has_shots(r)]), ("without regular shots", [r for r in whales if r["clear"] < a.NO_SHOTS])):
        out, height = np.array([r["leak"] > a.LEAK for r in some]), np.array([np.median(r["q"]) for r in some])
        print(f"{name}: {len(some)} recordings with a whale, the check leaves out {100 * out.mean():.0f}%")
        for low, high in HEIGHTS:
            at = (height >= low) & (height < high)
            print(f"  clicks {low} to {high} dB above the background: {100 * out[at].mean():.0f}% of {at.sum()}")
