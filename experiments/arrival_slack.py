"""Post hoc direct-path sensitivity at the sole strict pair in #608."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arrival_rebound import lead, load, locations

DAY = "2023-12-15"
# Last two pulses of each train and the B return, in Rec-B sample ticks.
A = [lead.Pulse(11580449, 4940, -8390), lead.Pulse(11673421, 4963, -8378)]
B = [lead.Pulse(11641386, -17046, -3358), lead.Pulse(11716212, -17061, -3366),
     lead.Pulse(11792634, -17056, -3342)]


def audit(root):
    pos, selected = load(root, DAY)
    broad = [lead.detect(np.load(root/(DAY+k+".npy"), allow_pickle=False))[1] for k in "BCDA"]

    def arrivals(p, offset):
        options = lead.window(selected[3], p.t+offset, 400)
        assert len(options) == 1
        ticks = [*p.times(), options[0]]
        assert all(t in seq for t, seq in zip(ticks, selected))
        print(p.t, "fourth residual samples", options[0]-p.t-offset,
              "broad counts", [len(lead.window(seq, t, 400)) for t, seq in zip(ticks, broad)])
        return np.array(ticks)

    a = np.array([arrivals(p, 13790) for p in A])
    b = np.array([arrivals(p, -9295) for p in B])
    prev, now = (b[:2]-a)/100
    print("BCDA leads in ms", prev, now)
    print("trigger", (prev >= 10) & (prev <= 500) & (now >= 10) & (now <= 500)
          & (prev-now >= 20))
    for speed in (1400, 1450, 1500):
        x, _ = locations(pos, A[1], 13790, speed)
        y, _ = locations(pos, B[1], -9295, speed)
        if not len(x) or not len(y):
            print(speed, "no paired fit")
            continue
        separation = np.linalg.norm(x[:, None]-y, axis=2)
        # Treat the reference as stationary across adjacent track seconds.
        slack = now[0] + 1000*(np.linalg.norm(x, axis=1)[:, None]
                               - np.linalg.norm(y, axis=1) - separation)/speed
        print(speed, len(x), len(y), "distance range m", separation.min(), separation.max(),
              "slack ms", slack.min(), slack.max())


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
