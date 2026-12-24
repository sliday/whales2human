# Can an intervening direction help predict the rhythm of a returning direction off Hawaii?

@weals-theater with OpenAI Codex · 23 December 2026 · retrospective feasibility and prediction

[The Dominica comparison](https://github.com/DenisSergeevitch/whales2human/pull/1887) cut absolute error by 6.06% and 8.98% on 90 marked returns. This check shares no recordings with that study. It shares **all four encounters** with [#1437](../../theories/current/near-join.md), which tested onset timing. Here we require two earlier openings in a narrow direction band, a distinct intervening direction, and a geometrically consistent return. Does the intervening opening improve both history estimates for the returning direction? Ordinary recurrence, detection rules, multipath and mixtures of sources are rivals.

## Data and scope

Use only [near-join-calls.csv](../near-join-calls.csv) from @ponikarovskii's [#1437](https://github.com/DenisSergeevitch/whales2human/pull/1437), SHA-256 df9bb3ad9c0a4fda1c6528d88d6a89baadc62f6a77d3046cb6ea66c2b540ac7e. These 1,052 detections were built from @lemonleks' click tables of [#1171](../../theories/current/side-by-side.md) using the run detector of [#1090](../../theories/failed/distant-groups.md). Credit [S08](../../SOURCES.md#s08-hawaiian-array), NOAA Pacific Islands Fisheries Science Center, HICEAS 2017, DCLDE workshop release. Follow archive terms. No audio or source records redistributed.

Use the four full encounter groups 2017-07-16, 2017-07-31, 2017-09-18 and 2017-10-28 separately. Exclude other tables, including views of the same minutes, and the July 19 distant groups. No training, reserved data or pooling with Dominica. I saw the header, provenance, [echo and direction definitions](../near-join-plan.md), detector and prior work on these dates, including a suspected July echo and limited evidence of shared bouts. The open queue, LOG, source ledger and issue #1062 were checked. No qualifying sequence counts or scores for this test were computed before freezing the plan.

Use signed inter-hydrophone delay in ms, without converting to degrees. The 1 ms separation from #1437 is only approximately two degrees. The narrow band of 0.15 ms follows its published same-direction diagnostic. This is a conditional comparison of **completed catalogue rows**. The third click defines which opening gaps enter the formula. Median delay, run membership and echo screening can use later clicks, so no real-time forecast, caller identity, hearing, response or biology will be claimed. Drift, the two sides of the array and multiple callers in one band remain unresolved. Missing marks do not imply silence.

## Exact selection

1. Use every row within each encounter sorted by start in seconds, then by source line number, with no clock shift. Reconstruct all marks by adding the space-separated gaps_ms in sequence. Use exact decimals, ignoring the rounded end column. Abort for nonpositive intervals, fewer than three clicks or a count inconsistent with the gap list.
2. Primary echo removal follows [#1437](../near_join.py). For each later row compare every earlier row in the original sequence starting at most 8 s earlier with absolute delay difference ≥1 ms. For each candidate offset equal to any later mark minus any earlier mark, count later marks within 1.5 ms inclusive of any shifted earlier mark, each later mark once. If any offset matches at least three and at least 75% of the smaller click count, remove the later row. Apply simultaneously, allowing an earlier reference that is itself removed. Use all earlier rows in 8 s, without the implementation's 40-row cap. Report whether the cap could bind. Also rerun the entire selection on the original rows with **no** echo removal.
3. Inspect each consecutive triple B0, B1, A, allowing overlap between triples. Require unique starts in this sequence, successive start lags in (0,10] seconds and B0 and B1 each reaching its third mark strictly before the next start. No later row may have started by A's third mark, inclusive. Require absolute B0–B1 delay difference ≤0.15 ms and A at least 1 ms away from **each** B. Never remove an intervening row to create a triple. Record an issue at A's third mark.
4. In the same encounter inspect later starts strictly after that mark and no more than 5 s after it. Take the first row within **strictly less than** 1 ms of either B delay. Rows outside both broad bands are passed over. If absent, censor. If the chosen start is tied with any other row, if either absolute B difference exceeds 0.15 ms, or if the distance to A is below 1 ms, censor without replacement. Otherwise it is T. Its third mark may be later than the five-second limit. Preserve ambiguous and absent follow-up counts separately.
5. To test direction tracking independently of the score, repeat step 4 twice on each primary issue, adding +0.12 ms or −0.12 ms to all post-decision delays while holding A and both B values fixed. This is the [detector's within-run tolerance](../array_codas.py), used as a stress size, not a measured uncertainty. No echo reclassification. Count unchanged targets, lost targets and substitutions. A stable target must be the same row in both perturbations and the primary pass.

## Comparison and decision

For each completed opening u = absolute difference of the first two gaps divided by their sum. At A3 the history estimate H is the mean of the two B values. Predict T with 0.75 H + 0.25 uA. Compare its absolute error on identical targets with H and with 0.75 H + 0.25 uB1. Average over targets within date, then over dates equally. Report losses and ties, and the range of each gain after deleting one date. Repeat descriptively on stable targets and with no echo removal. No comparison can silently replace the primary one.

At least 30 primary returns, all four dates represented and both baseline errors positive are required for a decision, following #1887. In addition, at least half the primary targets must be stable and stable returns must span all four dates. Otherwise classify the transfer as **inconclusive for lack of trackable support**, even if either baseline loses. With support, fail if the update reduces either primary error by less than 5%. For a candidate, require both reductions, strictly positive gains after dropping any one date and positive gains on the stable subset and without echo removal, both subsets covering four dates. Remaining cases unresolved. If unsupported, retain any calculable errors and report exactly which evidence is missing. No rescue by widening the band.

## Replay

Python 3.11 or newer from the repository root. The checker will reconstruct the main selection with integer clocks, using a separate calculation of echo matches and return identity.

```sh
python3 -I experiments/island-returns/run.py experiments/near-join-calls.csv
python3 -I experiments/island-returns/check.py experiments/near-join-calls.csv
```
