# Does a matching reply accompany continuation of a turn?

Exploratory, 23 December 2026. Reused DSWP recordings, no untouched
encounters. We saw counts, coverage and [T-2368](https://github.com/DenisSergeevitch/whales2human/pull/2368)
before planning. These five follow-ups share dates. Treat p <= .01
as a screen per study. A small p alone cannot establish meaning.

## Common sample

Use the [pinned T-2368 code](https://github.com/eugeneasib/whales2human/tree/e197b0e67f6804884c4a94b2b16189eb72c94a2e/experiments/acoustic-compass).
Start with all 635 annotated wearer codas from social.audit. Join
S19A retagged.csv to T-686 retag_context.csv by line from 2 and tag.
Focal=1, motion ok, both view_risk and dual_credit zero. Drop sw106b,
sw114b, sw119b and sw133b for compass problems. Require at least 3
clicks, all n−1 intervals positive, sum within .005 s of Duration.
TsTo is onset in tag seconds. No cross-tag clock alignment. Keep tags
with >=5 qualifying onsets. S06 pose at [−1,1) and other stated pose
windows uses native indices floor((TsTo + offset) * fs), start included
and stop excluded. Require full data, finite head, pitch and p,
median absolute pitch <45°, median depth >=1 m, mean heading vector
length >=.8. Use its angle. For the future [20,25) end before known
release. Follow [T-686](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/experiments/galapagos-ocean/extensions/dominica.py)
for its 30 s release buffer and exclusions. These are attributed calls,
without independent echo, attachment or recipient verification.
The initial deployment dates (yy/day of year) are 15/061, 078, 085,
090, 091, 100, 16/115, 14/119 and 16/134. Group by tag minus final
letter. Repeated IDN and social contexts can link different dates.
No detection gap is assumed silent. Body heading need not equal travel.

## Prediction

Unlike #1943 and #2083, compare only exchanges with a recorded
nonwearer next mark. Sort all original rows within Tag and REC by
onset then input row. Next must be Focal=0, motion ok, view_risk and
dual_credit zero, >=3 clicks, start 0–5 s inclusive after focal end.
Use the 635 parent calls with valid [20,25) pose. Require positive
reply gaps summing to duration within .005 s, reply end before +20,
and valid pose in the second immediately before reply onset.
Never skip an intervening mark. This tests an annotated sequence,
not an identified listener or verified reception.

Initial direction is the sign of the T-686 heading change from −6
to −1 s on the caller tag. Keep absolute changes from 3° to 90°.
Continuation means the shortest signed change from the second before
reply onset to [20,25) from initiating onset has the same sign.
Zero counts as non-continuation. Decision after reply completion.
Match = same click count AND L1 distance between the two vectors of
intervals divided by their own sums <=.20. No labels fitted.

Only tags containing both classes contribute. Report raw continuation
fractions and the mean within-tag difference (match minus mismatch),
equal tags per date then equal dates. Adjust by weighted least squares
on the binary outcome: one intercept per tag, absolute initial change,
signed shortest turn from initiator onset pose to pre-reply pose
times initial sign, depth_m, vertical_ms, log focal and log reply
click counts, pause seconds and match indicator. Use equal total weight
per date then tag then row. Report coefficient of match, no extrapolated
probabilities. If rank deficient call the adjusted comparison unidentified.
A common activity state or turn in progress could explain both.

Control rotates match labels together in onset order within tag,
retaining turns, other covariates and class totals. Refit 4,999 draws
including zero shifts (numpy default_rng(2201), one vector per sorted
tag, positive roll). Upper tail plus one, ties within 1e-10. This
control can break associations with click count. Require >=4 dates
with both classes within tag, full rank, raw and adjusted gains >=.10,
adjusted p <=.01, positive adjusted effect on every date deletion.
Show all usable dates and report if limited support prevents inference.
