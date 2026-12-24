# T02 · Do changes between openings forecast the next voice?

23 December 2026 · @danissimov with OpenAI Codex · Exploratory plan before scoring

At a non-wearer's fourth click, predict whether the next marked start
belongs to the tag wearer. If a sequence becomes less predictable across
codas, the wearer may be more likely to enter. The main rival is ordinary
turn timing coupled with the current call's own changing tempo.

[Order of two past calls](../../theories/failed/context.md) (#92) and
[opening repeats](https://github.com/DenisSergeevitch/whales2human/pull/1498)
share Dominica dates with this test. [Run boundaries](https://github.com/DenisSergeevitch/whales2human/pull/1749)
also used S19A. Here the distinguishing observation is that learned transition
probabilities across three openings improve the **next role** forecast
beyond both raw ordered tempos and a comparable transition score inside
the current call. Reversing the previous two tokens should remove that
advantage. This is a new prediction on spent dates. A prior local test
of a binary within-call drop failed on development, with only two later
flags. Prior timing and role outcomes and feasibility counts are known.
This comparison uses continuous scores at both levels, with no search
over cutoffs. The contrast is motivated by the relative transition drop
in [Arnon et al. (2025)](https://doi.org/10.1126/science.adq7055).
No humpback observations enter this analysis.

## Inputs and dates

Use only the [S19A table](https://github.com/DenisSergeevitch/whales2human/blob/747c6fda05e9fd034a701fa10942273c5bd84e1b/SOURCES.md#s19a-retagged-deployment)
by Assayag, Gero, Paradise and Diamant (2026), fieldwork by the Dominica
Sperm Whale Project. SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
No reserved recordings. One primary tag per calendar date. All segments on
that tag stay together. S01 and S06 overlap these encounters and add no
cases. Other tags that day enter disputed-credit screening only.

| Panel | Year | Month-day and primary tag | Other views |
|---|---|---|---|
| Development | 2014 | 04-16 106a, 04-24 114b, 04-29 119a | 106b, 114a, 119b |
| Development | 2015 | 03-02 061b, 03-19 078a, 03-26 085a, 03-31 090a | 078b/c, 090b |
| Later | 2015 | 04-01 091a, 04-07 097a, 04-10 100b | 091b, 100a |
| Later | 2016 | 04-12 103a, 04-24 115b, 05-12 133a, 05-13 134a | 133b |

Use scalar TsTo and ICI1 onward in seconds, decimal rounding to the nearest
microsecond, ties to even. Stop at nClicks minus one gaps or the first
missing or nonpositive gap. Accumulate from onset. Use Whale 1 for B and
Whale >1 for a local non-wearer A. Check Focal and nonzero IDN against B.
Omit the unassigned blank-Focal 133b rows. No acoustic identity claim.
Flag both B calls on different tags of the same date if their reconstructed
gap vectors have the same positive length and differ by at most 2 ms at
every position. This is retrospective quality control only.

## One opportunity per A

Within exact REC, order starts by onset then source row (header row 1).
No joining segments. Include every non-wearer A with three available gaps
each in [15,600] ms. Issue at its fourth click t. Use this same time for
all models. No final click or whole-call type as a cue.

1. Require t + 5 s strictly before the [possible release](https://github.com/DenisSergeevitch/whales2human/blob/747c6fda05e9fd034a701fa10942273c5bd84e1b/experiments/dive.py)
   minus 30 s if known. Flag times in tag seconds are 061b 26830, 078a
   35600, 085a 34260, 106a 30655, 114b 23390 and 119a 33470. Attachment
   elsewhere is uncertain.
2. Reject another start or any B mark from A's onset through t inclusive,
   or another row's click through t within 2 ms of any of A's four clicks.
   Reject an earlier start up to 1 s before A whose third click is known
   by t and both first gaps match A within 2 ms each (possible echo).
3. Use the last two preceding starts P,Q of any roles. Require both
   unique, each adjacent onset separation P→Q, Q→A at most 10 s, both
   first two gaps in [15,600] ms, third clicks strictly before A starts.
   Require a unique most recent B start in [A onset − 10 s, A onset).
   Reject disputed P, Q or most recent B. No substituting earlier rows.
4. Save the issue **before** target filtering. Take the very first start
   after t, conditional on a unique one in (0.10,5] seconds after t.
   Exclude missing or late, early, tied or disputed first starts, in that
   order, without replacement. Score 1 for B, 0 for any other role.
   A missing mark never implies silence. Record losses by reason and date.

## Two parallel transition scores

Define eight bins with lower edges 0, 50, 80, 110, 150, 200, 270 and
370 ms. W uses A's first three individual gaps. C uses the arithmetic
mean of the first two gaps of each of P, Q and A, in that order. Bin the
exact means. C describes opening tempo across roles, a proxy for coda
type. It does not require waiting for a boundary after click four.

For each level separately, pool the two transitions per eligible training
issue, including those without a target. For bins x,y,z use
p(j|i) = (count(i,j) + 0.5)/(count(i) + 4), where count(i) counts
outgoing transitions. Score log2[p(y|x)/p(z|y)]. A larger value means a
larger drop in predictability. For the reversed C control use Q,P,A with
the same table. Do not reverse times, roles or other model inputs.

Fit linear ridge to 0/1 targets. Center and divide features by training
population SD (one if zero), unpenalized intercept, sum of squared errors
plus 10 times the sum of squared standardized slopes. Clip predictions
to [0,1]. Each training case has equal weight. Compare training prevalence,
a raw model, raw + W, raw + C and raw + W + C.

Raw features are natural logs of seconds since the last B start at t,
P→Q and Q→A onset spacings, P and Q mean opening gaps and A's three gaps,
plus A's three-gap span in seconds, indicators for P and Q being B, and
counts of B and non-B starts in the preceding 10 s before A, left inclusive.
The primary comparison adds C to raw + W. Also compare raw + C to raw + W.

Hold out each development date and every other date sharing its known
wearer. Later fits use development only, again excluding shared wearers.
Known pairs are 078a/085a, 114b/133a and 091a/097a. 103a ID 9999 is unknown.
Within each fit, build each training row's transition scores using the same
exclusions inside that training set. For the scored date estimate tables
on the entire outer training set. Never train on later labels or openings.

## Challenges and decision

Compute Brier loss per case, then mean per date, then equal date means
per panel. Gain = 100 × (1 − full loss / comparator loss). Report date
counts, wins, range of absolute mean gains after dropping one scored date
without refitting, and largest loss increases with source rows. Separately
refit everything without the development date contributing the most scored
cases (lexicographically first on ties). Check fixed predictions for delays
above 300 ms. Hold the full model fixed and replace C alone with reversed
C on cases where it changes, and separately with every nonzero circular
shift within REC and A role on groups with varying C. Average shift losses
per case. Give true and control losses on identical subsets.

Require each panel to have ≥30 cases, ≥3 dates and ≥5 cases of each
outcome. On adequate support, a nonpositive primary gain in either panel
or nonpositive C coefficient in the full development fit fails the rule.
For exploratory support require positive coefficient, ≥2% primary gain,
wins on most dates, lower error than prevalence and raw alone, raw + C
beating raw + W, positive primary gains after refitting and at >300 ms,
and real C beating both controls with ≥10 comparable cases each, in both
panels. Other outcomes are inconclusive. No claim about perception,
actual reaction time, physical propagation or causal direction.

Replay with `python3 -I -B experiments/prefix-transitions/forecast.py PATH_TO_S19A`.
Independently recount the selection, fit and primary losses. Keep private
case files and original inputs outside Git.
