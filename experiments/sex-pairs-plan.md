# Does it help to update from same-sex companions only?

@Waland2 with OpenAI Codex · exploratory follow-up to
[T-82](../theories/failed/later-repertoire.md). Related [#27](https://github.com/DenisSergeevitch/whales2human/pull/27)
(age) and [#165](https://github.com/DenisSergeevitch/whales2human/pull/165)
(companion coverage). Codex reviewed the literature, chose the question
and will implement, challenge and independently recount the forecasts.

At the end of day d, predict the **fraction of B's attributed codas with
exactly five clicks on B's next recorded date**. Expect B to follow changes
in that fraction among same-sex companions A more than among other companions.
One possible explanation is closer coordination within sex. A strong rival is
life stage. Another is that any reduction of the weight on A helps when B
already has a stable repertoire. This is a forecast about later vocal behavior.
There is no clock to order calls within a day, evidence of hearing, known
distance, movement history or way to detect a response already underway.
Shared activity or sampling could persist across days.

## What I have seen

Prior results including T-82 first-gap scores and examples, #27 repertoire
summaries and #165, sex and age sources, tag inventories, file headers,
missing clocks and co-recorded IDs by date. I have not computed the five-click
forecasts or their outcomes. The tagged Dominica sample in
[Tønnesen et al., Table 1](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf#page=5)
has only one explicitly male wearer, a juvenile. Use historical observations
with several males instead. No new encounters or unused holdout claimed.

## Population and comparisons

- Use the [T-82 inputs](README.md#later-repertoire), pins, historical keys
  1–4930 and cleaning (remove both exact same-day cross-ID copies with ≥4
  clicks). Use units F and U for which I can trace sex and broad life stage
  for the following IDs. Require a single attributed individual. No inference
  from sound or names. Exclude every other code, including pooled IDs.
- [Gero 2012](https://dal.scholaris.ca/handle/10222/15852), unit accounts
  and chapters 3 and 5, [Gero et al. 2013](https://doi.org/10.1098/rspb.2013.1113)
  Fig. 1 and [Konrad 2017](https://dal.scholaris.ca/handle/10222/73515)
  §3.4 and Table 4.5. F adult females 5130, 5560, 5561, 5563, 5722,
  young males 5703, 5727. U adult females 5151, 5562, young female
  6058 and young male 6035. Keep juvenile and calf together across years.
  This coarse coding can miss maturation.
- One forecast per B and d with ≥1 other listed whale sharing unit,
  day and recording name. Score only with a later attributed day. Never
  code missing annotation as silence. Keep all recipients of a target day
  together. Rolling histories, only earlier days for priors. Develop on
  targets through 2007, evaluate the unchanged rule once on targets from
  2008 onward. Show cross-boundary cases. These recordings were used in T-82.
- Follow T-82 with the five-click indicator. Write U(p,k,S) =
  (kp + number of fives in S)/(k + size of S). P = U(B's earlier rate
  smoothed with two calls at .5, 4, B today). For each A let Q be
  U(other unit members' earlier rate excluding B smoothed with two calls
  at .5, 5, A's earlier calls), R = U(Q,5,A today in recordings shared with B).
  Forecast .75 P + .25 mean across companions of R for same sex and Q
  otherwise. Keep the denominator and all companion histories fixed.
- Compare with **all R** (primary), all Q (no new A sound), P alone,
  halfway between all R and all Q, switched gate (other sex only) and
  the same rule by life stage. Count where age and sex can actually give
  different forecasts. On days with both companion sexes also compare
  .75 P + .25 mean R from each sex group separately, same B and day.

## Decision and attempts to break it

Score squared error on fractions, mean within target date then equal dates.
Saving = comparison error minus same-sex error. Require ≥10 targets
on ≥5 dates per era and ≥3 dates each where the sex rule can change
the all-R forecast (opposite-sex companion). Below this, inconclusive.
With support, nonpositive saving versus all R or all Q in either era
retires this fixed rule. A candidate needs ≥.002 saved versus both in
both eras (T-82 scale), improvement over P, halfway, switched and stage,
positive savings after deleting each target date or recipient in turn
from evaluation, and upper tail ≤.05 versus all R in both eras under
all reallocations of male labels within units preserving counts. Otherwise
inconclusive. Relabel whole whales, keeping all calls and dates fixed.
This is a specificity check, not random assignment or a causal test.
Report how many reallocations remain within stage too. Check ≤30-day
lags and remove near copies (all gaps within 2 ms) without retuning.

Run `python experiments/sex_pairs.py "$D" --details` in the T-82 environment.
Print eligibility, missing follow-up, group counts, scores and each
forecast with its target count and errors. Independently rebuild key scores
from the workbook. No extra cutoffs after scoring. A stronger test needs
timed calls from age-matched males and females with known recipients.

## After development, before later scores

[Scorer](https://github.com/Waland2/whales2human/commit/827bab1b277c8d3fc5e42da1af262452e1f0ac52)
with `--early-only` gave .06670986 versus .06727841 all and .07042672
prior (21 targets, 12 dates). Removing 18 February flipped the all comparison.
Neither improved forecast on that date used a new same-sex call.

Keep every decision above. To distinguish following a same-sex companion
from ignoring all new information, break out savings by which companions
are present, against both all and prior. Delete each issue date too.
Bound a potential objection to the hard exclusion by computing the best
possible saving over all convex mixtures of all and sex, separately by
era. Minimize the weighted quadratic even allowing knowledge of outcomes.
This is an optimistic bound on that family, never a fitted forecast.
Show results within unit. No additional data or changes to thresholds.
