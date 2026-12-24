# Plan · Transfer the T-42 overlap-ending test to May 2018

Committed before reading any May overlap-ending outcomes. Owner: `@siriusfreak`; continuation of PR #42.

## Why this sample

T-42 failed on S01 and the single S05 encounter: matched controls ended as often as exposed codas. S04 provides two different recording dates and an independent annotation workflow. It is the next untouched source already credited by the project. This is a transfer of the frozen rule, not a new acoustic feature or a rescue of the failed S01 result.

Previously examined: the T-42 plan and outcomes, the public S04 inventory, PR #11's role parsing and distinct rhythm-break endpoint, and PR #7's waveform-boundary plan and report. No S04 overlap-ending pairs or outcomes have been computed. PR #7 already showed that a pulse search can cross an annotation row boundary and miss a known continuation. Therefore an empty annotation interval is not evidence of silence.

## Inputs and eligibility

- Use the 27 nonduplicate first worksheets listed under `S04/` in `experiments/inputs.sha256`. Verify every launch SHA-256. Files remain outside the public tree. `sw140a` and `sw140b` are 2018-05-20; `sw143a` is 2018-05-23. One worksheet clip is one recording for matching; both dates belong to the broader May field context and are not independent encounters merely because there are many clips.
- Use the same source-assignment screen as PR #11: exclude `sw140b_Coda_27` and `sw143a_Coda_8`, and exclude a whole sheet unless every role label in its first worksheet is integer 0 or 1. Report all excluded sheets and rows. These decisions use role metadata, not the new outcome.
- Parse click times from column five onward. Require positive internal gaps. A focal call has at least four clicks and an entering call at least three. Both focal roles 0 and 1 are eligible; roles remain local labels, not identified whales.
- Apply T-42 without changing its rule. At the first different-role onset strictly inside focal gap `k >= 3`, predict `nClicks - k <= 2`. Use only the first exposed gap per focal call. Previous pace is the median of earlier completed gaps; elapsed time is from focal click one through click `k`.
- Controls share clip and focal role and `k`, have no different-role onset anywhere in their gap, differ by at most 100 ms elapsed and 10 ms pace, last at least the exposed cue offset, and have no earlier exposed gap. Rank by elapsed difference plus four times pace difference, then worksheet row. Take the nearest three. Without one, abstain. Compute observed endings minus matched expectations and the secondary unmatched contrast exactly as in T-42.

## Decision and reporting

A **failed transfer** is a pooled matched advantage at most zero. **Directional consistency** requires at least 10 matched exposed gaps, a positive pooled advantage and a positive advantage on each date separately. Anything else is **inconclusive**. Even directional consistency cannot meet T-42's original three-date candidate floor and will not be called independent confirmation. Report the exact two-date sign-flip distribution descriptively, never as a significant replication.

Publish sheet/row locators, all exclusions, exposed and matched counts, per-date observed and expected values, leave-one-date-out effects, every miss and every matched control. Do not select alternative role subsets, click positions, tolerances or endpoints after seeing the May result. Do not rescore S01 or S05 or change their committed manifests.

## Coverage and independent check

The primary transfer concerns annotated endings only. PR #7's mono waveform audit cannot validate absence or assign a source. Any audio inspection is therefore secondary and cannot convert a failed or inconclusive annotation transfer into a positive behavioral claim. No new playback or animal contact is involved.

A second implementation will independently parse the worksheets, construct exposed/control rows and compare every matched key, outcome and expectation. Run the existing S01 and S05 replays as regression checks before and after adding the S04 option. Their primary lines and manifests must remain byte-identical.

Planned command, with `xlrd==2.0.2` in an isolated environment:

```sh
python3.11 -I experiments/overlap_ending.py \
  --may "$D/S04" --csv experiments/overlap-ending-may.csv --details
```

Stop after the frozen transfer, date and control checks, and independent row-by-row comparison. A small or empty matched sample is a complete evidence-gap result, not a reason to search another May threshold.
