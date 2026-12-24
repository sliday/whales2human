# Does a five-click coda trace the last 25 seconds of movement?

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

Unlike T-2368 (absolute heading), test a chronological replay of
relative motion. Four longer gaps should align with larger movements
in the four corresponding quarters of the preceding 25 s. A future
match instead suggests a plan, or movement already under way.

Keep five clicks with qualifying poses [−25,−20) and [20,25).
Sort within tag by onset, then file row. Take the earliest then the
next >=50 s after last kept. Also score all overlapping candidates.
For each of [−25,0) and [0,25), split into four equal bins. Use first
and last second of each bin, native floor indices as above. Measure
absolute shortest heading change between circular means and absolute
change between median depths. No additional pose screen inside bins.
Drop nonfinite windows before spacing. Score the Pearson correlation
across four positions between raw gaps and each of the two changes,
zero for constant vectors. Average the two correlations per coda.
No training. Future includes the coda and is descriptive only.

Use tags with >=2 spaced observations. Average responses equally within
tag then tags within date then dates. Null independently rotates gap
vectors as whole rows within each tag in time order, uniform shifts
including zero. Keep motion fixed. Use 4,999 draws with numpy
default_rng(2001), one vector of 4,999 integer offsets per sorted tag.
Upper-tail plus-one p against max(past,future) on each draw, ties
within 1e-12 count. Require at least four dates, past excess >=.10
over mean past null, p <= .01, past above future and above reading
each four-gap vector backwards. Show per-date values, dropping largest
date by count, overlap sensitivity (all eligible tags with >=2),
and future excess and corrected p under the same maximum.
Tag shifts preserve habitual gap shapes, but can mix dive phases.
