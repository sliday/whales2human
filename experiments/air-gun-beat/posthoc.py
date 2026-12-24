"""After the verdict, decides nothing: the same comparison on the recordings that our own check of the click band had left out.

  python3 posthoc.py OUT WORKERS     OUT is the folder of a complete scan (air_gun_beat.py --scan test OUT), about half an hour

Written after the score and before this comparison was run. The check should drop recordings in which the shots are heard in the click
band. It dropped 8,865 of the 12,082 recordings with shots and a whale, and mostly for another reason: a loud whale changes the level of
the click band by itself. It left out 45% of the whales 7 to 10 dB above the background and 96% of those 22 to 30 dB above it.

Same program, scores, planted reactions and limits. Deaf whales are laid into recordings without a whale that the check had left out too.
There the shots themselves are heard more often, which may disturb deaf whales more than the real ones. So the no is also given with the
other whales as the zero line. That line leans to a no if the other whales react to their own shots.
"""

import json
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import air_gun_beat as a


def again(name, rows, stages, donors, workers):
    print(f"\n## {name}", flush=True)
    got = a.compare(rows, stages, donors, workers)
    rng = np.random.default_rng(a.SEED + 1)
    heard = [(r, s) for r in rows if (s := a.react(r["tc"], np.array(r["shots"]), r["period"]))]
    day = [r["station"] + r["day"] for r, _ in heard]
    own, same = a.others(heard, day, rng)
    for col, what in enumerate(("delay", "pause")):
        weigh = lambda items, col=col: [((s[1], s[2]) if col else (s[0], 1)) + (d,) for s, d in items if s]
        true, top = weigh([(s, (d,)) for (_, s), d in zip(heard, day)]), weigh(a.more(heard, day, a.REACTIONS[1 + col], rng))
        value, error = a.contrast((1, top), (-1, true), (-1, [true[i] for i in own]), (1, weigh(same)))
        print(f"{what}, what the planted reaction adds, over heard over others: {value:+.4f} ± {error:.4f}, {value / error:+.2f} errors", flush=True)
    return got


if __name__ == "__main__":
    out, workers = pathlib.Path(sys.argv[1]), int(sys.argv[2])
    rows = [json.loads(x) for x in (out / "test.jsonl").read_text().splitlines()]
    shot = [r for r in rows if a.has_shots(r)]
    whales = [r for r in shot if a.is_whale(r)]
    stages = [(out / "stages" / (r["file"][:-5] + ".npz"), r) for r in shot if "tc" not in r]
    donors = [r for r in rows if r["clear"] < a.NO_SHOTS and a.is_whale(r)]
    limit, a.LEAK = a.LEAK, math.inf
    loud = lambda r: r["leak"] > limit
    again("Left out by the check", [r for r in whales if loud(r)], [s for s in stages if loud(s[1])], donors, workers)
    again("All recordings with shots and a whale", whales, stages, donors, workers)
