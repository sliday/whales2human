# Reverse score history retains more calls with the same five outsider errors

[Plan ff0110862](id-reversehistory-plan.md) · [Frozen cuts c78497ecd](id-reversehistory-cuts.csv) · [Counts and calibration omissions](id-reversehistory-results.txt)

**Descriptive only.** Three dates have both a previous calibration
date and reverse timing calls. Calibration on earlier AMAR705 queries
retains 172 hits in 177 calls. Calibration on earlier AMAR384 queries
retains 149 in 154 calls. Both admit the same five outsiders and
one masked query. There are no wrong represented calls after either
review. The apparent difference in hits comes with different volumes.

| Evaluation date | Earlier forward median | Earlier reverse median | Forward hits/calls | Reverse hits/calls | Current file half |
|---|---:|---:|---:|---:|---:|
| Oct 30 | — | — | cold | cold | 53/53 |
| Oct 31 | .61416 | .61890 | 56/57 | 56/57 | 41/41 |
| Nov 1 | .73524 | .68402 | 32/36 | 45/49 | 55/59 |
| Nov 5 | .70958 | .65645 | 61/61 | 71/71 | 56/56 |
| Three supported dates | | | 149/154 | 172/177 | 152/156 |

## Coverage and exclusions

The common calendar takes the median of all natural timing winner
scores in each direction on strictly earlier UTC dates, allowing
earlier interior scores to inform later transfer calls. Nov 4 adds
five forward calls for Nov 5 calibration even though there are no
reverse calls. Nov 11 has no reverse queries either. Never include a
masked score or the current date. Apply each cutoff inclusively.

- Oct 30 has no history. Refuse all 106 natural calls (68 hits) and
  13 masked calls. The within-file rule retains 53 hits and two
  masked errors there. Cold-start refusals provide no evidence for
  discrimination.
- The two supported transfer dates have 197 represented and 152
  outsider queries, with 157 hits among 196 natural timing calls.
  Earlier forward and reverse calibration retain 117 and 127 hits,
  respectively. Both admit one outsider on Oct 31 and reject the
  17 masked timing calls. The file half retains 97 hits and no errors.
- The interior date has 128 represented and 67 outsider queries.
  Timing produces 105 hits among 120 calls. All three reviews admit
  four outsiders and one of the ten masked calls. These five errors
  are in the same AMAR705 file starting at 20:59:56 UTC.
- On all dates including cold starts, the respective hit counts
  are 149, 172 and 205 of 423 represented queries. Timing gives
  330 hits, eight wrong represented calls and 84 of 396 outsiders.
  The two history rules each accept one of 423 masked queries and
  the file half accepts three. Masks reuse the natural queries.

Removing Oct 30 from calibration leaves no history on Oct 31.
For Nov 1, dropping one calibration date changes either rule to
30 or 60 hits with the same four outsiders and one mask. For Nov 5
the ranges are 56–75 forward and 62–76 reverse. Removing Oct 31
introduces one and two masked calls respectively on Nov 5. Only
the cutoff is chronological. Tracks are offline and both directions
reuse recordings. No inference about unique sources or future
accuracy is supported.

## Replay

Python 3.11 standard library with [forward scores](https://github.com/alitsvin/whales2human/tree/537886ee910fc738dd843eb84191b1713b7e6a40/experiments)
and [reverse scores](id-weakreverse-decisions.csv) in experiments. Place the forward tree at ../review2327.
All three input hashes and the prior cutoff table are checked.
Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90)
and [the reconstruction](id-weakreverse.md).

```bash
set -eo pipefail
set -- ../review2327/experiments experiments/id-weakreverse-decisions.csv
python3 -IB experiments/id_reversehistory.py "$@"
git diff --exit-code -- experiments/id-reversehistory-cuts.csv
python3 -IB experiments/id_reversehistory_score.py "$@" | cmp - experiments/id-reversehistory-results.txt
```
