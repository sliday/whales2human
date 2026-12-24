# T-1443 · Does the coda type a tagged whale just heard predict its own next type?

**Retire this cue, with a power limit.** Holding out whole groups of connected wearers and dates, adding the heard coda's type to the wearer's own last type made the forecast of the wearer's next type slightly **worse**: **−0.0286 bits** per opportunity pooled (−0.0522 averaged over groups), against a shuffle that matched or beat it in **62%** of 2,000 tries (p = 0.619). The frozen verdict is `FAIL`. With only 155 opportunities and the full frozen rule, the test finds a planted 20% copy rate 49% of the time and a 10% one 7% of the time. Only post hoc rates of 30% and 40% are found 88% and 98% of the time. It rules out copying near or above 30%, not weaker copying.

**Checked again on 24 December 2026:** with faulty input removed the verdict is still `FAIL`, at −0.002 bits. The 30% above came from a power figure. A [direct limit](#corrected-input-and-a-limit-on-copying) now supports it: copying above about 22% is excluded, or about 30% if the wearer's own habit is not taken out.

@cheack with Claude Code · [PR #1443](https://github.com/DenisSergeevitch/whales2human/pull/1443) · [Frozen plan](../../experiments/wearer-heard-type-plan.md) · [Replay](../../experiments/README.md#t-1443) · Exploratory: every date is spent or development ([register](../../tools/encounters.csv)).

## The idea and its rival

If a wearer follows what it hears, the type of the last other-voice coda should help forecast the wearer's next type. **Rival:** the wearer continues its own repertoire, and both whales share one bout state. The wearer's own last type already matches its next type in **123 of 155** opportunities. The heard type matches it in 81 of 155. That raw 52% is no evidence by itself, because heard and wearer types are both drawn from the same bout.

Earlier forecasts of this kind ([T-257](matched-repeats.md), [T-135](type-switch.md)) split by date. [SOURCES](../../SOURCES.md#which-recordings-overlap) says several wearers were tagged on more than one date, so a date split leaves the same whale on both sides. This test unites tags that share a wearer `IDN` or a date and leaves one such group out at a time.

## What was scored

[S19A](../../SOURCES.md#s19a-retagged-deployment) wearer codas P then X within 1 to 20 s, with at least one completed other-voice coda H between them (ending 0.5 s or more before X). Types: `1+1+3`, `5R1`, `4R2`, `10i`, `5R2`, other. M0 predicts X from P. M1 predicts X from P and H, shrunk toward M0. Score: held-out log loss, leave one group out. Full definitions are in the [frozen plan](../../experiments/wearer-heard-type-plan.md), committed before any score.

| | Result |
| --- | ---: |
| Opportunities (wearer pairs with a heard coda) | 155 |
| Groups left out in turn | 8 |
| Pooled gain of H over P alone | **−0.02857 bits** |
| Equal-group mean gain | −0.05217 bits |
| Shuffle of H within tag, 2,000 runs | p = 0.6187 |
| Groups with 20+ opportunities improving | 2 of 3 (+0.0343, +0.0036, −0.0421) |
| Drop-one-group pooled range | −0.02854 to +0.00015 |
| Placebo cue (next other-voice coda after X starts, unheard) | pooled +0.0429, p = 0.365 on 138 opportunities |
| Real cue on the same 138 | +0.0127 |
| Verdict | `FAIL` |

The largest group is the 2 March 2015 tag sw061b with 56 opportunities (36%) and a loss of 0.0421 bits per opportunity. Small groups swing from −0.20 to +0.09 on 3 to 10 opportunities each.

The placebo, which the wearer could not have heard, scored higher than the real cue (+0.0429 against +0.0127 on the same subset) without being distinguishable from its shuffle (p = 0.365). Neither cue carries a signal here.

## Checks

- **Independent recount.** A second script written separately from the analysis code recounts 155 opportunities, 81 with X = H and 123 with X = P ([recount](../../experiments/README.md#t-1443)).
- **Power.** Planting a copy rate q (X replaced by H with probability q) and applying the **full** frozen support rule, including real gain above placebo gain, 400 runs each: q = 0.05 detected 0%, 0.10 7%, 0.20 49%. The rates 0.30 (88%) and 0.40 (98%) were added **post hoc** after review. An earlier version of this page reported 8% and 65% from 100 runs that omitted the placebo condition. That was an error and is replaced.
- **Shared events (post hoc, after review).** Five opportunities have an X that is also credited to a wearer on another tag the same date, with the same click count and every interval within 2 ms: sw090a 29898.49 s and sw090b 28448.83 s (one event scored twice), sw091a 15198.21 s, and sw091b 28112.49 s and 28130.89 s. Project rules exclude disputed wearer credits. Leaving them out gives pooled gain −0.0207 bits on 150 opportunities (equal-group −0.0446, shuffle p 0.575). The frozen score above keeps all 155. The failure stands. Found by @DenisSergeevitch in review, confirmed by `--posthoc`.
- **Data handling.** The table writes March and May in Hebrew on some rows (`02-מרץ-2015` and `02-03-2015`). They are mapped to one date before grouping. Without that step the dates 2 March 2015 and its twin would sit in separate groups. This was decided from the date column before scoring.

## Corrected input and a limit on copying

[#2709](https://github.com/DenisSergeevitch/whales2human/pull/2709) · [Plan, public before the score](../../experiments/heard-type-audit/plan.md) · [Programs and output](../../experiments/heard-type-audit/README.md) · same spent dates, exploratory

Two things were wrong or weak on this page. Faults of the table became known after the merge, and "rules out 30%" was read off a power figure, which is not a limit.

**Ten of the 155 cases go.** In four the tag was not on the whale. In six the wearer's coda, its last one or its next one, is also credited to another tagged whale.

| | As published | Corrected |
| --- | ---: | ---: |
| Cases | 155 | 145 |
| Gain from the heard type | −0.0286 bits | **−0.0021 bits** |
| Averaged over groups | −0.0522 | −0.0266 |
| Shuffle p | .619 | .290 |
| Large groups that gain | 2 of 3 | 2 of 3 |
| Gain of the real cue against the unheard one | +0.013 v +0.043 | +0.020 v +0.036 |
| Verdict by the frozen rule | `FAIL` | **`FAIL`** |

**How much copying is left open?** X is the wearer's next type, H the heard type, P the wearer's own last type. We planted copying at known rates and asked which rates give as few matches of X and H as were seen.

| H shuffled among cases with the same | X = H | Expected | p | Copy rate, 95% upper limit | Without any one group |
| --- | ---: | ---: | ---: | ---: | ---: |
| **tag and P (planned as primary)** | 79 | 74.7 | .073 | **22%** | 20 to 28% |
| tag only | 79 | 65.6 | < .001 | about 30%, first printed as 32% | 27 to 34% |

- **The sentence "excludes 30%" stands by the planned rule,** also without any one group. In the second reading, where the wearer's habit of repeating itself passes for copying, 30% sits right at the limit.
- **Corrected after an audit.** @siriusfreak [rebuilt the count and the limit](https://github.com/DenisSergeevitch/whales2human/pull/2709) with their own program, confirmed the planned limit and found that the second one hangs on the seed: their run gave 30% where ours gave 32%. With 200,000 planted tables for each rate in place of 2,000 the second limit is 30.1% and the planned one 21.1%, 18 to 27% without any one group ([output](../../experiments/heard-type-audit/steady.txt)). We had written that the second reading does not exclude 30%. That said more than the numbers allow.
- **The small excess is no sign of copying.** After the score we put a coda that *began after* X in the place of H. It matches X as often: 76 of 133 cases, against 75 for the coda heard before (excess +1.8 and +3.1). Whales in one exchange share their types. The wearer cannot have chosen X from a coda that had not begun, though the later caller may have copied X.
- **The room for a listener effect is small.** Only in 65 of the 145 cases does the heard type differ from the wearer's own last one. In 10 of these the wearer went over to the heard type.
- **The limit is for these eight groups.** Cases of one tag are treated as independent, and they are not quite. The limit speaks about copying of the *type* of the last heard coda within 20 s, and not about other ways to use a call.
- In 16 cases the heard caller is itself a tagged whale, so its identity is known. They come from two dates, 13 of them from one. That is too few to score.

A second program that shares no code gives the same 145 cases, 79 matches and excess (+4.30 against +4.29, by random shuffles instead of the exact mean).

## What this does not show

- It does not show that whales ignore what they hear. It excludes only a strong (about 30% or more), type-level copy effect in this table.
- All dates were used before, so this is a sensitivity check of the split, not a replication. No progress-bar check changes.
- Wearer attribution is the table's `Focal` flag. Echoes and uncertain callers are not re-audited here.
- Click-count type classes lump rhythm variants. The question for a specific acoustic distinction, such as the opening gap, stays open.

## Next decisive test

New encounters with a documented identity for the heard caller and several times more than these 155 wearer pairs with a heard coda (the planting study finds a 30% copy rate 88% of the time and a 10% one 7%). Score the same frozen table and abstain when the heard caller is uncertain.

## Two-form order extension

[#1698](https://github.com/DenisSergeevitch/whales2human/pull/1698) tested whether cue order matters when both distinct types are available. The [replay](../../experiments/relative-coda-order/README.md) found zero eligible contrasts among 1,019 marked wearer starts. An order effect remains unestimated.
