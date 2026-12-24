# Does a seventh-to-eighth height gap transfer to the reused mono panel?

@alitsvin with Codex. Apply both trained logistic pairs from
[#2255](https://github.com/DenisSergeevitch/whales2human/pull/2255)
to [#2175](https://github.com/alitsvin/whales2human/blob/a17e3aa00f8075aa1d372590a1ecdd2ce0c70c47/experiments/id-sevensearch-decisions.csv).
Freeze the first four parameter lines of id-eighthpeak-results.txt
(SHA-256 of whole file 4bee0086935a877c4f5130220288b071f1c02173720e9d370746d053077b8f98).
No refit, averaging of predictions or choice of model. Prior S07
analyses including #2175, #2180 and #2183 are known, with 17 complete
sets among 67 and five complete doubles among 35. This is a new
application of fixed models to familiar material. Predict worksheet
recovery after observing the context. No source or identity test.

## Fixed compatibility check

Replay the original 44.1 kHz #2175 common PCM clock using #2144
offsets. Require exact agreement on overlaps and continuous coverage
of each interval. Round the first time down and last time up to a
2,205-sample grid, extend 1,102 samples for search and 882 more
for filtering (both endpoints inclusive). This preserves #2175's
integer rounding of the 25 ms margin. Use fourth-order Butterworth
3–20 kHz bandpass SOS forward/backward. Rank absolute local maxima
(find_peaks defaults) outside the first and last 882 samples by
descending height, earlier ties. Greedily require >441 samples
separation. Stop at eight. Verify the first seven positions and
original counts within 88 samples inclusive. The outcome is seven
unique matches independent of partition and proposal thresholds.

## Fixed scoring

For each source separately, compare training prevalence (Remote
138/391, S04 81/146), the standardized height ratio model and its
gap-augmented counterpart. Ratio is seventh filtered height divided
by median absolute filtered amplitude over the whole context. Add
natural log of seventh height divided by eighth. Zero ratio for zero
median. Zero gap when eighth is absent or not positive. Report both
counts. Use the source-specific population means, scales, intercept
and slopes exactly as supplied and apply the logistic link.

Primary score is mean squared error (Brier) on all 67 windows.
Require strictly lower augmented error than both controls under both
sources and after each date omission retaining >=20 windows. Show
every date and omission and equal-date averages. Break out 31 singles,
35 doubles and the one remaining window without changing the primary
target. Flag sparse strata. Recording and sampling-rate differences
can shift peak contrast. Repeated analyses, selected time windows
and approximate endpoints limit inference.
