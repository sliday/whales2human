# Can mistaken sides account for the loss?

24 December 2026 UTC · supplementary plan before this check.
The original result is already known. On 2 March 2015 the eight
opportunities lost 40.72 deg². Seven of ten rotations did at least
as well as the observed sides. The acoustic data, wearer calibration
summary and movement outcomes are all reused. This is an exploratory
audit of that loss. It cannot provide an independent test of contact.

[The overlap pilot](https://github.com/DenisSergeevitch/whales2human/pull/1474)
used wearer calibration on this deployment. [Stereo separation](https://github.com/DenisSergeevitch/whales2human/pull/914)
and [frequency checks](https://github.com/DenisSergeevitch/whales2human/pull/1583)
checked whether two trains shared a delay. [Delay change](https://github.com/DenisSergeevitch/whales2human/pull/1348)
and [turn continuity](https://github.com/DenisSergeevitch/whales2human/pull/1714)
stress earlier motion. We ask whether a direction screen would pass
the wearer's own marked calls, and whether even assigning directions
after seeing the turn could rescue this specific rule.

## Treat the wearer as a candidate

Use the same 218 S19A marks on sw061b and the same ordered S07 stereo
join, [timing conventions](IMPLEMENTATION.md), [signal and S06 motion
gates](PLAN.md). Submit each mark to its own prefix measurement with
the other 217 marks as possible competitors. No spacing, no outcome
requirement. Do not exclude the wearer. Report how many pass the
pre-turn history and prefix measurement (before side classification)
and how many produce an apparent outside side for each role. Record
the first loss, separately by role. Count every marked opportunity,
including duplicate or overlapping views within the date. The
denominator is never a count of independent animals.

Use the fixed primary calibration first. Then omit the entire recording
chunk of the candidate from calibration to guard against a favourable
in-chunk fit. As in run.calibration, use all measurable wearer prefixes
for this fit, including those without usable turn history. Among the
remaining chunks with at least five such marks, regress median delay
on median forward projection, equal chunk weights with intercept. Require
at least three chunks and strictly positive slope with nonzero predictor
variation. Otherwise abstain. Substitute this intercept and slope for
the fixed offset and scale everywhere in classify. Keep every other
threshold. Report how many of the original eight survive with the
same, reversed or uncertain side. Never replace abstentions. Include
the direction of the role pass-rate contrast in each chunk where both
roles have measurable candidates. A passing wearer label is a conflict
with the label. It need not be a false assignment. Labels are retrospective
and may depend on sound strength. This cannot validate absolute left/right.

## Give the rule the most favourable possible sides

Hold the original eight cases, forecast times, motion fit, pre-turns and
outcomes fixed. Enumerate all 256 side vectors. For each re-evaluate
the original five-degree correction including its activation gate.
Report how many vectors beat history and automatic reversal on the
same eight calls, the greatest gain over history with each exact number
of sign changes from the measured vector, and the fewest changes that
beat both controls. Repeat requiring one common sign flip per flipped
recording chunk, enumerating the eight chunk choices. Include the
original orientation and its global mirror. These are upper bounds
using outcomes, never frequencies of real errors or candidate forecasts.

For the measured sides, check analytically whether weakening the step
could rescue the rule. Let a equal side on activated rows, zero otherwise.
For residual e = wrapped(observed − history), prove no wrap boundary
is crossed for e − a d from d=0 through 45° by checking both endpoints.
If satisfied, mean gain is 2 mean(a e) d − mean(a²) d² in deg².
If the linear coefficient is nonpositive and at least one row is active,
every positive step up to 45° loses. If this fails, report the test
inconclusive. No tuning or change to the planned five-degree result.

Run `python3 -IB side_check.py D OUT` after the original replay. Independently
verify the key counts, side survival and bound from the raw inputs using
the alternative reconstruction in audit.py. Retain all previous results.
