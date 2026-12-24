"""Which smaller reactions do these whales rule out? From the two tables alone: python3 limits.py [FOLDER]. A few minutes. Decides nothing.

Uses only the first condition of the plan's no: what the reaction adds, planted in the same whales under their own shots at new random
moments, exceeds what the real shots did, the score over deaf whales, by more than 2.24 errors.
"""

import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import air_gun_beat as a
import replay

DELAYS, PAUSES = (0.005, 0.0075, 0.01, 0.015, 0.02, 0.03), (0.02, 0.05, 0.1, 0.2)

if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else replay.HERE
    heard = [(r, s) for r in replay.heard(folder) if (s := a.react(r["tc"], r["shots"], r["period"]))]
    day, rng = [r["station"] + r["day"] for r, _ in heard], np.random.default_rng(a.SEED)
    for reaction in [(v, 0) for v in DELAYS] + [(0, v) for v in PAUSES]:
        weigh = lambda items, late=reaction[0]: [((s[0], 1) if late else (s[1], s[2])) + (d,) for s, d in items if s]
        true, deaf = weigh([(s, (d,)) for (_, s), d in zip(heard, day)]), weigh([(cases[0], d) for d, cases in replay.deaf(folder)])
        value, error = a.contrast((1, weigh(a.more(heard, day, reaction, rng))), (-2, true), (1, deaf))
        what = f"next click {1000 * reaction[0]:g} ms later" if reaction[0] else f"a pause after {100 * reaction[1]:g}% of shots"
        print(f"{what}: {value:+.4f} ± {error:.4f}, {'ruled out' if value > a.Z * error else 'not ruled out'}", flush=True)
