# Can a post-dive coda recover the profile of the preceding dive?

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

Unlike #1671 and #1895, recover the earlier depth trace rather than
classify the current state. This is a limited test of a dance-like
account. There are no independent prey coordinates or verified
recipients. Before planning we counted eligible dives and post-dive
calls on the parent and a broader table, without testing associations.
Use only the 635 parent calls. One example per complete dive with
at least one such call in the next 15 minutes.

At each integer second from 0 to floor(length/fs)−1 read p at
floor(second*fs). A dive is a maximal run at >=20 m bounded on
both sides by finite samples <20 m, at least 300 s with peak >=100 m.
End is first following second below 20 m. From end inclusive up
to the earlier of end+900 s and the next qualifying dive start
exclusive, take the earliest parent onset (row order breaks ties).
Use the absolute mean depth in metres in each chronological
quarter (numpy.array_split on seconds, earlier quarters take
remainder). Aim to recover all four on another deployment date.

After the coda, fit to all other dates excluding all IDNs in the
test fold. Equal train rows, ridge penalty 10 on slopes, unpenalised
intercept. Population z scores fit on training rows (constant to zero).
Predict four depths jointly. Models in order: training mean profiles,
context (log seconds since dive end using log1p, depth_m and vertical_ms),
context plus pitch_deg, roll_abs_deg and cos/sin onset pose, then
also log nClicks, log first gap, log median gap and log Duration.
Compare mean absolute error across quarters, dives within tag, tags
within date then dates equally. Show each date. Compare reversed
predicted quarters as a direction control. Also report whether the
full model beats the movement model on another task: choose the
observed profile over the closest other complete dive in duration
on the same tag, earliest on ties, smaller mean absolute error wins,
ties .5. Skip if no alternative.

Main statistic = movement error minus full error. Rotate the four
audio columns together in chronological order among eligible dives
within each tag. Enumerate every combination including identity
and refit. Upper tail with ties within 1e-9, exact fraction. Require
>=5 dates, >=10% lower error than movement and training mean,
p<=.01, better than reversed and >50% true profiles retrieved.
Report the sensitivity removing the largest date and refitting,
breaking count ties by sorted date. No selection to rescue a miss.
Dives and nearby behaviour can be correlated within tag.
