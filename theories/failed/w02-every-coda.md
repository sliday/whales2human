# The fast opening at every deep coda added nothing to movement (exploratory)

**Failed, exploratory.** [W02](../../discoveries/dive.md) says a fast
opening (first to fifth click under 0.5 s) goes with a long stay down. We
asked the same question at every eligible coda the tagged whale made
deeper than 10 m, not only its first call of each excursion, and gave the
rival a fuller picture of the whale's own movement. Fitted on the seven
development dates and scored once on six later dates, **adding the
opening did not improve the forecast**. The point estimate was worse, and
the 95 % interval includes zero, so the data show no gain, not a proven
loss. Most outcomes on these later dates were already known before the
plan, so this is an exploratory check, not a blind test (see
[below](#why-this-is-exploratory)). *(Replaced: "**Failed.**" without
"exploratory".)*

Stage 3 (Caller), check **held**: **not passed**, and as an exploratory
test it could not have passed. The progress bar does not move.

| Held-out sample | Codas | Excursions | Dates | Movement only | + fast opening | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All later tags (primary) | 200 | 20 | 6 | 0.0743 | 0.1001 | **−0.0258** |
| Not descending ≥ 0.9 m/s | 43 | 12 | 6 | 0.0857 | 0.1236 | −0.0379 |
| Without 1 April 2015 | 129 | 13 | 5 | 0.0771 | 0.1392 | −0.0621 |
| *Post hoc:* development refit with the shared-click clock | 200 | 20 | 6 | 0.0753 | 0.1005 | −0.0253 |

Log loss in nats per excursion (lower is better); gain = movement only −
with the opening. Primary 95 % interval over 18 clusters (shared
descents merged): **−0.077 to +0.014**; resampling whole dates (post
hoc), −0.101 to +0.023. Gains by date: 1 April 2015
+0.041, 7 April +0.032, 10 April −0.074, 12 April 2016 −0.078, 12 May
+0.023, 13 May −0.299. Three of six dates positive, so every planned
criterion except the sign of the fitted weight failed.

## Why this is exploratory

The plan says it was written "before any outcome on this risk set was
computed". In effect most outcomes were known. #876, by the same owner,
printed the return time of the first call in 18 of these 20 held-out
excursions (the plan lists this). An excursion ends at the next shallow
visit, so that return time and the time of each later coda in the same
excursion fix whether the coda was followed by 20 minutes away. #876 had
also shown that the sign of earlier vertical speed separates all 18 of
those trips ([W02](../../discoveries/dive.md)). At coda level the same
split holds without exception (counted after independent review): all
168 away codas were made while sinking at +0.77 m/s or faster, all 32
returns while rising at 1.00 m/s or faster, and all 106 fast openings
while sinking at +0.80 m/s or faster. Within each movement group the
opening had nothing left to explain, and that was largely knowable
before the plan. [AGENTS.md](../../AGENTS.md#before-looking-at-the-answer)
calls a test on outcomes already seen exploratory. *(Replaced: the plan
described here and in the PR as "committed before any outcome on this
risk set was computed". The committed plan file is left as it was.)*

## What happened

The direction W02 predicts is there: all **106** fast openings on the
later tags were followed by a stay of at least 20 minutes. But so were
**62 of 94** slower openings. All 62 were made while the whale was
already sinking at 0.5 m/s or faster (median 1.13 m/s), and all 32
slower openings followed by a quick return were made while it was
rising (median −1.39 m/s; this split was counted post hoc, after the
score). The movement model knew this. The opening
pushed those forecasts toward "back soon" and was wrong. The worst
cases are sw134a (S19A lines 3910, 3911 and 3913) and sw100a (lines
2899–2901): spans 0.78–0.84 s, descending 0.9–1.1 m/s at 34–54 m, all
followed by long dives. *(Replaced: "lines 3910–3913"; line 3912 is not
among them.)* The largest wins were fast openings on 1 April 2015
(sw091a/b), the date that also helped W02 most in #876.

On development data the same model looked useful: leave-one-date-out
gain +0.041, positive on 6 of 7 dates. That did not carry over.

**Post hoc, after review** (none changes the verdict):

- Leaving out each held-out date in turn, the gain stays negative:
  −0.062, −0.029, −0.014, −0.013, −0.034 and −0.011 (without 1 April,
  7 April, 10 April, 12 April, 12 May and 13 May). Without sw134a's
  single excursion it is −0.011.
- Keeping the 173 codas dropped by the two exclusion rules gives 241
  held-out codas: gain −0.031, interval −0.081 to +0.008, still
  failed. Only 41 of the 173 are on held-out tags; the other 132 go
  back into the development fit. *(Replaced: "Keeping the 173 codas
  […] gives 241 held-out codas", which implied all 173 were
  held-out.)*
- **Room for a gain was small, and movement made no errors to fix.**
  The movement model's held-out loss was 0.074 nats, which is the
  largest gain any cue could have achieved. It put none of the 200
  held-out codas on the wrong side of 0.5; the lowest probability it
  gave an observed outcome was 0.759. So this test could only measure
  calibration: whether the opening sharpened or blunted forecasts that
  were already on the right side. (In sample on development, movement
  had 3 of 574 codas on the wrong side and the model with the opening
  1.) *(Replaced: "It could detect a cue that corrects the movement
  model's few confident errors, and the opening did not." There were no
  such errors on the held-out codas.)*

**Post hoc, after independent review** (`caller_dive_review.py`; none
changes the verdict):

- **Wrong clock in the double-credit rule.** The plan's clarification
  put same-date tags on the S19A `TagOnTime` clock. On two development
  dates that clock is about an hour off. It puts sw090b at −2,150 s
  from sw090a, but 189 codas listed on both tags put it at +1,449.7 s,
  the offset [T-1229](../current/companion-stop.md) and #907 use. sw078a
  against sw078c gives 6,066 s, against 2,466.8 s from 9 shared codas.
  On the planned clock rule (b) flagged no row on 090a/b. With T-1229's
  offsets it flags 16 (8 pairs), as the duplicate screen of
  [T-214](pace-following.md) did (8 rows on each tag); on the same
  offset #907 found two shared 31 March dives. Rerun with those offsets: 179 of 947
  eligible codas excluded, development 568 codas in 45 excursions,
  fitted fast weight +0.992, held-out gain −0.0253, interval −0.075 to
  +0.014, dates +0.041, +0.032, −0.070, −0.079, +0.023, −0.299, still
  failed. The held-out codas and clusters do not change. sw119a/b,
  sw091a/b and sw078b/c agree within 60 s; sw106a/b and sw100a/b have
  too few shared codas to check. The recount uses the same `TagOnTime`
  clock, so it repeated the error. The reviewer's separately written
  code gives the same rerun numbers.
- **Whole dates as the resampling unit.** AGENTS.md asks for grouping by
  recording date when dates share recordings, and sw091a/b list 161 of
  the same codas. Resampling the six held-out dates (2,000 draws, seed
  0) gives −0.101 to +0.023, which still includes zero (−0.099 to
  +0.023 with the shared-click clock).

## What was fixed in advance

[Plan](../../experiments/caller-dive-plan.md), committed before this
scorer computed any outcome, but after #876 had printed the return
times that fix most of them (see
[above](#why-this-is-exploratory)). A second commit added clock
clarifications and the development-only run, also before scoring.

- Cue: W02's fast indicator, unchanged. Outcome: no 5 s visit at ≤ 10 m
  within 1,200 s of the fifth click. Caller: the tag wearer (S19A
  `Focal`).
- Rival: logistic on depth, vertical speed (6 to 1 s before the coda),
  pitch, an orientation-corrected horizontal-speed proxy, time since the
  last shallow sample and maximum depth since then. Ridge 1.0,
  standardized, each excursion weighted once. Fitted on development
  codas only.
- Held out: 2015-04-01 (sw091a/b), 2015-04-07, 2015-04-10 (sw100a/b),
  2016-04-12 (sw103a), 2016-05-12 (sw133a), 2016-05-13 (sw134a).
  sw115b gave no eligible codas.
- Funnel over all tags: 947 eligible, 173 dropped for conflicting
  click marks or the same coda credited to two wearers; 574 development
  and 200 held-out codas scored.

An [independent recount](../../experiments/caller_dive_recount.py),
written separately, reproduces the 574 and 200 codas, the gain
−0.02584, all six date gains, 18 clusters and the verdict. It follows
the planned `TagOnTime` clock, so it did not catch the clock error
above.

## Limits

- **These are reused dates, and most outcomes were known.** They were
  scored for F04 and, by the same owner, for W02 in #876, which printed
  span, speed and return time for the first call of each later
  excursion. By the
  [date rules](../../experiments/README.md#which-recordings-count) they
  cannot give an unseen test, so even a pass would have been an
  exploratory, reused-date check.
- Codas within one excursion are not independent; the score averages
  them per excursion and the interval resamples merged clusters. With
  20 excursions the interval is wide.
- The horizontal-speed proxy comes from depth rate and pitch, not flow
  noise. Its fitted weight was near zero.
- S19A wearer credits can be wrong (see the caller checks in
  [W02](../../discoveries/dive.md)).
- Shared descents on paired development tags (106a/b, 119a/b,
  078a/b/c, 090a/b) count as separate excursions in the fit. Clusters
  are merged only for the held-out interval. Consecutive days are not
  linked: the group seen on 31 March (development) may be the one seen
  on 1 April (held out), though the tagged whales differ.
- Development tags with a `dive.py` release flag end at that flag.
  sw078b, sw078c and sw090a have none; like the held-out tags, they end
  60 s after the last sample deeper than 10 m (the #876 rule), a cutoff
  read from the same depth trace as the outcome. Every scored coda
  still had the full 1,205 s of coverage. *(Replaced: "Development tags
  end at the `dive.py` release flags", which three of them do not.)*
- The recount is separately written code but follows the same rule
  (flags, exclusions, windows, clock), so it checks the implementation,
  not the choices.

## Related

#876 (W02 on the later dates, first call per excursion: weakened; it
printed most outcomes used here), #907 (W02 by whale: on the published
31 March offset two trips each of FORK and PINCHY are the same dives,
the double credit the planned clock missed), open #356 and #224 (W02
against descent on development trips) and #1576 (a frozen W02 test for
a data holder on unreleased tags). Now merged: #1590 (surface openings,
inconclusive), #1449 (W02 needs a rule its page does not state; here
the rule is fixed in code), #1572 (reading the caller's present depth
from one coda, not its next dive), #1404 (call endings and the caller's
own dive), #1577 and #1593 (a coda and staying at the surface).
[dive-state](dive-state.md) (F04).

[Replay](../../experiments/README.md#fast-opening-at-every-deep-coda) ·
[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag et al.,
DSWP) · [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al.) ·
@aklto with Claude Code · [#1937](https://github.com/DenisSergeevitch/whales2human/pull/1937).
