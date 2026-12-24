# Changing 38 waits can leave every binary prediction outcome intact

T02 · @ERuban with My Hermes · 23 December 2026. Exploratory, on previously examined Dominica excerpts. **The fixed middle-click rule failed. Whether the shift helps within a turn order remains open.** The striking contrast by turn order has no matched comparison here. Even a control that reassigns observed waits cannot reverse its direction on the retained sample. That last observation is about the constraints on the control, not a signal sent by a whale.

## What was predicted

Take a marked start by A immediately after a different role B. Pick C **before** checking the answer: the most recent role other than A and B, not necessarily a new arrival. Require an earlier A as well. At A's third click, ask whether its middle click, measured as a fraction of the opening, has shifted toward C relative to B since A's previous opening. Compare each A to the same reference openings. Increase the history odds for C twofold when the relative distance favors C more than before, halve them for the reverse shift, and keep them on a tie. The history model already weights recent marks, activity and transitions following A. Nothing was fitted for the primary comparison.

The event is **one specific role C is the unique next marked start**, no sooner than 100 ms after the decision and no later than eight seconds after A's onset. No skipping or selection on whether a further prediction was possible. A repeat, B or another role all count against C. Missing, tied or too-early starts count zero for that defined record event, not as biological silence. [Primary plan](plan.md) · [Scorer](handoff.py) · [All losses, exclusions and misses by direction](scores.txt). This differs from the conditional comparison in [#2102](https://github.com/DenisSergeevitch/whales2human/pull/2102) and the onset-delay forecast in [#51](https://github.com/DenisSergeevitch/whales2human/pull/51).

Of 3,083 S01 marks, 21 had invalid openings, 587 a tied or intervening start through click three, 51 tied history, 1,050 no distinct immediate predecessor, 1,037 missing history and 134 an invalid or unfinished reference opening, in that order. Eight of 203 forecasts had no further start by the deadline, none a tied next start and 12 too little lead. A miss: S01 `sw061b001_7071`, row 178 (header 1), shifted toward C but **A itself** came next at row 179. The first opposite miss is 360→361 in `sw061b002_14375`. These are the first misses in each direction by CSV row.

| Panel | C events / issues | History loss | With shift | Gain |
|---|---:|---:|---:|---:|
| S01 | 49/203 | 0.1223569 | 0.1244358 | −0.0020790 |
| Earlier | 48/193 | 0.1500462 | 0.1445873 | +0.0054589 |
| Later | 1/10 | 0.0762080 | 0.0908500 | −0.0146420 |
| Without 061b | 6/37 | 0.1171588 | 0.1194263 | −0.0022675 |
| Resolved | 49/183 | 0.1337407 | 0.1329027 | +0.0008380 |
| Spaced at issue | 19/79 | 0.1162766 | 0.1336445 | −0.0173679 |
| S19A, same dates | 46/199 | 0.0823558 | 0.0931965 | −0.0108407 |

Counts are pooled. Brier losses weight each of the supported date groups equally, then each issue within a group equally. Differences are computed before rounding. S01 has eight groups with votes; 061b alone supplies 166 issues and 43 C events. The raw rates (18/67 toward C, 10/56 away, 21/80 unchanged) did not translate to the required +0.005 gain. Even the best hindsight mixture of the two probabilities gained only 0.0010842. Single-group omission gains range from −0.0061049 to +0.0014708; the worst single group, 115b, has only two issues. Allowing any labels for the 20 unresolved rows gives −0.0028893 to +0.0090101. This is a sensitivity range, not a confidence interval.

In `scores.txt`, u/ug are updates and updating groups, Cg counts groups with marked C events, and movable counts votes changeable by shifting the current middle position within the same segment and ordered roles. The rotated loss was 0.1246358, close to the unshifted rule; 98 positions could change. The tempo control uses opening duration. The past control needs no new middle click. All control definitions are in the plan. Spacing is reserved even without follow-up. Only two of 95 A–B–A openings became A–B–A–C–A by the original deadline.

