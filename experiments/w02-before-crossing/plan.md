# W02 · Can an opening forecast the caller leaving the top 10 m?

22 December 2026 · @SeiOkami · Codex · exploratory on spent Dominica deployments.

[W02](../../discoveries/dive.md) forecasts a long stay from an opening recorded after the wearer passed 10 m. Earlier motion does at least as well. Does a fast opening predict a shallow exit in the next minute, while the same tagged caller has yet to cross? The rival is that the whale is moving toward departure when its usual surface interval has run its course. Compare the same calls with and without prior dive-cycle information, then add opening tempo. A gain over movement that disappears after including the cycle favors the rival. [T01's one-minute test](../../theories/current/one-minute-departure.md) forecasts a recipient. #1590 times wearer fast openings to 30 m on #514 anchors, #1577 studies surface persistence, and #1487 concerns sparse call coverage. Here forecasts start from wearer calls with pressure-confirmed prior deep dives, compare cycle information on the same opportunities, and require no inference from unmarked sound. Possible recipients are nearby whales whose hearing and behavior are unobserved.

## Scope and versions

Use Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure and pitch (CC BY 4.0), and Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) annotations of DSWP recordings (link only, separate dataset terms unclear). Check S19A revision aab40e2 SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856 and these S06 files against [existing hashes](../inputs.sha256).

| Date | Tag | S06 v2 file |
| --- | --- | --- |
| 2014-04-16 | sw106a | sw14_106aprh10.mat |
| 2014-04-24 | sw114b | sw14_114bprh10.mat |
| 2014-04-29 | sw119b | sw14_119bprh10.mat |
| 2015-03-02 | sw061b | sw15_061bprh10.mat |
| 2015-03-19 | sw078a | sw15_078aprh10.mat |
| 2015-03-26 | sw085a | sw15_085aprh10.mat |
| 2015-03-31 | sw090b | sw15_090bprh10.mat |
| 2015-04-07 | sw097a | sw15_097aprh10.mat |
| 2015-04-10 | sw100b | sw15_100bprh10.mat |
| 2016-04-12 | sw103a | sw16_103aprh10.mat |
| 2016-04-24 | sw115b | sw16_115bprh10.mat |

One available tag per date, mapped by Tag using this table. The first seven dates overlap W02, 097a/100b/115b overlap F04 and 103a overlaps earlier S19A/S06 movement work. Keep all views from a date together. Repeated whales and social groups can link dates. Omit 134a because of known pressure spikes after likely release. Published results, file schemas and tag dates were inspected before this plan. Every fold reuses spent dates.

## Clock, opportunities and depth

- A candidate on a listed Tag needs S19A Focal numerically equal to 1, integer nClicks ≥5, finite nonnegative TsTo, and finite strictly positive ICI1 through ICI4. Forecast at TsTo plus those four intervals on the local file clock. Use decimal arithmetic for the span and pressure index floor(10 × file seconds). Fast means span strictly below 0.500 s. Ties in forecast time go to the earliest CSV record, header numbered 1.
- Use [W02's pressure filter and release buffer](../dive.py). Require S06 fs=10 and one-dimensional p and pitch of equal length. Filtered depth at index i ≥4 is the median of p[i−4:i+1]. A nonfinite input invalidates that window. Truncate both series before index 10 × (release time − 30 s) for known flags: 106a 30655, 114b 23390, 119b 31620, 061b 26830, 078a 35600, 085a 34260 and 090b 32485. Use file end for the other tags. Assume local file-clock alignment as in W02 and [T-1174](../heard-coda-surfacing-plan.md) without independent calibration.
- A shallow visit starts on the first of 50 consecutive filtered samples ≤10 m and is confirmed only at sample 50. It ends at the last sample of that uninterrupted shallow run. A completed excursion starts on the first sample after an observed confirmed visit ends and ends just before the next confirmed visit starts. It enters the prior deep-cycle history if it reaches ≥100 m. Its duration is the index difference between excursion start and the next visit start, divided by 10. That visit start is the return clock. Start with unknown history at file start and clear history at invalid pressure coverage. Smaller excursions do not reset the last deep return.
- Require the fifth-click index to end at least 50 consecutive shallow samples and the first-click index to lie in the same shallow run. Require a known prior completed deep cycle, finite filtered pressure at every sample from i−60 through i, and finite pitch from i−20 through i. Select the earliest otherwise eligible call in each shallow run. If that call lacks outcome coverage, do not substitute a later call.
- Outcome coverage requires finite filtered pressure through i+649, where i is the fifth-click index. The target is a run of 50 consecutive samples >10 m beginning between i+1 and i+600 inclusive. Report candidate dispositions in listed order, coverage, and every date's cases, misses and prediction disagreements at probability ≥0.5.
- Repeat after removing possible double wearer credits by the [#1404 rule](../ending-change/score.py). Use all S19A Focal=1 except sw133b, grouped by Tag with final character removed. For each tag pair, use ICI1 through ICI40 with missing values replaced by zero and pair rows with maximum absolute gap difference <2 ms. Calculate the median TsTo difference across matches and flag both rows of pairs strictly within 1 s of that median. The attribution audit can use later clicks. The live cue uses only clicks 1–5.

## Forecast and decision

Use three nested logistic forecasts. Motion uses current filtered depth, change from 60 samples earlier divided by six seconds, and mean absolute pitch (radians) over the final 21 samples. Cycle adds log(1 + seconds since last deep return) and log(1 + that excursion's duration in seconds). Cue adds the fast flag. Use training mean and population standard deviation for each feature, with scale 1 for constants. Fit summed Bernoulli negative log likelihood plus 0.5 × sum of squared standardized slopes, with unpenalized intercept. A train fold with only one outcome class or no rows abstains. Score all selected calls on the omitted date.

Report Brier error per date and average the date scores equally. Report motion minus cycle, cycle minus cue, and motion minus a separately fitted motion plus fast forecast. Positive values favor added inputs. Show the fast slope sign by fold and delete and refit without each date. The dominant date has most cases, with earliest date breaking ties. For descriptive uncertainty, enumerate all whole-date sign flips of cycle-minus-cue differences, keeping zeros, and count flipped means ≥ the observed mean minus 1e-12. Folds share training data, and individuals can recur.

- Below support if fewer than four scored dates or fewer than three dates each with both opening classes and both outcomes. Report scores where available and mark inconclusive.
- With support, mean cycle-minus-cue gain ≤0 fails the added-cue forecast. Positive gain is exploratory support only if positive on at least two thirds of scored dates, the fast slope is positive in at least two thirds of folds, and mean gain stays positive after each date deletion and in the attribution sensitivity. Otherwise inconclusive.
- Conditioning on an annotated call can select social contexts or annotation practices. A gain cannot identify communication or exclude unmeasured kinematics and dive-cycle effects. New known-cycle recordings with caller and clock verification and more shallow fast and slow calls would test any surviving association.

## Reproduce

Run `python3 -I experiments/w02-before-crossing/score.py DATA --cases CASES` with NumPy and SciPy and BLAS limited to one thread. DATA holds the named .mat files and pinned table as retag.csv. Keep CASES outside the checkout. Independently reconstruct candidate eligibility and outcomes from row and sample locators and recheck date scores. Publish only derived summaries.
