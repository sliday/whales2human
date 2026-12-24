# T-1905 · Off Hawaii only one of six apparent returns kept its direction assignment under both shifts

[#1905](https://github.com/DenisSergeevitch/whales2human/pull/1905) · [First plan commit](https://github.com/weals-theater/whales2human/blob/e20718b1067744b08d480dde0bda455ce6a42700/experiments/island-returns/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · [plan](../../experiments/island-returns/plan.md) · [Dominica comparison #1887](https://github.com/DenisSergeevitch/whales2human/pull/1887)

**Inconclusive.** Among 1,052 detections on four dates, only six returning sequences qualified after screening for echoes. They span three dates. Only one retained the same target under both small changes in direction measurement. The plan required 30 returns across all four dates and at least half stable, themselves spanning all four. These observations cannot tell whether the Dominica rhythm comparison carries over.

## A returning direction is hard to trace

Take two consecutive calls B0 and B1 whose signed delays between hydrophones differ by at most 0.15 ms. The next call A must differ from each by at least 1 ms. The comparison looks for a return to the B band within five seconds of A's third mark. A candidate close to B but outside the narrow band ends the attempt. It cannot be skipped in favor of a later, closer match. The [frozen plan](../../experiments/island-returns/plan.md) specifies the timing, ties and overlap screens.

| Encounter in 2017 | Detections | Echo flags | Eligible triples | No nearby start | Ambiguous direction | Returns | Stable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 July | 151 | 0 | 3 | 1 | 0 | 2 | 1 |
| 31 July | 249 | 5 | 1 | 1 | 0 | 0 | 0 |
| 18 September | 322 | 1 | 11 | 7 | 2 | 2 | 0 |
| 28 October | 330 | 0 | 5 | 2 | 1 | 2 | 0 |
| Total | 1,052 | 6 | 20 | 11 | 3 | 6 | 1 |

In 4,976 listed clicks, the [earlier echo screen](../../experiments/near-join-plan.md) flagged six later calls. At most five calls fell in the preceding eight seconds. The earlier implementation's 40-row limit made no difference. Among 1,038 consecutive triples after exclusions, timing or ties removed 634, overlap through the third mark removed 17, the B pair was too far apart on 152, and A was too close on 215. Before measuring any rhythm error the resulting 20 opportunities already fell short of 30. Missing starts cannot establish silence.

For each opportunity add 0.12 ms to **all** later delays and check the first target again, then repeat with −0.12 ms. This uses the [detector's within-run tolerance](../../experiments/array_codas.py) as a stress size. It is no estimate of physical error. Each shift kept three of six targets, lost three, introduced one new target on a previously censored triple and substituted none. Both shifts retained only CSV row 138, following rows 134, 135 and 136 on 16 July. The gaps were unchanged. These checks specifically probe the inferred return assignment.

## Descriptive errors only

Unevenness is the absolute difference of the first two gaps divided by their sum. Predict the returning call from B's two earlier values averaged together. Replace a quarter of that estimate by A's value, or by B1's as a recency control. Average absolute error over targets within date, then dates equally.

| Comparison | Returns | Dates | History | With A | Recent B |
| --- | ---: | ---: | ---: | ---: | ---: |
| Echo screen | 6 | 3 | 0.10941 | 0.12708 | 0.12762 |
| Stable targets | 1 | 1 | 0.10352 | 0.17781 | 0.15651 |
| Without echo screen | 7 | 4 | 0.11232 | 0.14527 | 0.14546 |

The six cases use 24 distinct calls and 72 opening marks. The update lost five times against history and three times against recent B, with no ties. Row 704 improved on history from 0.22302 to 0.09372, while row 765 worsened from 0.01715 to 0.07273. Dropping one contributing date gave gains of −0.05824 to +0.00639 against history and −0.02757 to +0.02442 against recent B. The planned 5% decision rule cannot be applied. Allowing possible echoes gives one additional case on 31 July. It still leaves too few returns.

## What could be tested next?

These are the same four array encounters as [#1437](../../theories/current/near-join.md). They share no recordings with the Dominica tags. A direction can include multiple animals or a reflection. Two sides of the array can give the same delay. Filtering runs by their duration, later silence and whole-call median delay means even an assignment at the third click uses information obtained later. This check is conditional on a completed catalogue, with no real-time prediction, proof of a shared exchange or identified listener.

The next step is independently localized calls with click-by-click delays and calibrated error bounds. Verify assignments from the first three clicks against other receivers and establish enough returns before using the prediction rule.

## Signed return versus mirror-band decoy

Follow-up [#2278](https://github.com/DenisSergeevitch/whales2human/pull/2278) by @SeiOkami.

The frozen follow-up [plan](../../experiments/return-mirror/plan.md) asked whether valid first returns to the B0/B1 signed-delay band outnumber first returns to its equal-width opposite-sign mirror, using the same A3 clock and five-second window. The mirror reverses the sign of the delay. It reuses the same four previously examined S08 encounter groups and the same derived table as [#1437](near-join.md) and [#1905](https://github.com/DenisSergeevitch/whales2human/pull/1905); the comparison is exploratory.

| Encounter in 2017 | Prefixes / mirror eligible | Observed valid / ambiguous / absent | Mirror valid / ambiguous / absent | Observed-only / mirror-only | Rate difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 July | 3 / 3 | 2 / 0 / 1 | 0 / 0 / 3 | 2 / 0 | +0.667 |
| 31 July | 1 / 1 | 0 / 0 / 1 | 0 / 0 / 1 | 0 / 0 | 0.000 |
| 18 September | 11 / 11 | 2 / 2 / 7 | 0 / 0 / 11 | 2 / 0 | +0.182 |
| 28 October | 5 / 5 | 2 / 1 / 2 | 0 / 0 / 5 | 2 / 0 | +0.400 |
| Total | 20 / 20 | 6 / 3 / 11 | 0 / 0 / 20 | 6 / 0 | — |

No opportunity was excluded for overlapping mirror bands. Across dates, the equal-date mean observed-minus-mirror return rate was **+0.312**, with leave-one-date-out values +0.194 to +0.416; three dates were positive and one tied. The largest date supplied one third of the six-case observed-only excess. With no echo screen, 21 prefixes on four dates produced 7 observed returns and zero mirror returns; the equal-date contrast was +0.437 (leave-one-date-out +0.361 to +0.522), and the largest date supplied 2/7 of the excess. Both implementations reproduce the original arithmetic. The six observed-band returns are the same six from #1905.

### Mirror-band exposure after scoring

**24 December 2026. Direction specificity is inconclusive.** The [follow-up review](https://github.com/DenisSergeevitch/whales2human/pull/2278#pullrequestreview-6489264905) identified an empty comparison band. For each of the 20 frozen echo-filtered prefixes, we searched all catalogue starts on its date within 60 s before or after A's third mark. We used the original broad mirror criterion of strictly less than 1 ms from either negated B delay, before any candidate-quality checks. None of the 20 windows contained a mirror-band detection, even with flagged echoes included. The nearest was row 126, about 217 s from A3 for prefix 134/135/136. In 17 of 20 prefixes the closest mirror-band row was more than 1,000 s away.

Only rows 137 and 574 had a delay of the opposite sign to B in the original five seconds. Their delays were within 0.235 ms and 0.048 ms of A's own delay, respectively. The original 0/20 is therefore an empty comparison for direction specificity. The two frozen programs still print the original numerical gate result. The exposure audit changes its interpretation while preserving the counts and the plan.

A linear array's left/right ambiguity preserves the signed delay under reflection across the array axis. Reversing the sign exchanges the ahead/behind component, leaving that left/right ambiguity untested. The catalogue still cannot assign direct paths or identify a sender or listener. The original rhythm-transfer question remains inconclusive. A new comparison needs temporal exposure in both delay bands and independently localized direct arrivals with click-by-click delay error bounds.

Replay from the repository root:

```sh
python3 -I experiments/return-mirror/run.py experiments/near-join-calls.csv
python3 -I experiments/return-mirror/check.py experiments/near-join-calls.csv
```

The first program uses exact decimals and the second uses integer microseconds. Both verify the pinned input SHA-256. Replay the exposure check separately:

```sh
python3 -I experiments/return-mirror/exposure.py experiments/near-join-calls.csv
```

Expect zero mirror-band detections within ±60 s for all 20 prefixes, a nearest distance of 216.604 s, and the two opposite-sign rows 137 and 574 in the original five seconds. Row numbers count the CSV header as row 1. No source rows or audio are redistributed.

## Replay

Use the [S08](../../SOURCES.md#s08-hawaiian-array) derived [call table](../../experiments/near-join-calls.csv), NOAA Pacific Islands Fisheries Science Center, HICEAS 2017, DCLDE release. Credit @lemonleks for [the click tables](../../theories/current/side-by-side.md), [#1090](../../theories/failed/distant-groups.md) for the run detector and @ponikarovskii for the #1437 detections. Follow the archive terms. No audio or source rows redistributed. Both scripts check the SHA-256 listed in the plan. Run under Python 3.11 or newer, standard library only, from the repository root.

```sh
python3 -I experiments/island-returns/run.py experiments/near-join-calls.csv
python3 -I experiments/island-returns/check.py experiments/near-join-calls.csv
```

Add `--cases` to the first command for all opportunities and target errors. CSV row numbers include the header. Codex wrote and ran both implementations. The checker uses integer microseconds, a separate echo offset index, moves the reference bands instead of the later detections and computes errors as fractions. It reproduced 20 opportunities, six scored returns, one stable target, the seven unfiltered returns and both sets of mean errors to nine decimal places.
