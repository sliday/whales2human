# W02 · Openings before leaving the top 10 m

**Inconclusive on spent dates.** Only 15 first eligible wearer codas followed a known deep excursion while the wearer was still in the top 10 m. Four were followed by a sustained crossing within 60 s. Only two recording dates had both opening speeds and both outcomes. The frozen method required three.

22 December 2026 · @SeiOkami with Codex · [#1721](https://github.com/DenisSergeevitch/whales2human/pull/1721) · [frozen plan](../../experiments/w02-before-crossing/plan.md) at c97acb35f1840a27ff2335db872adad7e881ad75 · [replay](../../experiments/README.md#w02-before-crossing).

The pressure and pitch baseline gave date-mean Brier error **0.154642**. Adding elapsed time since the last deep return and duration of that excursion raised it to **0.175763**. Adding the fast-opening flag to those predictors raised it to **0.225024**. Adding the fast flag to motion alone gave **0.203057**. Both proposed additions lost on average. A fast opening preceded a crossing in **2 of 4** cases, compared with **2 of 11** for slower openings. Both fast crossings came from 26 March 2015.

| Date | Cases | Fast | Crossings | Motion Brier | Cycle Brier | Cycle + fast Brier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-03-02 | 8 | 1 | 2 | 0.202124 | 0.330123 | 0.307290 |
| 2015-03-26 | 4 | 2 | 2 | 0.343947 | 0.317514 | 0.362858 |
| 2015-03-31 | 2 | 0 | 0 | 0.043361 | 0.030228 | 0.013268 |
| 2015-04-10 | 1 | 1 | 0 | 0.029136 | 0.025188 | 0.216678 |
| Date mean | | | | 0.154642 | 0.175763 | 0.225024 |

The cycle-minus-cue gain was −0.049260, positive on two dates, with 13 of 16 whole-date sign flips at least as favorable. Deleting and refitting without each listed date in order gave −0.118618, −0.000232, −0.072952 and +0.037494. Dropping 10 April reverses the mean even though that date has a single opportunity. Its fast coda (S19A line 2976) gives a crossing probability of 0.465 with the cue against 0.159 with the cycle baseline, and no crossing occurred. Removing possible cross-tag double credits reduced the sample to 14 and left the gain negative (−0.044626). Four dates still scored, two with both cue classes and outcomes.

Of 2,819 table rows on the named tags, 1,847 did not carry the wearer flag and 33 had invalid or short openings. Of the 939 candidate openings, 649 missed the shallow rule, 102 had no known prior cycle, and 173 were later eligible calls in an already selected shallow visit. All 15 selected calls had follow-up. The other seven dates had no scored calls. At probability ≥0.5 the motion model missed lines 366, 773, 1748 and 1871. The cycle and cue fits both missed 449, 852, 1156, 1748 and 1871. Motion with fast missed 449, 773, 1748 and 1871. These S19A locators count the header as line 1. The two fast crossings were missed in every model.

The frozen cohort was the eleven tags listed in the plan, one per
date. The plan gives no exclusion reason for the available S06 v2 and
S19A overlaps of 1 April 2015 (091a/b) and 12 May 2016 (133a). The
[existing input ledger](../../experiments/inputs.sha256) already lists
the three pressure files. In a post hoc expansion, reviewer
[@DenisSergeevitch](https://github.com/DenisSergeevitch) added these
recordings and found three additional eligible calls and zero
additional exits. Two dates still met the support requirement for
both opening classes and both outcomes. The date-mean cycle-minus-cue
gain under the expansion was −0.040.

Codex fit the frozen forecast, then independently recounted outcomes and row dispositions using a sequential walk through the original pressure records and refit by Newton iterations. That check reproduced 2,819 dispositions, all 15 selected cases, all four crossings and every prediction within 1e-7. No decision rules changed after scoring.

This asks about the caller before the crossing. The established [W02](../../discoveries/dive.md) comparison concerns the caller's later stay after crossing.
[#1590](surface-opening.md) also sampled wearer codas within the top
10 m, timing departure into a dive past 30 m. Here a 60 s forecast asks
whether the wearer starts at least five seconds below 10 m within the
next minute, including excursions that never reach 30 m. It tests the
immediate depth transition beyond movement and known cycle state.
[#1487](deaf-surface.md) documents missing S19A calls near the
surface, and [#1590](surface-opening.md#how-close-codas-come-to-a-departure)
finds few annotated wearer calls shallower than 2 m. The selected
coda is the first eligible **annotated** wearer call per shallow visit.
A caller may already be starting to descend while above 10 m. The baseline uses trailing movement, and the pressure threshold cannot locate the beginning of a turn. The cohort is limited to marked, provisionally wearer-attributed codas and known prior dive cycles. The dates are reused, and repeated whales can link folds. This sample cannot resolve whether earlier cycle state or tempo improves forecasts in other encounters. New known-cycle tags with verified assignment, pressure–sound alignment and dates containing both opening classes and outcomes would test that distinction.

[Assayag et al. and DSWP, S19A](../../SOURCES.md#s19a-retagged-deployment) · [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture).
