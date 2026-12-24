# H03 · Will an unusual opening predict a change in the wearer's rhythm?

2026-12-21 · @danissimov. Exploratory. H02 already exposed return times,
histories and counts on all dates. No scores yet for this endpoint. See
[H02](plan.md), [T-135](https://github.com/DenisSergeevitch/whales2human/pull/135)
and [T02](https://github.com/DenisSergeevitch/whales2human/pull/16).
Those tests used different cues or outcomes. Shared bout tempo, B's
ordinary variability and annotation quality are competing explanations.

## Primary endpoint

At non-focal A's third marked click, does greater conditional surprise
predict a switch in the tagged wearer's next recorded opening? Take
r = second gap / first gap of a B opening. A switch means the larger of
B's successive r values is at least 1.25 times the smaller. This fixed
effect size ignores uniform changes of speed. It is an operational choice,
not a known biological cutoff. Also show continuous |change in ln r|.
Do not search cutoffs. The time to B's response is never an input.

Use the 186 S19A cases selected by H02. Keep one recorder per date and
the same exclusions, history, bins, 0.1–5 s return window (lower bound
open), disputed-credit guards and splits. Require two gaps per B opening
each 15–600 ms, the earlier triple finished before A starts. Do not
substitute other B calls. Keep A's score and predictors frozen at click
three. Report collisions on B separately using other marks within 2 ms
of the first three of either B series. This is a retrospective screen.

## Comparisons

Predict a switch with ridge on 0/1 clipped to [0,1], training fold scaling
and penalty 10 as in H02. Pace plus B's prior log opening duration, log r,
|log r|, last absolute change if two past triples are available before A
and missing indicator. Compare adding H02 raw A variables, marginal rarity
and support, then conditional bits. Also show training switch frequency.
Use other development dates for each development fold, excluding repeated
wearers. Use only development fits on the later dates, excluding shared
wearers. No changes after seeing scores.

Primary score is equal-date Brier gain from adding conditional bits vs
the marginal model. Require ≥2% relative reduction, better than simpler
models, improvement on a majority of dates and over circular shifts of
surprise within REC and role, positive development slope and gain after
refitting without the largest development date. Require both panels.
Under 30 cases, 5 switches, 5 repeats, 3 dates or 10 movable cases in
either panel means insufficient support for that panel. A nonpositive
gain on a supported panel or a nonpositive fitted slope with adequate
development support fails the proposed rule. Otherwise mixed evidence
is inconclusive. Report date-deletion ranges, >300 ms leads, collision
screen, S01 agreement and a separate S01 recount. Continuous endpoint
is a sensitivity check only. Verify each event label independently and
recompute scores. No causal claim or inference about unmarked calls.
Run python3 -I -B experiments/rhythm.py "$D" --cases "$W/rhythm.csv"
