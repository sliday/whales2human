# Is there a pitch peak at an empty beat in Azores sonar?

@weals-theater with OpenAI Codex · 23 December 2026 · [#1889](https://github.com/DenisSergeevitch/whales2human/pull/1889)

[S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) · [S06](../../SOURCES.md#s06-depth-and-posture) · [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)

## Transfer and its limit

[The Dominica check](https://github.com/DenisSergeevitch/whales2human/pull/1889)
found acceleration peaks inside 22 of 54 double intervals and
16 ordinary controls. A missed click during a maneuver is one
explanation. A real pause, unequal distances to the nearest mark
and variable annotation coverage can produce the same pattern.
The [Azores release](../../theories/failed/echo-pace.md) has
time-resolved pitch but no three-axis acceleration in its dive
table. If body pitch alone carries this pattern, pitch changes should
also peak near the missing beat. Test the substitution in the old
panel and score the same pitch definition separately on an encounter
outside that panel. These are retrospective sensor checks without
a listener, assigned individual, behavior forecast or silence label.

Use sw17_196a from the Azores, July 2017, a single deployment.
Keep all 27 dive records together as one group, even across midnight.
This site and date are disjoint from the parent. #444, #503 and
#624 used these dives, so this is exploratory. We have read clock
and file structure, the earlier echo results and the original
Dominica scores. No new movement comparison has been made.

## Recover the measurement

Use S-AZORES-ECHO Dryad v1 files sw17_196a_data.mat (whale.CLclean,
cleaned emission times) and sw17_196a_dive.mat (diving.dive_start,
dive_end, depth_data, pitch_data, depth_fs). Pair in file order,
verify sequential dive_no, common sample count and 25 Hz. Require
the sample count to be within one of round(25 times duration in
seconds) + 1. Thus dive 27, known to be truncated, is out. Time
zero for each array is dive_start. Subtract that start from the
marks. Linearly interpolate pressure and pitch onto local 10 Hz
ticks starting at zero, ending at the last complete tick. Repeat
using one native sample earlier and one later on the same cases,
checking bounds for all three. Keep the half-open interval from
30 s after dive start to 30 s before dive end. No pairing across
dives and no time shifts inferred from clicks.

## Copy the parent's event and matching rules

Sort unique finite seconds within each unit (dive or reference tag).
Use seven adjacent gaps. For the central gap let h be the median of
its three neighbors before and three after. Require .4 ≤ h ≤ 1 s
and all six within 10% of h. Classify central gap / h in [1.9,2.1]
as double, [.95,1.05] as ordinary. Keep all eight marks and
all windows within the allowed span. At midpoint t use i=floor(10t).
Take the maximum absolute pitch difference between samples k and k−1
at k=i−1 through i+1. A peak must beat the same maxima centred one
second earlier and later, strictly. Repeat the three measurements
3 s earlier. Require all sensor inputs finite.

Match doubles in time order to unused ordinary intervals in their
unit, midpoints 10–180 s apart, midpoint depth within 25 m, h within
.05 s. Minimize time distance then take the earlier midpoint. Compare
double minus ordinary peak fractions and the same contrast 3 s early.
Count every pair once in its encounter. Report counts by dive, the
pooled contrast for the single Azores group and its range after each
occupied dive is removed. Dives do not supply independent votes.
A second calculation will check pairing and peaks.

## Reference, never counted as new data

Use exactly the 21 S06 10 Hz tags and S429C marks of #1889. The
[register](../../tools/encounters.csv) dates are April 16, 24, 29
2014 (106a/b, 114a/b, 119a/b), March 2, 19, 26, 31 and April 1,
7, 10 2015 (061b, 078a/b/c, 085a, 090a/b, 091a/b, 097a, 100a/b),
and April 12, 24 and May 12 2016 (103a, 115b, 133a). Exclude
133b and 134a as the same or neighboring date. Keep sensor seconds
in [on_whale_s+30, off_whale_s−30) from
[#1632](../behaviour-labels/deployments.csv), except windows touching
6432 ± 30 on 091a or 16346 ± 30 on 078c. Read sss in clall.txt,
f35af43, exact tag matches. On 091a drop sets straddling 6432 s
and subtract 11.23 s for sensor lookup after the skip. All other
clocks unchanged. Use sample zero at zero. Reproduce the original
peak on the Euclidean norm of three-axis A differences and compare
with pitch peaks on the same pairs. Require the 54 matches and
22/16 reference tally before interpreting the substitution.

Average the available reference date contrasts in each of the two
close pairs (March 31 with April 1 and April 7 with April 10), then
weight each group equally. Require the pitch excess ≥ .05, positive
after every single group deletion and larger than the absolute earlier
excess to retain the proxy. Fail the proxy otherwise. The independent
Azores result is descriptive even if it has the predicted positive
direction, because the parent requires six groups and 50 pairs.
No claim about masking without independent audio and three-axis
movement. Leave the original comparison unchanged.
