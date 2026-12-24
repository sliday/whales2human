# T-229 follow-up · Does gap order distinguish uniform spectral codes?

23 December 2026 · @SeiOkami with OpenAI Codex · Frozen before scoring.

**Question.** Among completed Galápagos codas whose automatic click marks
are all `a` or all `i`, does knowing where the recorded intervals fall
improve discrimination beyond knowing every interval's size? The rival
allows each category its own repertoire of tempos and sets of interval
sizes without an additional association with their order.

**Source and exposure.** Use only Gašper Beguš's [S03 Galápagos catalogue](../../SOURCES.md#s03-galapagos-codas),
[2026 OSF CSV](https://osf.io/download/tgn2u/) `codasp.galapagos.20260423.csv`,
SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
The catalogue covers 23 dates from 15 February to 4 May 2023. Before this
plan we checked the source pin, dates, and gap counts and read prior
results, including overall label totals. All dates are exploratory reuse.
The first 12 through 8 April and subsequent 11 from 9 April were already
used in [T-560](../../theories/failed/prefix-mix.md) and
[T-639](../../theories/current/spectral-step.md). No reserved encounters.
No separate dataset license is apparent. Link the deposit. Publish only
original code and small aggregates.

**Difference from prior work.** [T-229](../../discoveries/s03-misfit-diagnosis.md)
used these same labels in a clan-mixture audit and reported marginal
lengths and opening gaps. T-560 forecast continuation from early marks,
T-639 and [T-886](../../theories/current/sixth-code.md) forecast individual
later marks, and [T-692](../../theories/current/hinge.md) located a switch.
Here no classified string contains a switch. The deciding observation is
whether ordered gaps help separate the two completed-call labels even
when the comparator sees the same sizes and absolute tempo.

**Unit and clock.** One annotated coda at its last marked click, measured
on the relative clock from its first mark, with no clock offset. The
catalogue supplies completed boundaries and labels. Producer, recipient,
sound path, boundary accuracy and category extraction independent of
the timing annotation cannot be verified. The task is retrospective
classification. A recording condition or a particular whale's repertoire
could jointly affect timing and codes.

**Eligibility.** Read UTF-8 with optional BOM and named columns. Require
an eight-digit date parsing as YYYYMMDD within the source range and a
non-empty trimmed `codanum`. Exclude all repeated date–ID keys. Parse
`ICI1`–`ICI25` as decimal seconds, stripping spaces. Require exactly
2–6 consecutive finite positive values starting at ICI1, then empty
or `NA` fields. Exclude all repeats of an identical ordered numeric ICI
vector on the same date before label selection. Retain only a trimmed
lowercase string of length one plus gap count that consists entirely of
`a` or entirely of `i`, agreeing with trimmed `autovbycoda`. Set `a` to 1.
Count exclusions in the stated order. Ignore duration and spectral
summary columns.

**Forecasts.** Leave one entire date out and fit independently for each
exact click count. Require at least 20 training calls across at least
three dates, with at least five per label; otherwise abstain for that
fold and count. For log gaps `x`, calculate mean `m` and residuals
`x-m`. The baseline uses `m`, the sorted residuals, and every product
of two of these base features including squares (index pairs j ≤ k).
The ordered fit adds the residuals in recorded order. Standardize each
column with its training weighted mean and population standard deviation,
using divisor 1 when the latter is below 1e-12. Give each training date
equal total weight and its calls equal shares. Regress the binary label
on these features with an unpenalized intercept. Minimize weighted
squared error plus 0.05 times the sum of squared standardized slopes.
Use the raw fitted scores for ranking. Both models use the same rows.

**Decision.** In each test date and click count with both labels and a
valid fit, rank all opposite-label pairs. Credit 1 when `a` ranks higher,
0 when lower, 0.5 for score differences of magnitude ≤1e-12. Pool pairs
across click counts within each date and give dates equal weight. Primary
gain is mean paired AUC difference, ordered minus sorted. Report totals,
exclusions, abstentions, ties, date results and fixed-score omissions of
every date. Supply private case diagnostics. Bootstrap date gains 10,000
times with replacement (Python `random.Random(229)`, equally many dates
per sample, percentile endpoints at zero-based ranks 249 and 9749 of the
sorted means). This interval reflects date variation within the catalogue.
Support requires at least 10 informative dates and 60 scored calls, gain
≥0.05, lower endpoint >0 and all one-date omissions >0. With sufficient
coverage, upper endpoint <0.05 rules out the planned practical gain for
these models. Otherwise report inconclusive. Report reversing only the
ordered test residuals with the original fits. Separately round gaps to
1 ms (decimal half-even) after eligibility, refit both on the same
cases, and report direction. These diagnostics cannot rescue the primary
decision. The decisive extension needs blind spectral extraction and
independent timing annotation from new, caller-resolved recordings.

**Replay.** Python 3.11.9 and NumPy 1.26.4, one BLAS thread. Planned scorer
and independent checker commands from the checkout:

```sh
python -I -X utf8 experiments/s03-uniform-gap-order/score.py --input /path/to/codasp.galapagos.20260423.csv
python -I -X utf8 experiments/s03-uniform-gap-order/check.py --input /path/to/codasp.galapagos.20260423.csv
```
