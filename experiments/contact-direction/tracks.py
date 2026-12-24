"""Paired-track geometry. The Bahamas rehearsal has no assigned coda."""
from collections import Counter
import math
import numpy as np


def angle(a, b):
    return math.degrees(math.atan2(a[0]*b[1]-a[1]*b[0], float(a @ b)))


def distance(v):
    return math.hypot(*v)


def decide(previous, last, now, other_last, other_now, error=0.):
    """Use only five historical positions. error is a bound per XY point."""
    if error < 0 or not np.isfinite(error):
        raise ValueError("nonnegative finite position radius required")
    a, b, sight = last-previous, now-last, other_now-now
    l, speed, d = map(distance, (a, b, sight))
    if not np.isfinite([l, speed, d, *other_last]).all():
        return "missing", None
    if d-2*error < 50:
        return "close", None
    if min(l, speed)-2*error < 5:
        return "slow", None
    theta = angle(b, sight)
    half = math.degrees(math.asin(.25) + math.asin(2*error/speed) + math.asin(2*error/d))
    if min(abs(theta), 180-abs(theta)) < half:
        return "ambiguous_side", None
    grew = d-distance(other_last-last)
    if grew-4*error < 5 <= grew+4*error:
        return "ambiguous_separation", None
    opening = bool(grew >= 5)
    sign = 1 if theta > 0 else -1
    h = .5*max(-45., min(45., angle(a, b)))
    return "ok", (sign, opening, h)


def paired_prediction(positions, clicks, error=0.):
    """Conditional forecast for a separately qualified social coda.

    Caller identity, alignment, coverage and earlier evidence of two tracks
    are external requirements. Positive angles point counterclockwise in XY.
    """
    if not isinstance(clicks, int) or clicks < 3:
        return "prefix", None
    reason, v = decide(*positions, error=error)
    if v is None:
        return reason, None
    s, opening, h = v
    return reason, dict(history=h, side=s, separating=opening,
                        conditional=h + 5*s*opening*(clicks >= 5),
                        geometry=h + 5*s*opening, form=h + 5*s*(clicks >= 5),
                        opposite_form=h + 5*s*opening*(clicks < 5))


def rehearsal(root, reflect=False, error=0.):
    tracks = {}
    for j in range(1, 6):
        coords = np.loadtxt(root / "S185B" / f"autec{j}.txt")
        assert np.all(np.diff(coords[:, 0]) == 1) and np.all(coords[:, 0] % 1 == 0)
        tracks[j] = {int(t): np.array([x, -y if reflect else y]) for t, x, y, _ in coords}
    events, counts = [], Counter()
    for j, track in tracks.items():
        for t, here in track.items():
            if t % 10 or t-20 not in track:
                continue
            counts["anchors"] += 1
            others = [(distance(a[t]-here), i) for i, a in tracks.items()
                      if i != j and t in a and t-10 in a]
            if not others:
                counts["no_neighbour"] += 1
                continue
            a = tracks[min(others)[1]]
            args = track[t-20], track[t-10], here, a[t-10], a[t]
            reason, v = decide(*args, error=error)
            if v is None:
                counts[reason] += 1
                continue
            s, opening, h = v
            if t+10 not in track or distance(track[t+10]-here) < 5:
                counts["later"] += 1
                continue
            y = angle(here-track[t-10], track[t+10]-here)
            counts["used"] += 1
            events.append([j, s, int(opening), h, y])
    assert sum(counts.values()) == 2*counts["anchors"]
    return np.array(events, dtype=float).reshape(-1, 5), dict(counts)


def scores(x):
    if not len(x):
        return {"n": 0}
    _, s, away, h, y = x.T
    delta = 5*s*away
    def mse(r):
        return np.mean(((r+180) % 360-180)**2)
    return dict(n=len(x), opening=int(away.sum()), positive=int(((s>0)&(away>0)).sum()),
                straight=mse(y), history=mse(y-h), geometry=mse(y-h-delta),
                gain=mse(y-h)-mse(y-h-delta),
                planted_gain=mse(y+2*delta-h)-mse(y+delta-h))


def report(root):
    x, counts = rehearsal(root)
    reverse, c = rehearsal(root, True)
    assert c == counts
    np.testing.assert_allclose(reverse, x*[1,-1,1,-1,-1], atol=1e-9)
    return dict(inventory=counts, all=scores(x), reflected=scores(reverse),
                separating=scores(x[x[:, 2] == 1]),
                by_track={str(i): scores(x[x[:, 0] == i]) for i in range(1, 6)},
                omit={str(i): scores(x[x[:, 0] != i]) for i in range(1, 6)})
