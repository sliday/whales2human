"""Regression checks on opportunity counts and the information available at forecast time."""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def forecasts(past, j):
    result = []
    for b in past[j]:
        selected = score.select(b, past[j], Counter())
        if selected:
            a, c, wide = selected
            # IDs may change when fewer tracks survive. Match measured inputs instead.
            result.append((b.old, b.last, a.last, c.last, b.delay, a.delay, c.delay, wide))
    return sorted(result)


def verify():
    bp = score.inputs()
    for date, _, tracks in score.primary():
        seen = 0
        past, _ = score.histories(tracks, Counter())
        for j in sorted(past):
            if len(past[j]) < 3:
                continue
            cut = j * score.BIN
            prefix = [(name, [t for t in ts if t < cut], {k: v for k, v in way.items() if k < j})
                      for name, ts, way in tracks if ts[0] < cut and ts[-1] >= cut - 2 * score.BIN]
            earlier, _ = score.histories(prefix, Counter())
            full = forecasts(past, j)
            assert full == forecasts(earlier, j)
            seen += len(full)
        assert seen == {"2017-07-16": 359, "2017-09-18": 463, "2017-10-28": 966}[date]
        print(date, seen, "unchanged with truncated tracks")

    # Re-run the tracker on a truncated click table at the only challenge opportunity.
    values = []
    for cutoff in (None, 506 * score.BIN):
        for _, key, tracks in score.challenge(bp, cutoff):
            if key == "2017-09-04-98":
                past, _ = score.histories(tracks, Counter())
                values.append(forecasts(past, 506))
    assert values[0] == values[1] and len(values[0]) == 3
    print("2017-09-04-98", len(values[0]), "unchanged after tracking the prefix")


if __name__ == "__main__":
    verify()
