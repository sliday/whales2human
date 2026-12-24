# T-211 · Five clicks when the movement vote is close

Owner: @SeiOkami. Exploratory plan for the published Dominica records.

**Question.** Does a fast opening help forecast whether the tagged animal
stays down when earlier motion gives a close vote? On each qualifying
excursion, forecast at the fifth click of the first eligible prefix on the
wearer's tag. The sender is provisionally another whale under #211's source
screens. The measured animal is the tag wearer, already below 10 m at the
forecast. An opening under 500 ms predicts a longer stay. The outcome is
at least 20 more minutes before the start of a five-second visit to the top
10 m. This is a stay forecast among already submerged animals.

**Closest studies.** [#211](../theories/failed/long-return.md) tested this
horizon on the same 34 primary excursions, including 25 also used by
[W02](../discoveries/dive.md). Its full-sample confidence comparison used
a broader history vote. Here the target is a close pre-call movement vote,
and strengthening that very same vote without tempo is the rival.
[#224](https://github.com/DenisSergeevitch/whales2human/pull/224) compares
W02 openings with descent on the development trips.
[#172](../theories/current/dive-windows.md) tests a 30 m crossing within
one minute after a fifth click for a shallow wearer. The Dominica
recordings overlap. Keep all tag views of a date together.

**Input.** Use only primary rows of [the published #211 decision
table](long-return.csv), SHA-256
`41887958a15f4ad5d79db778eba1742366233108252aee821841726f5647532e`.
The groups are 2014-04-16 (106a), 2014-04-24 (114b), 2014-04-29 (119b),
2015-03-02 (061b), 2015-03-19 (078a), 2015-03-26 (085a) and
2015-03-31 (090b). No alternate, later or held-out dates enter. The published
aggregate and disagreements were known before this plan. Input credits,
selection (including follow-up and call attribution), and raw input versions
are in [#211's plan](long-return-plan.md), [implementation notes](long-return-checks.md)
and [ledger](../SOURCES.md). The upstream records are S01 (Sharma et al.,
dialogue labels), S06 (Jacobs et al., v2 pressure and posture), and S19A
(Assayag et al., reannotations consulted for source checks). No raw input
or extra annotation will be acquired.

**Forecasts.** Reuse the stored count `pre_votes`, based on five
other-date neighbors matched on the wearer's speed, pitch, depth and time
since its last shallow visit. All four features end one second before
click one. Include only votes of 2 or 3 of 5, the smallest possible
nonzero majority. Abstain on other votes or missing pre-votes. With
`v` votes for a stay, base probability is `(v + 1) / 7`. Sound doubles
the odds for fast and halves them for slow, borrowing #211's fixed update.
The rival uses the same odds change in the direction of the motion majority.
The discriminator is whether sound improves on both forecasts on those
same opportunities, including where sound and motion point opposite ways.
Use no later marks to update a decision. The original selection and
outcome coverage are inherited from #211.

**Score and stop.** Average squared probability error (Brier loss) within
date, then give represented dates equal weight. Positive gain means the
baseline loses more than the sound update. Show both gains and all rows
where forecasts differ or miss at 0.5, with source row, early vote and
outcome. Show both gains after omitting each evaluation date with fixed
recorded votes, and after excluding W02 excursion links. Enumerate
whole-date sign flips separately for each paired gain as a descriptive
sensitivity. Scope for a positive comparison needs at least three dates
with close votes, each tempo on at least two dates, and each outcome on at
least two dates. If these fail, report insufficient support and the
observed losses. With sufficient support, a match or loss to either rival
fails the added-value prediction. A positive comparison requires a gain
of at least .01 over each, with both gains positive under every single
evaluation-date deletion. Other comparisons are fragile or inconclusive.
No adjustment after inspecting scores.

**Limits and replay.** The table fixes the scored opportunities and
forecasts. It cannot verify the source assignment, direct arrival at the
animal, change in behavior starting before the cue, or shared activity.
No independent listener evidence follows. Run from the repository root
with `python -I experiments/stay_close_vote.py`. Verify decisive sums
independently from the pinned manifest using a second probability and
loss calculation.
