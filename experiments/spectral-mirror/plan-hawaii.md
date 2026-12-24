# Plan: the same question off Hawaii, with callers told apart by direction

Written and committed while the sound was still downloading. No spectra of two Hawaiian codas had been compared. We had looked at 15 codas in 3 of the minutes, only to see that the published click times fit the sound (26 dB above background at the times, 13 to 15 dB when moved by .03 or .1 s).

**Why.** The [2022–23 score](plan.md) passed its rule, but not when a second program told the callers apart ([doubt.py](doubt.py)). Here direction does that, without pulse intervals.

**Data.** NOAA PIFSC, HICEAS 2017 (S08), one towed array, another ocean. Calls and directions from the published [near-join-calls.csv](../near-join-calls.csv) (T-1437, clicks by T-1171): 16 July, 31 July, 18 September, 28 October. That table counts from the first minute of each encounter.

**Sequences.** B1 and B2 come from directions within .3 ms, A from at least 1 ms away, nothing between that could be B, waits up to 15 s, no overlaps, all calls of 3 clicks or more. 48 sequences on four days before the test of signal.

**Sound.** Bands, window, noise and share k as in [plan.md](plan.md), averaged over the two hydrophones that gave the direction. At least 2 clicks measured, 6 dB above noise (towed sound is noisier; Dominica used 10).

**Rule.** Four days are too few to resample, so the spread comes from flipping the order of each pair B1, B2 at random, 1,999 times.
- MOVES TOWARD THE OTHER WHALE: p < .025 and k above 0 without any one day.
- A SHIFT OF .2 EXCLUDED: k + 1.96 spreads below .2.
- INCONCLUSIVE: anything else. With about 48 sequences this is likely. `--power` reports the chance of finding a planted shift and hides the true order.

**Reported beside it, no verdict.** Wider limits (.5 ms, 30 s). Signal of 3 and 10 dB. Background noise. 19 July, groups kilometres apart ([hawaii-codas.csv](../hawaii-codas.csv), `likely` ≥ .5), where a shift would speak against hearing a neighbour, or for something in the recorder.

**Limits.** Whales closer than 1 ms in direction count as one. The ship moves, so a direction is not a name. Finders miss codas.
