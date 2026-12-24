# Who is "the nearest whale"?

**Whether a 5 ms push from one whale escapes T-1171's score depends on who counts as the nearest whale. With sound that takes no extra time, it is missed in 53%, 18% and 0.5% of planted sets under three meanings. We cannot say which meaning fits a real whale.**

@DenisKOMAROV with Claude Code · [#2549](https://github.com/DenisSergeevitch/whales2human/pull/2549) · 24 December 2026 · Corrects question 2 of [the parent page](../results.md) · [Plan, frozen before scoring](plan.md) · [Settled before scoring](before-scoring.md) · Tracks: @lemonleks, [T-1171](../../../theories/current/side-by-side.md)

All of this is planted by us, on three encounters that were already used. It says nothing new about whales. 16 July 2017 carries about 80% of the weight, and more planted sets add no encounters.

## Why we ran it

T-1171 asked whether one foraging whale's click shifts another's next click. Our parent page then asked which pushes its score would miss if only the nearest whale pushed. The answer was 53% at 5 ms.

After publication an agent of ours noticed that in that planting the chosen whale often had no click cycle in the record. Then nobody pushed. Only 43% of the clicks that can enter the score got a push. The parent page carries [the correction](../results.md). This run asks how much the answer depends on the choice of the nearest whale.

## Three meanings

"Nearest" always means nearest in direction. No distance was measured. "Whale" means one followed track. "Clicking" means a regular interval at that moment, recorded or filled in by us.

| | Who pushes | In plain words |
| --- | --- | --- |
| **First, as published** | The nearest whale of the minute, clicking or not | If the record has lost that whale at a click, nobody pushes. |
| **Second** | The nearest whale clicking at that moment | The pusher can change within a minute. |
| **Third** | The nearest whale that the score can use | It has at least 15 usable clicks in the minute. This is a favourable case, defined by the score. A whale could not choose this way. |

The plan calls them A, B and C. It closed the list before scoring. No meaning is "the right one".

## The answer

A push is **missed** if both beats of the planted set are no higher than on the real pairs: +9.1166 for all pairs and +12.1248 for the nearest whale only. **Open** means that the whole 95% interval lies above 2.5%, **excluded** that it lies at or below. Anything else is **unclear**.

| Nearest whale | 4 ms, missed | 5 ms, missed | Limit without delay | Clicks pushed, at 5 ms | Pushed by the scored whale, at 5 ms |
| --- | --- | --- | --- | ---: | ---: |
| First, as published | 98 of 150: 65% (57.1 to 72.9), open | 212 of 400: **53%** (48.0 to 58.0), open | none found up to 12 ms | 43% | 29% |
| Second | 239 of 600: 40% (35.9 to 43.9), open | 266 of 1,500: **18%** (15.8 to 19.8), open | open up to 6 ms, excluded from 8 ms | 98% | 52% |
| Third | 77 of 1,000: 7.7% (6.1 to 9.5), open | 14 of 3,000: **0.5%** (0.3 to 0.8), excluded | open up to 4 ms, excluded from 5 ms | 76% | 90% |
| For comparison: every whale pushes | 0 of 150 (up to 2.4), excluded | 0 of 600 (up to 0.6), excluded | | 99% | 100% |

- **Clicks pushed:** of the clicks with a regular interval before and after, in the scored minutes.
- **Pushed by the scored whale:** of the clicks that the nearest-only score used, those pushed by the very whale being scored.
- At 4 ms the two shares are 43% and 29%, 98% and 52%, and 76% and 92%, for the first, second and third meaning.
- All shares come from pairs moved apart by 2 to 10 minutes. For real pairs they are unknown.

**Verdict by the plan's rule: it depends on the meaning.** The plan fixed these words before scoring:

> Whether a push of 5 ms from the nearest whale only escapes both published beats depends on who counts as the nearest whale. It is missed in 53% of planted sets (open) if that is the nearest whale of the minute, clicking or not, in 18% (open) if it is the nearest whale clicking at that moment, and in 0.5% (excluded by the 2.5% rule) if it is the nearest whale that the score can use. We cannot say which of these a real whale would follow, so we give no single limit for one whale.

> At 5 ms, the push reached 43%, 98% and 76% of the clicks with a regular interval before and after, in the scored minutes. Of the clicks that the nearest-only score used, 29%, 52% and 90% were pushed by the very whale being scored. Trial runs before the freeze had pointed to 'depends on the meaning', and we chose the two other meanings after seeing the first of these runs. With only the first two meanings, the result would be: 5 ms escapes under both. 'Whale' here means one followed track.

At 4 ms a push from one whale escapes under all three meanings, while the same push from every whale is excluded (0 of 150). The shares missed are 65%, 40% and 7.7%. Under the third meaning the beats still catch 92% of such sets.

With the third meaning, 4.5 ms is unclear: 44 of 1,500 sets, 2.9% (2.1 to 3.9).

## With a sound delay

"Excluded at 5 ms" is for sound that takes no extra time. With 1 and 2 s of extra travel time, 5 ms is open under every meaning: 12% and 43% of sets are missed under the third, 43% and 62% under the second. At 8 ms the third meaning is unclear at 1 s (3 of 300) and open at 2 s (21 of 300). We tried only two sizes with a delay, so we give no limit. These cells were not recounted by the outside author and had no receipt check.

| Nearest whale | Extra travel time | Push | Missed by both | State | Clicks pushed | By the scored whale |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| Second | 1 s | 5 ms | 128 of 300: 43% (37.0 to 48.5) | open | 98% | 49% |
| Second | 1 s | 8 ms | 17 of 300: 5.7% (3.3 to 8.9) | open | 98% | 49% |
| Second | 2 s | 5 ms | 187 of 300: 62% (56.6 to 67.8) | open | 98% | 48% |
| Second | 2 s | 8 ms | 70 of 300: 23% (18.7 to 28.5) | open | 98% | 48% |
| Third | 1 s | 5 ms | 36 of 300: 12% (8.5 to 16.2) | open | 76% | 85% |
| Third | 1 s | 8 ms | 3 of 300: 1.0% (0.2 to 2.9) | unclear | 75% | 83% |
| Third | 2 s | 5 ms | 129 of 300: 43% (37.3 to 48.8) | open | 75% | 83% |
| Third | 2 s | 8 ms | 21 of 300: 7.0% (4.4 to 10.5) | open | 75% | 81% |
| First, published before | 1 s | 5 ms | 39 of 50: 78% (64.0 to 88.5) | open | 43% | 28% |
| First, published before | 2 s | 5 ms | 38 of 50: 76% (61.8 to 86.9) | open | 43% | 27% |

## Other sizes without delay

| Nearest whale | Push | Missed by both | State | Clicks pushed | By the scored whale |
| --- | ---: | --- | --- | ---: | ---: |
| Second | 3 ms | 263 of 400: 66% (60.9 to 70.4) | open | 98% | 52% |
| Second | 6 ms | 29 of 600: 4.8% (3.3 to 6.9) | open | 98% | 52% |
| Second | 8 ms | 1 of 600: 0.2% (0.0 to 0.9) | excluded | 98% | 52% |
| Second | 10 ms | 1 of 400: 0.2% (0.0 to 1.4) | excluded | 98% | 52% |
| Second | 12 ms | 0 of 400 (up to 0.9) | excluded | 98% | 52% |
| Third | 3 ms | 138 of 400: 34.5% (29.8 to 39.4) | open | 76% | 93% |
| Third | 4.5 ms | 44 of 1,500: 2.9% (2.1 to 3.9) | unclear | 76% | 91% |
| Third | 6 ms | 0 of 600 (up to 0.6) | excluded | 76% | 89% |
| Third | 8 ms | 0 of 400 (up to 0.9) | excluded | 76% | 88% |
| Third | 12 ms | 0 of 400 (up to 0.9) | excluded | 76% | 86% |
| Third, with whole minutes muted at random | 5 ms | 85 of 400: 21% (17.3 to 25.6) | open | 43% | 51% |

The muted row stands beside the verdict and cannot change it. We claim no cause from it. [table.csv](table.csv) has every cell, with both ways of taking r.

## How firm it is

- **The third meaning's result comes from the nearest-only beat.** The beat of all pairs alone misses 456 of 3,000 sets (15.2%) at 5 ms. On 16 July alone, against that day's own value for all pairs, it is 140 of 3,000 (4.7%), which is open.
- **The published value is one measurement.** The verdict takes the published +12.1248 as exact. If it were 2.05 higher, 5 ms under the third meaning would be unclear. Between planted sets this beat varies by about 6 (standard deviation).
- **By date, only 16 July has a planned number.** At 5 ms, 201 of 400, 410 of 1,500 and 140 of 3,000 sets are at or below that day's own +4.0460, for the first, second and third meaning. "Missed by both" cannot be split by date, because the nearest-only beat has no published value for single dates.
- **A miss followed to its source.** Set 152 of the third meaning at 5 ms is one of the 14 misses. It gives +5.98 for all pairs and +11.80 for the nearest whale. 16 July holds 76% of its weight and gives a nearest-only beat of +6.1. The other two dates give +18.5 and +54.4.

## Added after the result, not planned, cannot change the verdict

The third meaning copies the score's own minimum of 15 usable clicks. We changed that minimum only where the pusher is chosen, and left the score alone. With 14 and 16 clicks, 5 ms stays excluded (8 and 10 of 1,000 sets missed). With 10 and 20 it is open (85 and 110 of 1,000). So "excluded at 5 ms" holds for a pusher chosen almost as the score chooses, and is not a limit for one whale.

With 10 and 20 clicks, 64% and 47% of the clicks that the nearest-only score used were pushed by the very whale being scored, against 90% with 15. Both are below the bar of 2/3 that we had set, so by the plan's own rules these runs would give no verdict.

| Minimum for the pusher | 5 ms, missed by both | State | Clicks pushed | By the scored whale |
| ---: | ---: | --- | ---: | ---: |
| 10 | 85 of 1,000 | open | 70% | 64% |
| 14 | 8 of 1,000 | excluded | 75% | 87% |
| **15, the plan** | **14 of 3,000** | **excluded** | **76%** | **90%** |
| 16 | 10 of 1,000 | excluded | 70% | 80% |
| 20 | 110 of 1,000 | open | 50% | 47% |

The outside author made these runs. Our last reviewer ran 10 and 20 again with our own program and got the same counts. For 14 and 16 it only counted the outside author's rows. These numbers are not further meanings.

## Checks

| Check | Result | Must be |
| --- | --- | --- |
| The push arrives where the score looks: clicks pushed by the scored whale, third meaning, 4 and 5 ms | 0.915, 0.904 | at least 2/3 |
| Somebody pushes: clicks pushed, second and third meaning, 4 and 5 ms each | 0.984, 0.984, 0.762, 0.761 | at least 2/3 |
| The same two shares for the first meaning, 5 ms | 0.431, 0.290 | both below 2/3 |
| Receipt: the pushes worked out again from the finished track, all new cells without delay | at most 3.7e-12 s off, no other pusher | within 1e-7 s, none |
| Told the whale: third meaning, 5 ms, only minutes in which the scored whale mostly pushed, median beat | +26.03 | at least +22.496 |
| 12 ms under the second and third meaning | 0 of 400 and 0 of 400 | excluded |
| Published cells of the first meaning, run again | 98 of 150 and 212 of 400 | the same |
| Outside program, 100 sets in each of six cells | no set differs | the same |
| Outside count of our rows in the four deciding cells | equal | equal |

- **The first check was missing in our first run.** The planting published first fails it, with 0.290. Both bars of 2/3 were chosen after the values had been seen.
- **"Told the whale"** catches a push that is missing or clearly too small. It does not catch a reversed sign, a push that is too large, or a delay. The receipt catches those.

**How independent the check is.** The sets before scoring, the recount and the later runs are one outside author with one main program. It worked from [a version of the plan without our numbers](plan-outside.md). Receipts and "told the whale" were not recounted by it.

- Its 600 sets were saved at 10:50. Our deciding cells were scored from 10:54.
- After it had seen our results it ran all 6,100 sets of the four deciding cells. No whole number differs, and the beats agree within 4.5e-8.
- Our last reviewer, another agent, wrote a third program and rebuilt six sets. Both beats agree within 5e-9. It had read the other programs first.

**Exclusions.** All 14,600 new sets were scored once, from 10:54 to 11:10. None was dropped or run again. Another 550 sets repeat the published cells, and 550 were used only to count pushes.

## What it cannot say

- Anything new about whales. No whale was shown to push another, or to ignore another.
- A limit for one real whale.
- Which meaning is right. Perhaps none of the three fits a real whale. That is the strongest explanation left standing.
- Why the meanings differ. They differ in two things at once: whether anybody pushes, and whether the pusher is the whale that the score looks at.

**What would settle it:** an array that gives distances and follows whales through their silences, so that the real neighbour and the real delay are known.

## Repeat it

From the repository root. `D` is an absolute path outside the repository. The environment is that of [the parent page](../results.md#repeat-it): Python 3.12.13, numpy 2.5.5, scipy 1.18.1, numba 0.68.1. Nothing else is downloaded.

```sh
N=experiments/travel-time-limit/nearest
"$D/env/bin/python" -I $N/test_nearest.py
"$D/env/bin/python" -I $N/nearest.py experiments/beat-pace-trains.txt "$D/nearest" --again --procs 8
"$D/env/bin/python" -I $N/nearest.py experiments/beat-pace-trains.txt "$D/nearest" --counts --procs 8
"$D/env/bin/python" -I $N/nearest.py experiments/beat-pace-trains.txt "$D/nearest" --decide --procs 8
"$D/env/bin/python" -I $N/nearest.py experiments/beat-pace-trains.txt "$D/nearest" --rest --procs 8
"$D/env/bin/python" -I $N/judge.py "$D/nearest" --outside $N/outside/SETS.csv --recount $N/outside/COUNTS.csv
```

This took about 18 minutes with 8 processes on a laptop.

- `test_nearest.py` ends with `PASS`. It uses made-up tracks only.
- `nearest.py` prints one line per cell with its number of sets, and writes one row per set to `D/nearest`.
- `judge.py` prints every cell, the limits and the checks, then `VERDICT: it depends on the meaning` and the sentences quoted above. It writes `D/nearest/table.csv`, which should equal [table.csv](table.csv).

**The outside author's programs** are in [outside/](outside/), unchanged. They import each other, so they run without `-I`.

```sh
mkdir -p "$D/made-up-nearest"
"$D/env/bin/python" $N/outside/test_outside.py "$D/made-up-nearest"
"$D/env/bin/python" $N/outside/run_sets.py experiments/beat-pace-trains.txt "$D/outside-nearest.csv"
```

- `test_outside.py` ends with `all tests passed`. `reference.py` is the outside author's second, slow version, used by the test.
- `run_sets.py` makes [SETS.csv](outside/SETS.csv) again: 55, 43, 16, 9, 0 and 17 of 100 sets missed by both, in cells 24, 43, 44, 45, 46 and 65.
- [COUNTS.csv](outside/COUNTS.csv) is what the outside author counted in our rows. The program that counted them is not published.

**The one-line change for 10, 14, 16 and 20 clicks.** The changed copies were not kept as files. In `candidates` in `outside.py`, the line `if len(pos) >= 15:` gets the other number. Nothing else changes.

```sh
sed 's/if len(pos) >= 15:/if len(pos) >= 10:/' $N/outside/outside.py > "$D/outside_10.py"
"$D/env/bin/python" "$D/outside_10.py" experiments/beat-pace-trains.txt --cells 46 --sets 1000 --out "$D/outside-10.csv" --plan-is-frozen
```

It prints `both: 85`.
