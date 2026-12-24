# Does an empty tag or possible release change the coverage limit?

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory
follow-up after `3c8182c9`. We read [@siriusfreak's independent
review](https://github.com/DenisSergeevitch/whales2human/pull/474#pullrequestreview-6436167421)
after completing the [first check](chorus-views-plan.md). That review
reports 384 selections (+.066 to +.47, median +.251), a peak near
287 m on 133b and possible release near 16,320 s there and 21,700 s
on 103a. Dropping the last case on each gives 6/14 vs 19/69, it
reports. We know the full first results, including the 192 nonempty
selections, the missing 114a trace and the last case on 133b.

**Prediction.** Allowing 114a as a zero-bout alternative on
2014-04-24 reproduces the reported range to within .002 at the
lower end and .005 at the upper end and median. Failure of any
check leaves the discrepancy open. Count selections and actual
dates contributed. No need for the missing trace: one annotated
call cannot meet the minimum of three. Repeat the two coverage
counts in [#474](https://github.com/DenisSergeevitch/whales2human/pull/474)
and both rate contrasts on the expanded set. Retain the original.

**Availability check.** Use the same [S19A](../SOURCES.md#s19a-retagged-deployment)
and [S06](../SOURCES.md#s06-depth-and-posture) as before. No new
release detector. Check each trace's maximum raw and trailing-median
pressure depth and whether it ever reaches 300 m. A shallow maximum
does not prove an instrument limit or exclude a real absence of dives.
For 133b and 103a compare per-axis acceleration SD (population)
in the 60 s before and after the review times and over the rest
of each trace. Report missing values. These are diagnostics only.

Impose the review times as hypothetical recording ends, then stop
30 s earlier as for the original release flags. Rebuild crossings,
coverage and both sets of selections from scratch for each scenario.
Do this for last end and observable closure with the usual 900 s
rule. Preserve already observed successes. Report changed cases and
whether any selection now passes either minimum, and repeat without
2016-05-12. The review times were chosen after looking at the traces.
No new holdout, adjustment to the original scoring or claim of
confirmed detachment.
