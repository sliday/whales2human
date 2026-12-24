# Do both frozen seven-mark models transfer to 2005 mono tag crops?

Exploratory external check of [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167)
on separate equipment and dates. [#1519](id-joint.md) used four marks
and proposed catalogue names. [#2159](https://github.com/DenisSergeevitch/whales2human/pull/2159)
received grouped doublets. [#2169](https://github.com/DenisSergeevitch/whales2human/pull/2169)
compared eight-mark stereo splits with two rows supplied. These mono
crops have been used repeatedly. Prior local sw061b results suggest
single rows can cause false splits even at good overall precision.

## Support fixed before scoring

Use [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
anchor positions and common clocks and the existing pooled-lag table
for date and catalogue label only. [Audit](id_riskmono_support.py)
verifies exact 441-sample window IDs and 44.1 kHz mono. Among 1,275
marks, remove all occurrences of repeated windows and all marks within
441 samples of any other annotated mark in that component. Use the
earliest seven consecutive surviving marks within two seconds per
transitive PCM component. Require continuous decoded coverage from
1,411 samples before to 353 samples after, verifying exact agreement
wherever crops intersect. No audio interpolation. Exclude all cases
where a mark's [-88,353) cut reaches .999 absolute magnitude, with
no replacement.

[Support](id-riskmono-support.txt) gives 72 of 173 components, then 67
after clipping on seven dates. 31 one-row cases, 35 two-row cases,
one three-row case. Only one two-row example has a single catalogue
label. One triple has two labels. Show both explicitly. No reliable
comparison between such rare strata. Check the 62 trials covered by
a single continuous crop, without changing primary selection.

## Frozen predictions and challenge

Apply both full #2167 models from 1a4d930401ce3f286de80e993204be590b9bdc6c.
Use printed logistic coefficients and inclusive thresholds. Standardize
only by their respective S04 or Remote training tables. First reproduce
all 537 previous test probabilities to 1e-12 and exact decisions.
Demean 441 native samples, Hann, FFT bins 30–200 inclusive. Apply
#2166 63 unordered split scoring to shuffled marks (seed 2163).
Model inputs only spectral explained fraction, centroid distance,
runner-up gap and unique level agreement. Check input reversal.
No names, dates, crop membership or order enter prediction.
No fitting, threshold change, model selection or pooling across models.

Score exact splits up to exchange of groups with fractional tie credit
and zero outside two groups. Primary reference is crop row. Repeat by
catalogue label, with no attempt to infer names or physical sources.
Report issues, errors, false splits among singletons, exact recovery
among doubles, 3+ calls, per-date results and date omissions without
refitting. Compare raw spectral and level explained-fraction rankings
at equal global and per-date issue counts, fractionally including
boundary ties. As a secondary check repeat pooled counts on the three
dates contributing both single and double rows to expose date imbalance.

For each frozen rule flag failure if fewer than 20 issues across at
least three dates, pooled error above 10%, single-row false split
above 10%, or either rate exceeds 10% after removing one date.
Check separately whether the precision gain over both raw rankings
reaches five percentage points globally and within dates and remains
positive globally on every date omission. Even passing would not
validate safety or establish independent sources. Marks, dates and
catalogue attributions may depend on the acoustics.
