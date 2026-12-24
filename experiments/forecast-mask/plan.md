# Does the forecast follow the clicks or the exclusions?

@karasunokami with OpenAI Codex, 24 December 2026. Exploratory measurement audit.
Reviewed the source ledger, log, theory indexes, 521 open PRs through #2565 and the
48 comments on [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No reservation or new recordings. No proxy for an animal hearing a sound.

**Closest result.** [T-2458](https://github.com/DenisSergeevitch/whales2human/pull/2458)
shares all eight S429C dates below with this test and
[T-2446](https://github.com/DenisSergeevitch/whales2human/pull/2446) — if the
*same fitted pair of forecasts* loses its advantage when only the excluded clicks
are restored to B's future, the advantage depends on how we measure B.

The published simultaneous control, the forward gains of +1.883% with joined
intervals and −0.088% after **refitting** for intact B, the clock checks and
the coverage counts were known. I have not calculated the fixed predictions
or the new contrasts. T-2458 also froze B and varied A's measurement. Here
we freeze both predictions, including their training labels, and intervene
only on the outcome used to judge them.

## One reused sample

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
Tiago A. Marques's [supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd)
and the original DTAG collectors and annotators, including Shane Gero and
the Dominica Sperm Whale Project, the Azores and Norwegian 3S teams.
Original clall.txt from Related Files, 417146705 bytes, SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
No separate licence found. Analyse locally, publish only derived scores.
Follow [T-2458's reconstruction](https://github.com/Shalimov04/whales2human/blob/e32a06f1eeda082ff5d4e96d6c28ef14b31ae43f/experiments/paired_deletions.py)
of [T-429's clocks](../next_click.py) including the [March break](../../theories/failed/pace-transfer.md#march-clock-correction).
Read sss and z as doubles. Take the first z per unique tag and sss (NA stays missing),
sort by sss. On 078c use only sss below 16346.25 as right tag, above it as left.
Add the listed seconds to right tag sss. Both directions per row.

| Held-out date | Left | Right | Add (s) |
| --- | --- | --- | ---: |
| 2014-04-29 | sw14_119a | sw14_119b | 1870.17 |
| 2015-03-02 | sw15_061b | sw15_061c | 3833.84 |
| 2015-03-19 | sw15_078a | sw15_078b | 1224.22 |
| 2015-03-19 | sw15_078a | sw15_078c | 2466.84 |
| 2015-03-19 | sw15_078c | sw15_078d | 586.55 |
| 2015-03-31 | sw15_090a | sw15_090b | 1449.72 |
| 2015-04-01 | sw15_091a | sw15_091b | 2011.47 |
| 2018-05-20 | sw18_140a | sw18_140b | 2093.46 |
| 2019-08-29 | sw19_241a | sw19_241b | 4230.11 |
| 2021-08-03 | sw21_215a | sw21_215b | 13570.05 |

Hold each date out once, train on all other dates. All views on one date
stay together, including same-day reuses of a tag. No other archive enters,
including overlapping S01/S06/S19A and S160W. No partial dates. Repeated
individuals and shared recording conditions may couple dates.

## Freeze the opportunities

- A and B are lists on two tags. Exclude from each list every mark within
  0.15 s inclusive of any mark on the other original aligned list. This
  screen can remove independent clicks and miss copies. With fewer than
  ten survivors on either tag skip the pair. Start at the later first
  survivor, keep the integer number of full 30 s bins up to the earlier
  last survivor. No padding. Pair consecutive bins (every step). All bins
  are left closed, right open. This is retrospective coverage selection.
- Use the entire first bin for history. For boundary t release at t+0.15 s.
  Rebuild history masks using only marks through release, including the
  cutoff. Check equality with full masks and with a hypothetical other mark
  exactly at release. Evaluate B in [t+0.15, t+30). Target screens may
  use the original other series even outside the bin. Never use them to fit
  that date's forecasts. Keep all exclusions by stage. Missing data are
  never quiet.
- In each of both histories and both shortened futures require all three
  measurements. **Joined** uses surviving marks and their consecutive gaps,
  **adjacent** uses the same marks but only gaps consecutive in the original,
  **intact** uses all original marks and consecutive gaps. Each needs at least
  eight marks, all their depths finite, at least six gaps of 0.25 to 2.5 s
  inclusive. For those gaps use the natural log and linearly interpolated
  quartiles at (n−1)q. Irregularity is Q3−Q1. Thus eligibility depends on
  future A as well as B. This precisely targets the reported conditional
  score. It cannot establish prospective availability or unbiased sampling.
- Fit B alone from its joined past irregularity, median log gap, median depth
  over retained marks, and last minus first depth divided by their time
  difference. Add **only** A's joined past irregularity for the second fit.
  Both predict B's future joined irregularity. Ridge with unit penalty on
  slopes, intercept unpenalized. Centre features on training means, divide
  by training population SD (use 1 if ≤1e−12). Weight training rows equally.
  Score squared errors by averaging within date, then equally across dates.
  Expect 5,000 rows and +1.883% relative reduction within 0.005 percentage
  points. Stop and resolve any mismatch before interpreting.

## Distinguish the explanations

Let p be B's forecast, q the forecast adding A. Freeze **both** fitted values.
Score each against J (joined), C (adjacent) and I (intact) on the same future B.
For any y let G(y) be the date-balanced mean of (y−p)² − (y−q)².
Use one common denominator, the original date-balanced mean (J−p)², to
report gains in percentage points. By subtraction,

    G(J) = G(I) + mean[2(q−p)(C−I)] + mean[2(q−p)(J−C)].

The middle term measures dropping intervals touching flagged marks. The last
measures adding intervals spanning them. These are signed changes in forecast
advantage, not proportions of biological signal. Check the identity directly.
Holding both forecasts fixed deliberately tests transport across measurements.
These forecasts were optimized for J. Neither C nor I is ground truth.

**Prediction.** More than half of the positive advantage depends on the
screen's change to the target. Require G(J)>0 and G(J)−G(I)>G(J)/2 overall
and after omitting each date in turn and completely refitting. Half means a
majority of the gain, chosen to distinguish dependence from a small change.
If the full score violates either inequality the prediction fails. If only
an omission fails call it unstable. If replay fails or a date has no
observations abstain. Report individual dates, the range after omissions,
the number of wins, losses and ties, and the largest change in either direction
with tag pair and zero-based history bin. No random sample of whales or
independence of bins assumed.

**Try to break it.** Report three challenges regardless of the primary result.

1. A level shift alone could penalize the forecast for J. Within each held-out
   date subtract each target's own mean and add back J's mean, leaving p and q
   unchanged. Repeat the inequalities with those descriptive scores. This uses
   outcomes solely for decomposition and is never a usable forecast.
2. Keep future B's marks and circularly shift the keep flags forward by
   floor(n/2) positions among its n original marks in the shortened bin.
   Join and measure as above. Use only rows where this rotated target R is
   also measurable. Keep the original predictions, compare G(J), G(I) and
   G(R) on this subset with its own J denominator. Report row losses. A gain
   on R at least halfway from G(I) to G(J) when G(J)>G(I) would show that
   much survives displacing the deletions. This preserves the number and
   circular runs of exclusions. It is a diagnostic, not a permutation test.
3. Change every right offset by −2 s and then +2 s as in T-2458. Rebuild
   grids, masks, eligibility and both fits. Report gains, counts and the
   primary inequalities. These are perturbations, not bounds on clock error.

No raw sound here to verify direct paths, propagation, echoes, source
identity, tag attachment, filtering delay or onset. Earlier irregularity,
depth and speed partly capture an ongoing hunt, not prey or dive phase in
full. This can settle an arithmetic question about the forecast. Even if
the gain survived, testing a response would need independently assigned
clicks on new synchronized encounters and an outcome measured without A.

## Verification

Run `python3 -I experiments/forecast-mask/audit.py "$D/clall.txt"` from
the repository root with NumPy. Independently reconstruct the main contrasts
from the same timestamps. Retain failed checks and any change to this plan.

### 24 December 2026, before scoring — scale check

Astra 6.3 Max's statistical review pointed out that even a positive affine
rescaling of the same information can change the absolute gain after centring.
Keep the primary test. Also recalculate the centred challenge after multiplying
each date's centred C and I by that date's population SD of J divided by the
target's own population SD, then adding back J's mean. Abstain on this check
if any required SD is zero. Use the same p and q and repeat all date omissions.
If this reverses the result, report that the original dependence did not
survive matching scale. Either way, draw no conclusion about the fraction
of predictive information or the identity of a listener.

### 24 December 2026, after scoring — does B alone supply follow-up?

The fixed-forecast score was +1.883 points on J and −1.208 on I. The
preplanned scale check preserved the majority result. This does not tell
us whether training directly for I might help when we stop conditioning
on future A. T-2458 already reported the refit on the 5,000 selected cases.

Additional exploratory check, no new dates or confirmatory claim. Keep
the nominal retrospective grid and all 6,218 histories satisfying the
original past rules. Require only the intact measurement of B in the
shortened future bin (eight marks, all depths finite, six qualifying gaps
as above). No future A requirement inside the grid. Refit both models
for intact B with unchanged joined histories, folds and training rules.
Report the relative gain on this target's own B-only MSE, dates, wins,
losses, missing B and whole-date omission range. As a calibration check,
also do this on the original 5,000. A positive gain overall and under
every omission in the broader set would support a stable improvement in
this archive. Otherwise report the instability or loss. This cannot undo
the grid's selection on the last surviving marks or establish who clicked.

### 24 December 2026, after both scores — possible shared encounter

The intact refit gave −0.103% on 6,126 rows. A refresh found concurrent
[#2569](https://github.com/DenisSergeevitch/whales2human/pull/2569),
opened seconds after this draft. It shares all eight dates but tests transfer
to omitted cases using intact histories. Our primary contrast uses joined
histories, fixed predictions and alternate targets on identical rows.
Our supplementary check refits across the broader sample within the old grid.
Do not count either as independent support for the other.

Following the link in that plan to [T-1804](../social-brake-plan.md),
treat 31 March and 1 April 2015 as potentially one encounter. Keep the
published eight-way replay. As a conservative check at nominal offsets,
pool the two dates into one of seven groups for all training, weighting,
scale matching and exclusions. Rerun the same comparisons, leaving one
whole group out at a time. Report any change in the conclusions.

## Decision record

- [1c59b9c](https://github.com/karasunokami/whales2human/commit/1c59b9c533a30ff45ecc7e5ccb05e63676bf6f52)
  and [1648c59](https://github.com/karasunokami/whales2human/commit/1648c594c9628ff82abc425d930ac6ceca0cd118)
  preceded scoring. [First scorer](https://github.com/karasunokami/whales2human/commit/6bef64b37)
  reproduced +1.883 points. Restoring clicks gave −1.208, scale matching −0.075.
- [Wider refit](https://github.com/karasunokami/whales2human/commit/ddd0bb4ece1ff8b2a6688a9cdfb68d35ce30b35a)
  lost 0.103%. The [possible shared encounter](https://github.com/karasunokami/whales2human/commit/5299347ae)
  check gave +2.004 joined, −1.398 intact, wider refit −0.101%. While
  separating the reporting routine, its first run stopped on an undefined
  group list. Restoring that local list reproduced the earlier scores.
- Codex implemented the test. A separate Codex agent reconstructed the
  counts, fits and challenges independently from this plan and the same
  source file. The [compact checker](check.py) retains the main contrasts.
  Astra 6.3 Max checked the design and interpretation. No human verification
  or replication on new dates claimed. [Result and limitations](../../theories/failed/forecast-mask.md).
