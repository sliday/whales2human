# Do wearers return to a marked heading after a large turn?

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

Unlike #1235 and #1482, compare return to the same wearer's own
heading after a coda with its return after a matched control moment.
Only a behavioural trace of a possible bookmark is observable.
Select without using the final angle. This is a retrospective
comparison conditional on a large turn, not an onset forecast.

Start from the 635 calls. Require the [−6,−1), [−1,1) and [110,120)
poses, and t+120 strictly before known release (061b 26830, 078a
35600, 085a 34260, 090b 32485, 106a 30655, 119a 33470 s) or within
array bounds for other tags. Require >=1 valid pose among [10,15),
[20,25), [30,35), [40,45), [50,55). Largest absolute shortest
difference from onset among those valid poses must reach 45°.
The binary endpoint is final heading within 15° inclusive of onset.
Also report continuous absolute error.

Generate controls every 10 whole tag seconds, from 10 through the
last feasible time within 30 min of at least one eligible focal onset,
meeting the same movement and coverage filters, at least 10 s from
any S19A onset on that tag. They are unmarked times, not known silence.
For each focal onset, earliest first on each tag, take the nearest
unused eligible control (break ties by earlier time). Require separation
130–1800 s, difference <=30 m in median onset depth, <=30° in
largest deviation and <=45° in absolute pre-turn size from [−6,−1)
to onset. Minimize the sum of those three absolute differences divided
by their respective limits plus time separation / 1800. No reuse of a
control start. Allow overlapping windows in the main analysis. Check
greedily retained pairs separately where all starts (focal and control)
are >=130 s from both starts of every earlier retained pair per tag.

Score the paired return-rate difference, averaging pairs per tag, tags
per date then dates equally. Show raw counts, per-date differences and
drop each date. One-sided exact sign flips of the date differences
(including ties within 1e-12). Repeat with dates linked by shared
wearer IDNs flipped together. Require >=4 dates, >=.10 gain, lower
mean angular error, positive gain on every deletion and both p <= .01.
With fewer than seven independent flips this last criterion is
unattainable. Report as limited evidence. Control windows can share
unobserved cues, and the same heading does not imply the same place.
