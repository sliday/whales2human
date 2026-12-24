# Does roll reverse the turn associated with the same rhythm?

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

Unlike #31 (predict roll) and #1908 (echolocation), test whether the
sign of body roll changes how a social rhythm predicts a turn.
Use guy_coda_type 1+1+3 with five clicks, finite median roll in
[−1,0) of absolute size 10–90° inclusive and eligible pose [8,10).
Target is the shortest signed turn (−180 to 180 degrees) from the
onset pose to that future pose. Predict after the coda and onset
window finish. Exclude durations >=8 s. Earlier motion can explain
a turn without a code.

For each date hold out all its tags and remove every test IDN from
training. Fit ridge regression of the signed angle with unpenalised
intercept, slope penalty 10. Standardise on training rows only using
population SD (constants to zero). Base features: signed roll in
degrees, absolute roll, roll sign, T-686 heading_change_deg,
depth_m, vertical_ms and pitch_deg. Add three log ratios ICI1..3
each divided by ICI4 and log Duration for an additive model.
The mirror model adds the four acoustic columns multiplied by roll
sign. Clip forecasts to ±180°. Score absolute shortest angle error.
Average rows within tag, tags within date, then dates equally.
Compare all three against predicting no turn.

Require mirror gain over additive >=2°, lower error than base and
no turn, wins over additive on >=2/3 dates and p <= .01. Reference
rotates the four sound columns together in onset order separately in
each tag and sign, refitting both models. Use 1,999 shifts per sorted
(tag, sign), including zero, numpy default_rng(2101). Plus-one upper
tail including ties within 1e-10. This preserves habitual sound by
side, not time-varying state. Repeat errors without largest date and
on tags with both signs. Report each date. Distinct signed slopes
could only motivate a later semantic study, not establish a command.
