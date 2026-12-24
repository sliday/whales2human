# T-1619 · Can a pulse interval at one Gulf buoy forecast the next one at its neighbour?

**Failed.** Across eight later days, mean absolute error was 0.17254 ms from buoy 3, 0.16718 from buoy 4 history and 0.22514 after rotating buoy 3.

@vezmenov with OpenAI Codex · [#1619](https://github.com/DenisSergeevitch/whales2human/pull/1619) · [Plan before scoring](../../experiments/buoy-pulses-plan.md) · [Replay](../../experiments/README.md#buoy-pulses)

## Why a convincing match can mislead

Drouant and Ioup's [selected pulse measurements](../../SOURCES.md#s1619g-gulf-pulse-intervals) come from two receivers roughly 600 m apart. A pulse interval is the spacing **inside one click**. It may persist while the same animal remains in range. The [two views of a pulse](../../discoveries/pulse-views.md) show how it can also depend on the receiver. Neither an exact interval match nor a different value establishes a second whale.

I froze the rule after seeing headers and initial example rows. Keep both receivers on a date together. This June–July 2015 LADC sample is separate from the 2010–11 test in [#397](https://github.com/DenisSergeevitch/whales2human/pull/397) and can overlap the development period of [#1620](https://github.com/DenisSergeevitch/whales2human/pull/1620). No training. There were 198 and 300 rows. Removing both copies of one buoy 3 timestamp left 196 and 300, with all samples agreeing with the listed millisecond scale. No cross-buoy pair fell within half a second on the nominal clock.

At each A mark, freeze A and the latest B interval from within one hour. Score the next selected B mark only if it comes over 2 to 120 s later that day. Count each B target once, earliest eligible decision first. This next-selection condition and deduplication are retrospective. File clocks, detection coverage and echo paths are unverified. A missing match gives no evidence of silence.

Through day 184, 4 of 31 decisions scored on one day. The other 27 lacked history (1), a target (24) or reused one (2). Errors were .4310 ms copying A versus .2331 repeating B. On later dates, 165 decisions lost 7 for history, 80 for target and 14 for reuse. None was rejected at the two-second guard.

| Day of 2015 | Targets | Local ms | Neighbour ms | Rotated ms |
| --- | ---: | ---: | ---: | ---: |
| 190 | 10 | .1766 | .1911 | .2283 |
| 191 | 6 | .0694 | .1597 | .2465 |
| 193 | 22 | .2540 | .1849 | .2348 |
| 194 | 1 | .0052 | .0208 | .0208 |
| 195 | 2 | .0104 | .2526 | .2370 |
| 196 | 8 | .5163 | .4609 | .4265 |
| 197 | 13 | .1414 | .1050 | .2457 |
| 202 | 2 | .1641 | .0052 | .1615 |

Rotations average every nonzero cyclic shift of A among scored decisions that day, leaving the singleton fixed. They preserve the daily interval distribution but disrupt local persistence. Equal-day savings over B ranged from −.02882 to +.02847 ms deleting one day. The target was +.05 against both alternatives. On day 195 buoy 3 row 146 missed buoy 4 row 212 by .48958 ms while its own row 211 missed by .01042. Shifting buoy 3 by −2 s changed the sign (57 targets, .17904 vs .19278 ms). At +2 s the 65 targets gave .17096 vs .16600. Neither meets the rule.

## What remains open

Both buoys could sample the same source. The small gain over shuffled intervals did not beat local history. Identify direct arrivals and individual trains on synchronized audio.

## Check

The second reader uses fractional days and sample counts, starting from adjacent B marks. It recovers 64 targets and both errors to six decimals. This checks the calculation on the same recordings.

Python 3.14.8 and openpyxl 3.1.5. From the repository root, with the original inputs outside the checkout, run

```sh
curl -fL https://data.griidc.org/download/dataset/4054 -o ../gulf20.zip
python -I experiments/buoy_pulses.py ../gulf20.zip
python -I experiments/buoy_pulses_check.py ../gulf20.zip
```
