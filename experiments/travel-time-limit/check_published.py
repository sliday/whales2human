"""Usage: python3 -I check_published.py EXPERIMENTS_DIR

Section 8, "same code path": with T-1171's way of settling the pushes in three rounds, the published r and no margin for
ties, this program must give the same pooled beat as beat_pace.planted within 1e-6. EXPERIMENTS_DIR is this repository's
experiments folder, with beat_pace.py, beat_trains.py and beat-pace-trains.txt. Seeds are those of cells 996 to 998.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat as bt
import limit


def three_rounds(e, hear, waves, size, move, rounds=3):
    """beat_pace.couple: all pushes of a track at once, three times over."""
    t, off, _ = e.clicks
    new = t.copy()
    for b in range(len(off) - 1):
        part = slice(off[b], off[b + 1])
        for _ in range(rounds):
            s, by = new[part].copy(), np.zeros(off[b + 1] - off[b])
            for h in range(hear.off[b], hear.off[b + 1]):
                p = np.array([bt.phase(e.clicks, hear.who[h], x - bt.BIN * move, 0.0) for x in s])
                by += np.nan_to_num(np.cos(p + waves[h, 0] + waves[h, 1] * s))
            new[part] = t[part] + np.append(0, np.cumsum(by[:-1])) * size / 1000
    return new


def ours(encounters, seed, size, rounds=3):
    rng = np.random.default_rng(seed)
    moves, pushed = limit.draw_moves(rng), []
    for e, move in zip(encounters, moves, strict=True):
        hear = bt.heard(e, move, 0.0)
        waves, _ = limit.draw_waves(rng, hear, 0, False)
        pushed.append(three_rounds(e, hear, waves, size, move, rounds))
    tables, _ = limit.score(encounters, moves, pushed, eps=0.0)
    return bt.beats(tables, [e.r for e in encounters])[0]


def main():
    folder = Path(sys.argv[1])
    sys.path.insert(0, str(folder))
    import beat_pace as bp
    import beat_trains

    encounters = bt.load(folder / "beat-pace-trains.txt", eps=0.0)
    bp._JOB["encounters"] = [(x, bp.memory(x)) for x in beat_trains.read().values()]
    good = True
    for cell, size in ((996, 3), (997, 4), (998, 12)):
        seed = 1_000_000_000 + 10_000_000 * cell
        want = bp.planted((seed, "beat", size))[0]
        same, broken = abs(ours(encounters, seed, size) - want), abs(ours(encounters, seed, size, 2) - want)
        good &= bool(same <= 1e-6 < broken)
        print(f"{size} ms: differs by {same:.1e}; with only two rounds (broken on purpose) by {broken:.1e}", flush=True)
    print("PASS" if good else "FAIL")
    return int(not good)


if __name__ == "__main__":
    sys.exit(main())
