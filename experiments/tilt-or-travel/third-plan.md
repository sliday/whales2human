# Issue the forecast on click three

2026-12-23 · @sotnik000 with OpenAI Codex · [T-1955](https://github.com/DenisSergeevitch/whales2human/pull/1955)
· exploratory follow-up requested after [the fixed clock failed](../../theories/failed/tilt-or-travel.md).

All 17 late nose-up conflicts missed 0.8 s in one excerpt, sw100b003.
The new question is whether a forecast issued when the cue actually
becomes observable works outside those recordings. An ordinary descent
cue and a tilt-dependent cue should disagree for nose-up animals.
Shared movement, or a turn already underway while we wait for mark
three, can make the latter look useful. Require the extra interaction to
help after accounting for that wait and movement through the decision.

## Freeze before computing new outcomes

Keep [the original plan](plan.md), including the two ridge models, all
features, score, original seven S01 fit dates and five-second horizon.
Change the entire decision clock from onset + 0.8 s to the third annotated
click, with **no upper time limit**. At least three marks, first two gaps
each at least 10 ms. Check every other series on that tag for a mark
from 2 ms before onset through click three inclusive. Stop the check
there. Require the same pre-onset conflict. End issue medians immediately
before click three. Predict depth five seconds after it less depth then.
Anchor every shift, clash check and spacing calculation accordingly.
No later clicks, final duration or future pressure in the decision.
Refit from scratch on the seven earlier dates with this clock.

* First report the five old later dates as a sensitivity analysis. Show
  what happened to the 17 missed starts, how much one day matters and
  scores in each orientation. Their outcomes and the results of #1741
  are known. No tuning. Keep the 0.8 s scores intact.
* Apply the same fits separately to the two remaining dates in the
  [S06 archive](../frame-qc/files.tsv), neither used in the original
  #1955 analysis. Use [S19A](../../SOURCES.md#s19a-retagged-deployment)
  sw103a on 2016-04-12 and sw133a on 2016-05-12. Verify Focal against
  Whale on both. Use the same REC, TsTo and ICI parsing as S01. Native
  10 Hz pressure and pitch, cap at recording end. No known release flag.
  Verify [digests](../inputs.sha256). S19A already uses the
  [better supported 133a clock](../../theories/failed/jocasta.md).
  Do not apply the 7446.3355 s adjustment again. Keep sw133b (all Focal
  missing) out of the main analysis. Separately describe its local marks
  as anonymous timing only, never another date. No reusing one animal
  as proof of two voices. These tags appeared in other analyses including
  [#1741](../../theories/current/count-repeat-transfer.md). Date-disjoint
  from #1955, no independent collection or guarantee of different animals.
* Evaluate the two panels separately. Print all test lines, classifications
  and signed predictions. Show zero, persistence, base and interaction MSE,
  equal weight per nonempty date. As before require positive interaction
  slope, 2% improvement, both orientations helped, majority of dates,
  beating both simple alternatives, a gain without the largest date and
  above the 95th percentile of 999 within-REC rotations (seed 20261223,
  freeze both fits). Show all ordered date resamples and omissions where
  defined. Require smaller relative improvement 10 seconds before the
  cue. Report any failed conditions. With fewer than three dates, ten
  decisions in either direction or half movable the mechanism stays
  inconclusive. The two additional dates can challenge the update but
  cannot establish it. Empty panels are unscorable.
* Repeat at ±0.5 s sensor offsets, with the original stronger conflict,
  and greedy six-second spacing in issue order. Drop the busiest training
  date and refit. Score frozen predictions on cases still opposed at issue
  (same pitch sign and continuing prior vertical direction since onset).
  To isolate gap order, swap the first two gaps holding their sum fixed
  and compare the resulting gain with the real gain. Count later missing
  measurements by cue sign and check that masking later marks preserves
  decisions. Keep labels provisional. No raw arrival, propagation, clipping
  or filtering-delay validation. Independently reimplement case selection
  and both primary scores from the source tables.

From the root use the original Python environment and run
`python3 -I experiments/tilt-or-travel/third.py S01.csv S06_FOLDER S19A.csv`.
No outcome under this new clock has been computed for this study yet.

## Additional checks after the primary score

The update lost 4.08% on 19 reused cases. Neither additional date had
an eligible primary decision. The separate anonymous 133b comparison
lost 8.90% on 16 cases. Keep those results. Before further tabulation,
check whether any of the 41 excluded competing prefixes on 103a and
133a even had a conflict. For coverage only, remove the competing-mark
filter on these two dates without refitting. Report any such predictions
as contaminated. Also intersect the 16 anonymous cases with the
[paired clock witnesses](../../theories/failed/jocasta.md). Use mutually
unique equal-length series of at least four clicks, every gap within 2 ms,
and report offsets and 133a roles. This uses later marks only to assess
support for attribution. Do not select primary decisions with it. Finally
compare both clocks on their shared later S01 rows to separate changes
of sample from changes of timing, targets and training.

## Paired timing audit after finding zero overlap

The zero intersection between nine paired series and 16 anonymous cases
is already known. Diagnose that exclusion without fitting a new rule or
using future motion. Reuse the same nine matches and the 133b local
clock. Report each B line with its A counterpart. At B check competing
marks, the two-second pre-onset depth change, pitch and displacement from
onset through the third mark. If the whale was moving toward the nose
before the first mark or already changed direction by the third, that
motion cannot be attributed to the completed prefix from timing alone.
Use the same half-second trailing medians. Recheck the conflict at ±0.5 s
sensor offsets and count distinct pre-onset and issue samples. Do not
classify the start of a response from overlapping measurement windows.

Separately ask whether the proposed match was distinguishable **by**
the third mark. Count all 133a series agreeing with the first two 133b
gaps to within 2 ms each, irrespective of total length and role. Also
count candidates in the reciprocal direction. Check whether each gap
contrast has the same sign on both tags. Full series matching, even with
a unique opening, supplies no independent location or proof of hearing.
Do not add these cases to the score. This is a retrospective audit.
