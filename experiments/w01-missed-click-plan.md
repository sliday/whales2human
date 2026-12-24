# Plan: is the W01 slowdown a click nobody marked?

Owner: @aklto. Agent: Claude Opus 5.5 (Claude Code). Track: [T03](../theories/current/endings.md), parent [W01](../discoveries/closing.md).
This plan was committed before any statistic below was computed on any collection.

## Question and rival

[W01](../discoveries/closing.md) forecasts that a call ends within two clicks once a gap of at least 100 ms appears from click nine onward, in a call whose opening pace is 30 to 60 ms.
The rival tested here is **a faint click the annotator or detector missed**. If one click in a steady train is not marked, the two gaps around it are joined into one gap about twice the local pace. With a pace of 30 to 60 ms, that doubled gap is 60 to 120 ms, close to the 100 ms trigger. If clicks fade towards the end of a train (a turning or distant whale), missed clicks would cluster near the end, and the "slowdown" would only be the first dropout before the rest become too faint to mark.

The two explanations predict different gaps around the trigger:

* **Missed click.** The trigger gap is the sum of two ordinary gaps, so it is about the gap before plus the gap after. The train then *snaps back*: the next gap is no longer than the gap before the trigger.
* **Real slowdown (W01).** The train slows and stays slow: the gap after the trigger is long too, and the trigger is not a sum of two neighbouring gaps.

## Data and split

* **Primary test: [S02](../SOURCES.md#s02-pacific-codas) main Pacific collection**, all dates, as read by `experiments/closing.py`. W01 was chosen on Dominica (S01) and only transferred to S02, so S02 did not choose the rule. S02 has been used for the W01 transfer and for many other questions. I have read the published W01 outcomes for S02 (268/285, matched 123/129 against 105.17 expected on 28 dates), but no one has computed the gap statistic below on it, as far as the LOG and open PRs show. The thresholds below are fixed here and are not tuned on any collection.
* **Secondary, descriptive:** S03 Galápagos (13 forecasts) and S01 Dominica (development dates, where the rule was chosen; exploratory only).
* Input checksums are verified by `experiments/check_inputs.py` against `experiments/inputs.sha256` before reading.

## Units

The unit is the forecast (one annotated call reaching the trigger). Matched peers are other calls on the same date, exactly as in `closing.py`; a peer can serve several forecasts, so uncertainty is resampled by **recording date** (S02 `date`), never by call.

## Classification (fixed before looking)

For a forecast with gaps `g`, trigger index `k` (the trigger gap is `T = g[k-1]`, the gap before it `B = g[k-2]`):

* If at least one click follows the trigger (`len(g) > k`), let `N = g[k]`. The forecast is **missed-click consistent** when `N <= 1.25 * B` (snap back) **and** `0.8 <= T / (B + N) <= 1.2` (the trigger is the sum of two neighbouring gaps within 20%).
* If no click follows (`len(g) == k`), snap back cannot be checked. It is **missed-click consistent** when `0.8 <= T / (2 * B) <= 1.2` (doubling only). This is generous to the rival.

## Test and score

1. Recompute the W01 matched comparison on S02 with the `closing.py` rules unchanged (same eligibility, trigger, peers, ranking, two-click allowance). It must reproduce 123/129 against 105.17.
2. Remove every missed-click-consistent forecast (peers unchanged; peers have no trigger) and recompute O, E and the advantage per matched case, `(O - E) / n`.
3. Date bootstrap: resample S02 dates with replacement, 2,000 draws, seed 1, statistic `sum(O - E)` over the retained matched forecasts. Report the 2.5 and 97.5 percentiles. Do the same for the full set as a reference.
4. Report counts of missed-click-consistent forecasts by remaining clicks (0, 1, 2, 3+), by date and among hits and misses; the distribution of `T/B` and `N/B`.

## What decides

* **Rival does not account for the W01 advantage on S02 (pass for this rival):** the retained advantage per case is at least 50% of the full advantage per case, **and** the date-bootstrap 95% interval of retained `sum(O - E)` lies above 0.
* **Rival accounts for it (W01 fails against this rival):** retained advantage per case is 0 or below, or under 50% of the full one with an interval that includes 0.
* **No verdict:** anything else, or if the full-set interval already includes 0 (then the test cannot discriminate).
* Expected direction under W01: few forecasts (well under a quarter) are missed-click consistent, and the advantage barely moves.

## Strongest competing explanation and what this cannot exclude

The discovery page names the main rival as consistent rules for cutting a recording into calls. This test does **not** address that rival. It also cannot see clicks that faded *after* the last marked click, only a dropout signature inside the marked train; and a real slowdown that happens to be followed by one quick gap would be counted as missed-click consistent (which only biases against W01).

## Progress check

Stage 1 (Hear), check **settled** (currently 3 of 4). A pass here would rule out one named rival (an unmarked faint click making the slowdown) on annotations of a collection that did not choose the rule. It does not rule out the cutting-rule rival named on the discovery page, so **even a pass leaves the bar at 3 of 4**; I will say so in the PR. A failure would qualify W01 on the discovery page.

## Related open work (checked in open-prs.tsv on 2026-12-22)

* [#1591](https://github.com/DenisSergeevitch/whales2human/pull/1591): W01 excess over rhythm-matched other-year S02 peers, inconclusive. Different rival (rhythm shape of the gaps before the trigger), no missed-click signature.
* [#1564](https://github.com/DenisSergeevitch/whales2human/pull/1564): blind raw-audio W01 test, sparse 1-channel yields and inconclusive 6-channel signal. Audio, not annotations; does not test the gap-sum signature.
* [#1592](https://github.com/DenisSergeevitch/whales2human/pull/1592): S62R seven-click ceiling and audio continuation after the last mark, inconclusive. Different collection (≤10 clicks, cannot host W01) and a ceiling rival.
* [#184](https://github.com/DenisSergeevitch/whales2human/pull/184): most of the Pacific matched advantage is in ≤11-click forecasts that cannot miss. Length rival, not dropout.
* [#1554](https://github.com/DenisSergeevitch/whales2human/pull/1554): plan on missed clicks for the T-1298 length-tempo slopes. Same artefact, different finding.
* [#1029](https://github.com/DenisSergeevitch/whales2human/pull/1029), [#154](https://github.com/DenisSergeevitch/whales2human/pull/154): Dominica catalogue ceiling; W01 threshold sensitivity. Neither tests a missed click.
* Merged [T-1177](../theories/failed/w01-count-clock.md) (learned stopping clock) tested the threshold as a feature, not this rival.

## Commands (to be added with the scorer)

```sh
python3 -I experiments/w01_missed_click.py --pacific "$D/pacific_coda_data.csv" --galapagos "$D/S03/<file>" --dominica "$D/S01/sperm-whale-dialogues.csv"
```

An independent recount with separately written code will recompute the retained O, E and the bootstrap interval on S02.