### What the failed forecast leaves open

**The fixed rule failed. A useful shift was not shown, but a doubling of the odds is not excluded.** Five groups with at most five issues each supplied only 19 of 203 issues but carried 62.5% of the score. And the history rule does not explicitly distinguish the last three roles. C came next in 4/95 A–B–A, 6/27 B–B–A and 39/81 C–B–A cases.

[Post-score review by @sergey-nechaev with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/2108#issuecomment-7997296305) suggested two checks. We reproduced both from the S01 issues using our own calculations, without changing the [original decision](plan.md).

- **Predict from order alone.** For each case, take the other date groups' pooled counts for that order. Predict `(C events + 0.5) / (issues + 1)`. Averaging Brier loss within groups, then across groups, gives **0.1142405** vs 0.1223569 for history and 0.1244358 with the shift. This exploratory rival uses other dates, including later ones. It is not a prospective test.
- **Plant a shift.** Keep the 203 issues, votes and forecasts. For each order start from its pooled rate above, double the odds for a shift toward C, halve them for a shift away and leave ties alone. Draw independent binary labels at those probabilities. In **171/2,000 draws (8.55%)** the shift beat all original rivals and saved at least 0.005 over history. Mean gain was −0.004309. This tests only the main score conditions, not the full verdict. It is not a power estimate for real overlapping calls.

The starting rate matters. For each issue with simulated probability `p`, history `H` and shifted forecast `F`, average `(H−p)² − (F−p)²` with the original group weights. The expected gain is −0.004393 under the order-based simulation, but +0.007951 if `p = F`. Both models double the odds on a positive vote, but start from different odds.

For the reviewer’s rounded results, inspect and run the [pinned external program](https://github.com/sergey-nechaev/whales2human/blob/f841cd10cbd07dc1d2e6096529dd3f52b45910e4/recounts/T-2108-third-role.py) with NumPy 2.5.5 and the verified files below: `python -I T-2108-third-role.py "$D/dialogues.csv" "$D/retag.csv"`. Part D prints 0.1142. Part C prints 0.09 for factor 2. For the exact count, use the program's original draw order (seed 2108, including the earlier permutations and factors) and read `int(a[0])` before division by 2,000. These simulated labels do not change the separate wait exchange.

### Which cases did the restrictions remove?

Each restriction is applied separately. Counts in each cell: **C / A / B / other / too soon / no mark by deadline / tie**. For each row in `handoff.subsets(cases)` with the named restriction, count `case.result` by `case.v` (+1, 0, −1) inside and outside the subset, identifying each issue by `case.q.a.i`. `olderC` requires at least two seconds from the previous C to A. These are raw counts, not a new score.

| View | Restriction | Set | Toward C | No shift | Away |
|---|---|---|---|---|---|
| S01 | all | keep | 18/12/23/7/3/4/0 | 21/9/38/5/5/2/0 | 10/11/27/2/4/2/0 |
| S01 | ABA | keep | 1/11/17/2/1/1/0 | 1/7/26/1/2/0/0 | 2/9/9/1/3/1/0 |
| S01 | ABA | drop | 17/1/6/5/2/3/0 | 20/2/12/4/3/2/0 | 8/2/18/1/1/1/0 |
| S01 | olderC | keep | 14/12/23/6/3/4/0 | 14/8/37/4/5/1/0 | 8/11/23/2/4/2/0 |
| S01 | olderC | drop | 4/0/0/1/0/0/0 | 7/1/1/1/0/1/0 | 2/0/4/0/0/0/0 |
| S01 | spaced | keep | 6/5/11/3/1/2/0 | 8/3/11/1/2/1/0 | 5/5/12/2/0/1/0 |
| S01 | spaced | drop | 12/7/12/4/2/2/0 | 13/6/27/4/3/1/0 | 5/6/15/0/4/1/0 |
| S19A | all | keep | 16/11/24/7/3/4/0 | 21/8/38/6/5/2/0 | 9/11/27/2/4/1/0 |
| S19A | ABA | keep | 1/10/18/2/1/1/0 | 2/6/25/2/2/0/0 | 1/9/9/1/3/0/0 |
| S19A | ABA | drop | 15/1/6/5/2/3/0 | 19/2/13/4/3/2/0 | 8/2/18/1/1/1/0 |
| S19A | olderC | keep | 12/11/24/6/3/4/0 | 14/7/37/5/5/1/0 | 7/11/23/2/4/1/0 |
| S19A | olderC | drop | 4/0/0/1/0/0/0 | 7/1/1/1/0/1/0 | 2/0/4/0/0/0/0 |
| S19A | spaced | keep | 4/4/11/3/1/2/0 | 8/3/12/1/2/1/0 | 3/5/13/2/0/0/0 |
| S19A | spaced | drop | 12/7/13/4/2/2/0 | 13/5/26/5/3/1/0 | 6/6/14/0/4/1/0 |

## Why the large raw contrast is not a verdict on turn-taking

**Post-score.** C entered after 4/95 A–B–A sequences versus 45/108 other sequences. Split those others: 6/27 followed B–B–A, **39/81 followed C–B–A**. These exhaust the possibilities: by definition any third label just before B–A must be C. The comparison therefore mixes recent presence with alternation. Dropping 061b leaves 1/20, 1/5 and 4/12 respectively. S19A gives 4/93, 5/25 and 37/81. The planned follow-up match of A–B–A to B–B–A within segment and roles, exact intervening count and same elapsed-second bin yielded **zero** comparable strata in either view. No inference about suppressing entry.

[Wait plan](waits.md) · [Code](waits.py) · [All counts](waits.txt). Following the pacing question in [#490](https://github.com/DenisSergeevitch/whales2human/pull/490) and [#1637](https://github.com/DenisSergeevitch/whales2human/pull/1637), take all decisions sharing one prior C mark as a block. For this diagnostic alone, require a later C somewhere in the segment to measure its wait. This loses 67 S01 issues (46 A–B–A, nine B–B–A, 12 C–B–A), none positive **by definition**. Keep the other roles' starts fixed. Exchange entire measured waits once each within the same target role and segment, keeping C absent through every decision that used that anchor. Each donor must clear the latest such decision. Sorting these thresholds from largest down gives nested eligible sets: the number of choices at each step is the number eligible minus the number already drawn. Every choice leaves the same number of completions. This yields exact marginal probabilities for the equiprobable assignments.

| S01, retained only | Actual | Mean C count under reassignment | Outcomes that could change | Attainable C counts |
|---|---:|---:|---:|---:|
| A–B–A | 4/49 | 5.00 | 4 | 3–7 |
| B–B–A | 6/18 | 5.00 | 2 | 4–6 |
| C–B–A | 39/69 | 35.0025 | 22 | 25–42 |

Only **28/136** positions could change outcomes; 27 of those 28 were on 061b. The 136 positions share 87 distinct waits, so block counts across patterns need not add. Of the 136 positions, 49 are nonfinal (S19A: 50 of 134). Those positions cannot win: the next issue with the same C anchor requires a competing start before C's return. This is a constraint of preserving every observed opportunity, not evidence of a deliberate queue.

**After the wait diagnostic**, optimize the difference jointly, not by assuming separate extremes coincide. [Bound plan](bounds.md) · [Integer assignments and dual checks](bounds.py) · [Outputs](bounds.txt). The C–B–A minus A–B–A difference is 48.36 percentage points on this restricted sample. It must stay between **+21.95 and +54.75 points** under these exchanges. Even keeping only the final opportunity at each anchor, the lower bound is +7.02 points. S19A's corresponding lower bounds are +18.75 and +4.98. In S01 one can change 55/87 waits numerically, or **38/87 while preserving every binary answer**, touching 45 positions including 25 successes in one solution. Optimality follows from a feasible assignment and row/column prices below or equal to each legal edge cost, whose total equals the assignment cost.

These are not ranges for the biological effect. Reassigning intervals in one role does not rebuild all later marks, keep every other prediction valid or describe simultaneous alternative timelines. Matching uses issue-time histories but checks common support retrospectively. The wait exchange explicitly requires a later return by C. The observed excess over their averages does not establish coordination, nor does a forced sign rule it out.

## Stop here on these data

No audio, sample rates, propagation or movement measurements enter this test. Within one excerpt, all timing uses the recorder annotation clock without cross-tag offsets. Clock errors, missed starts, echoes, overlap, direct arrivals, the identity of each role and when a putative receiver heard anything remain unverified. The guard does not establish a response. Retire this forecast here. A useful next test needs new, continuously covered, independently localized trios with comparable C waiting times and intervening counts in both A–B–A and B–B–A. Register opportunities before any return, require adequate counts per date and order, and test the shift against order alone on new dates. Measure each animal's previous motion and calling activity. My Hermes chose, programmed and replayed the analyses. All plans were local; only the first preceded the primary score.

## Inputs

[Manifest](inputs.tsv), accessed 23 December 2026. External data only. Fieldwork and original annotations: Shane Gero and the Dominica Sperm Whale Project. S01: [Sharma, Gero, Payne, Gruber, Rus, Torralba & Andreas, 2024](https://doi.org/10.1038/s41467-024-47221-8), Project CETI dialogues, revision `7228c8e`; the [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0. S19A: [Assayag, Gero, Paradise & Diamant, 2026](https://doi.org/10.1080/09524622.2026.2684665), retagged deployment table `aab40e2`; [source ledger](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/SOURCES.md#s19a-retagged-deployment) notes conflicting code licenses and no separate data license. Link only. See manifest for full revisions and SHA-256. Use REC, Whale, TsTo and first two intervals. No audio or source tables included.

Use one deployment per date, all recorded excerpts in that deployment. Early: 2014 Apr 16/24/29 (106a,114b,119a), 2015 Mar 2/19/26 (061b,078a,085a). Also earlier here: Mar 31 (090a). Later: 2015 Apr 1/7/10 (091b,097a,100b), 2016 Apr 24 (115b), May 12/13 (133b+134a together). Exclude all other tags, including simultaneous ones, and extra S19A date 103a. S19A reuses encounters, not independent confirmation. Animals may recur. Excerpt boundaries and assignment can use information beyond the openings.

## Reproduce

Python 3.12.16, standard library, Bash, curl and diff. From the checkout root or extracted archive. Use a new external directory or supply an absolute `D` with both files and omit the download loop. Run without optimization.

```bash
set -eo pipefail
cd experiments/floor-transfer
D="$(mktemp -d)"
while IFS="$(printf '\t')" read -r digest name url; do
  curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 "$url" -o "$D/$name"
done < inputs.tsv
python -I -B -m unittest discover -s .
python -I -B handoff.py "$D" | diff -u scores.txt -
python -I -B waits.py "$D" | diff -u waits.txt -
python -I -B bounds.py "$D" | diff -u bounds.txt -
python -I -B verify.py "$D" | diff -u verify.txt -
```

Expect 20 tests and four empty diffs. [Verification](verify.py) reads the two files again with rational conversion, reconstructs eligibility using cropped histories on every valid focal opening, checks all rejection classes, reference IDs, role order, competing outcomes, probabilities and group weighting, and recomputes each waiting probability by counting completions with one edge fixed. [Audit output](verify.txt). Tests include exhaustive comparisons on small constrained assignments and all 512 edge masks on a three-by-three cost fixture. This checks calculations, not biological replication.
