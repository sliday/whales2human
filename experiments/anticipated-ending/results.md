# H09 · How much of a coda is left after three clicks?

21 December 2026 · Dominica sperm whales · Exploratory, all dates previously examined

**A caller's first two gaps helped predict its own ending on 13 of 14 dates.**
Adding that estimate to the other whale's timing model increased error in
both panels. The second test failed. It remains unknown whether the other
whale anticipates an ending or uses that information to decide whether to reply.

[Plan](plan.md) `47d4380` · [First analysis](ending.py)
`5b12d99` · [Post hoc plan](checks.md) `1aca281` ·
[Independent calculation](check_ending.py) `4637177` ·
[Replay guide](README.md#repeat-it)

## Two separate predictions

A denotes a non-wearer role within a recording segment. B is the whale
wearing the recorder. At the third recorded click of A, estimate the time
remaining until its last annotated click. For the subset with a qualifying
next B onset, separately forecast the delay from that same third click to
B's onset. An overlap is possible. The annotation time at one recorder
does not identify when B heard A or who was addressing whom.

| Target and score | Panel | Cases / segments | Baseline | With opening estimate | Error reduction | Dates improved |
|---|---|---:|---:|---:|---:|---:|
| A · CRPS in seconds | Development | 1,385 / 72 | 0.078031 | 0.061628 | 21.02% | 7/7 |
| A · CRPS in seconds | Later | 353 / 43 | 0.088699 | 0.072129 | 18.68% | 6/7 |
| B · Mean squared log error | Development | 142 / 30 | 0.806340 | 0.817119 | −1.337% | 3/7 |
| B · Mean squared log error | Later | 41 / 18 | 0.820711 | 0.820827 | −0.014% | 4/7 |

Every score averages calls within each date and then dates equally.
Reduction is 100 × (1 − full / baseline). Lower scores are better.
The continuous ranked probability score (CRPS) measures the whole predicted
distribution by integrating squared error of its cumulative probabilities.
Its improvement is different from a percentage reduction in seconds of
absolute timing error.

- A's mean absolute error using the distribution means fell from 114.6 to
  94.2 ms in development and 132.2 to 116.6 ms later.
- B's mean absolute errors in seconds for pace alone, baseline and augmented
  forecasts were 1.152, 1.228, 1.229 in development and 1.162, 1.064, 1.065
  later. Pace alone scored 0.798563 and 0.854140 in squared log error.
- Even on exactly the 142 and 41 trials used for B, predicting A's own
  remaining duration improved CRPS by 28.54% and 8.59%. A usable cue
  was available in the recordings. That does not establish that B used it.

The plan required at least 2% improvement in both panels, a majority of date
wins and positive gains after refitting, with additional tests for B.
Both stages had adequate numbers under the plan. A met its exploratory
rule. B failed the primary comparison on both panels. The later difference
for B is practically zero. These data cannot exclude smaller effects,
different representations or effects on the probability of responding.

## Sample and information available at prediction time

The [input sources](../second-gap-surprise/README.md#repeat-it) and the [H02 case rules](../second-gap-surprise/plan.md)
define S19A and the S01 cross-check. The caller sample does not require
a B return. The following exclusions are sequential.

| Selection | Development | Later |
|---|---:|---:|
| S19A non-wearer calls on selected tags | 1,507 | 381 |
| Remove missing or out-of-range first two gaps | 12 | 4 |
| Remove overlapping marks within the 2 ms tolerance | 65 | 23 |
| Remove possible echoes | 2 | 0 |
| Remove missing declared tail gaps | 10 | 1 |
| Remove calls too close to a possible tag release | 33 | 0 |
| **Eligible A** | **1,385** | **353** |
| H02 B cases before applying the A screen | 145 | 41 |
| Remove cases missing an eligible A | 3 | 0 |
| Remove additional B release flags | 0 | 0 |
| **Eligible B** | **142** | **41** |

A's time target is capped at five seconds. Exactly 32 and 7 codas ended at
click three, none hit the cap, and 170 and 86 had no eligible previous call.
The release screen requires click three plus five seconds strictly before
the possible release time minus 30 seconds. See [flag sources](tempo-plan.md).
Missing flags leave release status uncertain. Complete annotations are
required retrospectively for scoring. The actual tail and total click count
are never forecast inputs. For B, condition on a qualifying first start in
(0.10, 5] seconds under H02's filters. No inference about unrecorded returns.

### Forecast recipe

1. **A history H.** Use up to five most recent eligible calls with the same
   local role and recording segment, each third click more than five seconds
   before A's onset. Each contributes unit weight. Give the entire training
   tail distribution weight two. Normalize. With no history use that
   training distribution.
2. **A opening N.** Take the empirical distribution of tails for the 32
   nearest training openings in the two natural-log gaps. Rank by squared
   Euclidean distance rounded to 12 decimal places, then source row.
   The full distribution F is an equal mixture of H and N.
3. **B timing.** Use [H02 ridge](../second-gap-surprise/surprise.py) with penalty
   10, training-only scaling, unpenalized intercept and predictions clipped
   to 0.1–5 seconds after exponentiation. The base includes B's recent pace
   and activity, A's two log gaps, absolute log ratio, span, local activity
   and history depth, plus the mean of H. Add only the mean of N. Together
   the two means determine the mean of F. This tests the incremental value
   of a learned summary of already available cues.
4. **Splits.** For development, exclude the scored date and any matching
   known tag wearer. For later dates use development only, again excluding
   the same known wearer. Repeat the exclusion inside each training fold
   when generating B's training features. The repeated-wearer groups are
   078a/085a, 114b/133a and 091a/097a. Unknown wearer codes cannot be
   linked. Training fits use individual rows. Scoring weights dates equally.

## Where the result changes

Each cell shows baseline → augmented loss. The first seven dates form
development. The last seven are the later panel. Some dates contain very
few B trials, including just one on 133a.

| Tag | A calls | A CRPS (s) | B returns | B squared log error |
|---|---:|---:|---:|---:|
| 106a | 20 | 0.20058 → 0.12788 | 2 | 0.63647 → 0.64122 |
| 114b | 22 | 0.02053 → 0.01821 | 4 | 0.10559 → 0.10557 |
| 119a | 36 | 0.02795 → 0.02781 | 3 | 0.51867 → 0.51843 |
| 061b | 806 | 0.06095 → 0.05272 | 90 | 0.97197 → 0.95479 |
| 078a | 104 | 0.10808 → 0.09193 | 13 | 1.02178 → 1.07850 |
| 085a | 218 | 0.07069 → 0.06064 | 23 | 1.12913 → 1.15116 |
| 090a | 179 | 0.05742 → 0.05222 | 7 | 1.26076 → 1.27017 |
| 091a | 59 | 0.11526 → 0.08414 | 19 | 0.97452 → 0.97416 |
| 097a | 26 | 0.04097 → 0.02897 | 4 | 0.36846 → 0.36608 |
| 100b | 109 | 0.04957 → 0.04676 | 7 | 0.65051 → 0.64942 |
| 103a | 83 | 0.19751 → 0.20426 | 3 | 0.67383 → 0.67300 |
| 115b | 35 | 0.05294 → 0.03410 | 3 | 0.31932 → 0.32188 |
| 133a | 18 | 0.04008 → 0.03134 | 1 | 1.95331 → 1.95468 |
| 134a | 23 | 0.12457 → 0.07534 | 4 | 0.80503 → 0.80657 |

Dropping one date from the scored means without refitting leaves A's absolute
gain between 0.00702 and 0.01911 s in development and 0.01113 and 0.02046 s
later. B's ranges are −0.01544 to −0.00312 and −0.000532 to +0.000291 in
squared log units. These are sensitivity ranges. They do not measure
sampling uncertainty.

### Planned challenges

Cells give number of cases and percent reduction. The controls compare
the real N mean with a substituted value on identical rows, holding fits fixed.

| Comparison | Development | Later |
|---|---:|---:|
| A after removing 061b and refitting | 579 / +15.66% | 353 / +12.15% |
| B after removing 061b and refitting | 52 / −2.00% | 41 / +8.13% |
| B against every nonzero rotation within segment, bout and role | 115 / −0.627% | 33 / +0.165% |
| B against a span-matched call from a different segment and bout on the tag | 135 / −0.187% | 37 / +0.023% |
| B delay above 300 ms | 126 / −2.887% | 35 / −0.063% |
| B with S01 agreement | 140 / −1.337% | 37 / −0.009% |
| B with complete prior calls ending before A | 134 / −1.924% | 39 / −0.022% |

061b supplied 90 of 142 development returns. Omitting it changed the
coefficient on mean(N) from +0.022 to −0.778 log seconds per second.
The apparent later benefit in that refit coincides with a reversal of the
predicted direction. Rotations use only groups with varying estimates.
Matched substitutes use the nearest span within a factor of 1.20, with
source-row tie breaking and reuse allowed. Both controls exceeded ten
trials per panel. Neither gave a consistent advantage for the real cue.

### Post hoc caller checks

After seeing the primary results, we recorded [these checks](checks.md).
Each comparison keeps the original F. Positive means F improved CRPS.

| Comparator or restriction | Development | Later |
|---|---:|---:|
| Mix H equally with pooled training tails | 1,385 / +20.89% | 353 / +32.50% |
| Mix H equally with 32 neighbors by total opening span only | 1,385 / +4.48% | 353 / +4.10% |
| Original H, require local past calls | 1,215 / +22.33% | 267 / +14.40% |
| Original H, restrict to a positive tail | 1,353 / +21.43% | 346 / +18.49% |

Total opening duration captured much of the gain. Keeping the two gaps
separate still improved over span alone on 7/7 and 6/7 dates. This
comparison motivates a separate test on unseen recordings with a fixed
span baseline. The positive-tail check uses future information. No B model
was selected or changed using these checks.

## Reproduction and concrete failures

Run the commands in the [README](README.md#repeat-it) with the pinned inputs.
The [audit](check_ending.py) rebuilds the caller sample from
S19A and B from the checked H02 case list. It reconstructs histories,
neighbors, substitutions and refits. It calculates CRPS using expected
absolute distances and fits ridge by coordinate descent. Maximum observed
disagreement on the original run was 2.70 × 10⁻¹⁰ or less. The [synthetic
tests](test_ending.py) recovered 75.00% A and 86.99% B error
reductions with planted timing structure. The sham B gain was 0.20%.

To inspect the worst added losses, find these S19A source row numbers
(header is row 1) in the private `ending-openings.csv` and `ending-returns.csv`.

| Panel and target | Source rows | Observed seconds | Baseline → full seconds |
|---|---|---:|---:|
| Development A · 090a | 2168 | 1.025499 | 0.707866 → 0.398670 |
| Later A · 103a | 3098 | 1.035855 | 0.708058 → 0.577022 |
| Development B · 085a | 1732 → 1733 | 1.733984 | 0.757181 → 0.461641 |
| Later B · 091a | 2606 → 2607 | 0.256209 | 0.530816 → 0.534786 |

The A examples show the distribution means. Misses are ranked by the
increase in the primary loss. Repeating this calculation on the same
recordings verifies the computation. A biological replication would need
new, independently localized encounters and a separate endpoint for
whether a return occurs.
