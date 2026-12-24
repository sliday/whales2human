# T-243 follow-up · Can one missed click account for longer gaps near buzz endings?

@SeiOkami with OpenAI Codex · exploratory audit

By a published buzz end, are longer gaps between the presumed wearer's late clicks consistent with isolated omissions in a locally regular train? An omission can leave one almost-double interval among four regular neighbors. Distributed slowing changes surrounding intervals too. A genuinely emitted double interval or a detector artifact can look like an omission. There is no listener, prey-capture outcome, independent click label or prospective endpoint. The audited end selects the windows and supplies no evidence for either mechanism.

## Inputs and eligibility

Use all 28 Norwegian tag views in [S243C](../SOURCES.md#s243c-individual-buzz-clicks) and matching [S101B](../SOURCES.md#s101b-buzz-tables) `btab` marks by full tag ID. Group by year and Julian deployment day from the name, including the 2005 199 trio and the 2017 182 and 186 pairs crossing midnight. Treat all dates as spent, use no training or holdout, and allow repeated animals and dependence within a field year. The [T-243 comparison](../theories/failed/quieter.md) used changes in gap and level within the first four seconds of these same seven tag views across three deployments. #2436 compares buzz gaps across releases and #2383 plants missing whole buzzes. This study uses the local geometry of gaps within the same buzz. Before freezing we checked schema, span and click coverage only. Every click in the release falls within 11 ms of a marked span.

Use `btab` elapsed start and duration and MAT elapsed detections at stored precision, without UTC alignment or clock corrections. Reject a tag if timestamps are nonfinite or not strictly increasing, or if clipping flags are unavailable or invalid. Require finite start and duration at least 3 s. Reject any mark overlapping another finite positive span by positive length, including exact duplicates. For start S, end E and midpoint M, compare [M−0.5,M+0.5) with [E−1.1,E−0.1), in seconds. Keep gaps between successive detections whose endpoints both fall in the window. Require at least ten gaps per window. Use all valid marks, irrespective of class, exposure or quality, to describe the release. Run a sensitivity excluding whole buzzes with any clipped detection in either window. Use the source table's existing wearer and interval attribution.

## Comparison

For each window, average gap = total span between first and last observed clicks divided by gap count. Use the signed late-minus-middle difference of log average gaps per buzz, with positive values denoting slowing. For each gap with two neighboring gaps on each side in the same window, require all four neighbors to be 8–80 ms inclusive and longest/shortest ≤1.20. Let p be their median. Mark the center as omission-compatible if gap/p is in [1.85,2.15]. Contrast its frequency with the sum of frequencies in [1.55,1.70] and [2.30,2.45], with the same qualifying denominator and equal total band width. For this auxiliary contrast require ≥3 qualifying centers in both windows and report its separate denominator. Each candidate repair splits a gap into two equal gaps without changing the span. Recompute both averages with one added interval per candidate and take the new log contrast. The change measures sensitivity to this defined omission mechanism.

In each eligible window take the earliest run of six consecutive gaps with seven unclipped endpoints, each gap 8–80 ms and max/min ≤1.12. One deterministic deletion at the shared endpoint of gaps three and four creates a known double gap among four unchanged neighbors. The paired smooth control uses five regularly varying gaps spanning the same total duration with fractions (1,1.2,1.6,1.2,1)/6. Apply the same detector to the center in both controls. No random plant selection. These idealized shapes are checks of the rule, with broader detection failures and abrupt emission changes still possible.

## Decision and replay

Average each contrast across buzzes within tag, tags within deployment day, then days equally. Require ≥10 eligible buzzes per included day, ≥8 such days and ≥4 years. For controls require ≥100 plant pairs per window, from ≥8 included days, and equal-day detection ≥80% for deletions and rejection ≥80% for smooth controls in each window. Resample whole years with replacement 10,000 times with NumPy default_rng seed 243080, retaining the day weighting. Report 2.5th/97.5th percentiles, leave-one-year-out ranges, per-day counts and local row identifiers with paired scores for all eligible events.

Require raw slowing ≥log(1.05), a bootstrap lower bound above zero and positive leave-one-year-out estimates. If repaired slowing retains more than half of raw slowing in every leave-one-year-out comparison and the bootstrap lower bound of repaired minus half raw exceeds zero, reject isolated compatible omissions as sufficient to explain most of measured slowing. If repaired slowing is at most half of raw and late sideband-adjusted excess is positive, the mechanism remains compatible. Otherwise abstain, including when support or control gates fail. Show the clipped-free sensitivity without changing the primary verdict.

Check SHA-256 against the three linked source entries before reading data. Isojunno, Miller and their field and annotation teams supplied the data. Article CC BY. Link to supplements and publish only permitted aggregates and code. Planned Python 3.11, NumPy 1.26.4, SciPy 1.16.2 replay with single-threaded numerical libraries:

```sh
python -I -X utf8 experiments/buzz_terminal_gaps.py PATH_TO_SHEET1 PATH_TO_SHEET2 PATH_TO_SHEET3
python -I -X utf8 experiments/buzz_terminal_gaps_check.py PATH_TO_SHEET1 PATH_TO_SHEET2 PATH_TO_SHEET3
```
