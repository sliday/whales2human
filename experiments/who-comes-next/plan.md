# Plan · Is the published forecast of which whale family comes next more than "the same family stays" plus a known head-count?

Draft of 23 December 2026 for @solucas1 · written by the study architect (Claude Fable 5.2) before any forecast was scored · **exploratory**: a check of a published claim on its own data, no new encounter

## Question

[Mevorach et al. 2025](https://doi.org/10.1038/s41598-025-23733-1) (open copy: https://pmc.ncbi.nlm.nih.gov/articles/PMC12594971/) logged which sperm whale family units were photographed off Dominica on each of 907 field days, 2004 to 2024. A neural network (LSTM) forecast the next day's set of units with a test accuracy of 0.681, against 0.304 for "same as today" and 0.273 for "no whales". The abstract concludes that movement is "socially coordinated and predictable"; the text says units A and F&U "tended to appear in alternating succession" (quotation corrected 24 December 2026).

**Hypothesis under test (the paper's):** who is present today tells which unit is seen tomorrow, beyond each unit's own record.

**Rival:** the gap of 0.681 against 0.304 comes from the scoring rule. The network's "top-k" rule is handed k, an estimate of how many units are present on the target day; the two baselines are not. A rule with no cross-unit knowledge, given the same k, does as well.

The two explanations predict different numbers for test T1 below.

## Why it matters

This is the strongest published claim that one sperm whale group's presence forecasts what another group does next. The repository uses the paper only as a source of dates and pulse intervals. For the project goal it is the group-scale version of the listener question, with the listener's own prior behaviour (its sighting record) on file. It uses no sound: say so on the result page.

## Closest results here

- [T-1093, #1093](https://github.com/DenisSergeevitch/whales2human/pull/1093): identity codas of one unit did not forecast another unit next day. Its baseline used the presence log; it did not test the paper's accuracy or unit-to-unit transitions.
- [T-1115, #1115](https://github.com/DenisSergeevitch/whales2human/pull/1115): calls against company, one study with a next-day companion forecast as baseline.
- [T-1663, #1663](https://github.com/DenisSergeevitch/whales2human/pull/1663): about 0.60 of date pairs one day apart share a unit. Units F and U count as one there, and here in T2.
- Nobody here has scored the paper's forecast claim. Searches are listed at the end.

**Shared dates:** all three used this same table, so every field day is spent. T-1093 scored 40 dates of 2010 to March 2015. The table covers the tag days of S01/S19A (2014–2016), but no recording is used. **What separates the explanations:** the exact-match accuracy of own-record rules that are given k.

## Data

`Unit_presence_absence.csv`, commit `547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c`:
https://raw.githubusercontent.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/Unit_presence_absence.csv
SHA-256 `e51b2361abfebf0857cee7e579634df2d68068fe67d6e52c778bc6ec3283a664` ([S120](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s120-dominica-pulse-intervals)). No licence stated: link only, publish no rows.

Structure seen by the architect (counts only): 907 rows, one per date, sorted, no duplicate date, 2004-03-01 to 2024-03-27, no row in 2013. Columns: index, `Date`, 25 presence columns and `NoUnit`, all 0/1. `NoUnit` = 1 on 234 rows and never with another column; no row is empty. `F&U` is never 1 together with `F` or `U`; `F` and `U` are both 1 on 33 rows.

## Notes from the paper, added before any score · 23 December 2026

Read by the executor (Claude Opus 5.6) in the full text and supplement of the PMC open-access copy (`https://pmc-oa-opendata.s3.amazonaws.com/PMC12594971.1/`, files `PMC12594971.1.txt` and `41598_2025_23733_MOESM1_ESM.pdf`, SHA-256 `92843c8d…f3f7a1` and `a16d89a2…4d5316`).

1. **k is knowledge about the target day.** "This approach assumes expert knowledge, simply, providing an estimate of how many whale units are expected to appear the following day (denoted k)." The paper says so openly. How the estimate was made is not stated. The two baselines are described as "always predicted the last vector" and "a vector of all zeros", so they get no k. T1 therefore goes ahead.
2. **Split.** 80% of the generated sequences train, 20% test; how they were drawn is not stated. "No separate validation set was employed." Scores are headed "Max Train Accuracy" and "Max Test Accuracy". Why "max" is not explained.
3. **Blocks.** Non-overlapping blocks of the set length, target = the day after the block. For length 1 this could mean pairs (1,2), (2,3)… but 358 "fixed" against 625 "sliding" sequences shows that the fixed version skips the target, as in our block pairs (377 and 669 here).
4. **The network scored lower on its training pairs than on its test pairs.** Model 3: 0.521 train, 0.681 test. All ten seeds with length 1, fixed window and k have 0.507 to 0.538 in training and 0.611 to 0.681 in test (Table S5). The text gives 140 correct in training, which is 0.49 of 286, not 0.521.
5. **The baselines seem to be scored on other pairs than the headline.** With 358 sequences an 80/20 split is 286 and 72. Rounded to three places, 0.304 and 0.273 are 87/286 and 78/286. No count out of 72 gives either, and no count out of 358 gives 0.273. This is an inference from rounding; the paper does not say.
6. **Part of the answer is already in the paper.** Removing pairs where tomorrow equals today or is empty left 164 of 358, so 194 of 358 (0.542) are such pairs. LAST_k is right on every one of them by construction. So p0 should be at least about 0.54, before we open the table. This makes T1's outcome partly known in advance; EXPLAINED or EXPLAINED WITH SELECTION is likely.

*Note after the score: point 6 did not hold.* In our table 164 of 377 block pairs have tomorrow equal to today or empty, and 213 do not. p0 came out at 0.496. The paper's 164 fits better with pairs where both days have whales and the sets differ (158 of 377). The text above is left as it was written.

Added to T1 because of notes 4 and 5, with no verdict attached: p0 beside the network's training accuracy (0.521) and beside its accuracy on all 358 pairs, (0.521·286 + 49)/358 = 0.553. Unit of T2 recency: days from the last record to day t.

## Definitions

- **States (T1, as in the paper):** 14 units present on more than 1% of the 907 days, that is on 10 or more: A, D, F, F&U, J, L, N, Q, R, S, T, U, V, Z; `Male`; and UNK = `UNK` or any of C, G, I, K, KK, P, QQ, X, Y. A day's vector is the set of its states. Check: 673 days with a state; state counts per day 0: 234, 1: 477, 2: 148, 3: 36, 4: 10, 5: 1, 6: 1 (477/673 = 71%, as the paper says).
- **Run:** rows on consecutive calendar dates. 238 runs, 102 of one day, longest 32. The paper reports 232 sequences and a longest of 31; the difference is unexplained.
- **Block pairs:** inside each run pair rows (1,2), (3,4), …: 377 pairs. The paper reports 358. **All transitions:** every pair of rows one day apart: 669.
- **Year:** calendar year of the target day (20 years). Every table or weight used for a target comes from the other years only.
- **Named units (T2):** A, D, J, L, N, Q, R, S, T, V, Z and FU = `F` or `U` or `F&U`. Male, UNK and rare columns are ignored. Days with a named unit: 590; with two or more: 147.
- **Season:** rows with no gap over 30 days between neighbours: 28 seasons.

## T1 · the headline accuracy, with the head-count given to simple rules

For each pair (today x, tomorrow y), k = number of states in y. If k = 0 predict the empty set. Otherwise rank the 16 states and predict the top k. Ties: more days present in the training years first, then alphabetical.

- **LAST:** predict x (no k). **ZERO:** predict empty (no k).
- **FREQ_k:** rank by days present in training years.
- **LAST_k:** states in x first, then the rest, each group by training frequency.
- **MARKOV_k:** for each state s, score = (n + 1)/(N + 2), where N counts training transitions whose first day has the same status of s as x (present or absent) and n those of them with s present next day.
- **PAIR_k (cross-unit learner, no verdict):** per state a ridge logistic regression (penalty 1.0) of "present tomorrow" on today's 16 states; rank by fitted probability.

Accuracy = share of pairs whose predicted set equals y. Report for 377 block pairs and 669 transitions, by k, and with k taken from today instead (k = size of x).

**Reproduction gate.** LAST and ZERO on the 377 pairs must fall within 0.03 of the published 0.304 and 0.273, and the pairs with y ≠ x and y not empty should number near the published 164. If not, call the reconstruction approximate and require the same T1 verdict on both pair sets.

**Statistic.** p0 = the better of LAST_k and MARKOV_k on the 377 pairs. The paper's best model had 49 of 72 test pairs right (0.681; Wilson 95% 0.566 to 0.777), chosen on test data among 10 seeds and 200 models. q1 = P(Binomial(72, p0) ≥ 49); q10 = 1 − (1 − q1)^10; q200 likewise.

| T1 verdict | Rule |
| --- | --- |
| **EXPLAINED** (rival holds) | q1 ≥ 0.05 |
| **EXPLAINED WITH SELECTION** | q1 < 0.05 ≤ q10 |
| **NOT EXPLAINED** (claim survives this check) | q10 < 0.05; report q200 |
| **NO ANSWER** | the paper sets k without knowledge of the target day, or the two pair sets disagree |

The same rule on the hard pairs (y ≠ x, y not empty) against the paper's 8 of 33 (0.242). Expected direction: EXPLAINED.

**Clarified 24 December 2026, after the score**, from the independent recount by @YevgeniyMovsesov in [#2467](https://github.com/DenisSergeevitch/whales2human/pull/2467#pullrequestreview-6494301549). The rules above are unchanged. These lines say what the program does where the text left room.

- *MARKOV_k training transitions* are all transitions one day apart in the other years, also when block pairs are scored. Trained on block pairs only, it gets 186/377 instead of 187 (p0 .493, q10 .010). Same verdict.
- *PAIR_k penalty 1.0* means half the squared weights are subtracted from the log-likelihood, with the intercept left free, trained on all transitions of the other years. That gives 182/377. Subtracting the full squared weights gives 184/377. Neither reading beats MARKOV_k.
- *Leaving out a year* in the output (.482 to .509) removes the year from the score only. Removing it from training as well gives .486 to .509.

## T2 · does A's presence forecast FU's arrival, and the reverse?

The only pair the paper names. **Prediction time:** end of field day t. **Cue ("caller"):** unit X of the pair recorded on day t. **Recipient:** its partner P, not recorded on day t. **Behaviour:** P recorded on day t+1. **Horizon:** one calendar day. **Unit:** an arrival transition, grouped by year.

- **Arrival transition:** rows one day apart where at least one named unit is recorded on t+1 and not on t: 276 transitions, 340 arrivals, 173 with a named unit on day t. Candidates: named units not recorded on day t.
- **Eligible:** arrival transitions with X recorded and P not: 40 for A→FU (12 years) and 44 for FU→A (17 years), 84 in all. The architect did not look at who arrived.
- **Baseline B0 (own record and season):** conditional logit over candidates. Features: (1) ln of the unit's smoothed share of training arrivals (start each unit at 1; an arrival among m adds 1/m); (2–4) last recorded this season 1–3, 4–14, or 15+ days ago (reference: not yet this season); (5) recorded in the previous season. Maximise weighted log-likelihood (each arrival 1/m) minus 0.1·|w|², Newton steps. Fit on all arrival transitions of the other years.
- **Statistic:** Δ = mean over eligible transitions of (o − e); o = 1/m if P arrives, else 0; e = B0's probability for P. Interval: 10,000 resamples of years, pooled mean, 2.5 and 97.5 percentiles.

| T2 verdict | Rule |
| --- | --- |
| **SUPPORTED** | Δ ≥ 0.10 and lower bound > 0 |
| **BELOW** | upper bound < 0.10 |
| **NO ANSWER** | anything else |

Decoys, printed beside it: the same Δ for A→Q and FU→Q for each other unit Q. Expected direction: NO ANSWER or BELOW.

## Planted-data gate, before any real score

Worlds are simulated on the real dates and seasons, 200 runs each, new seeds. Residents of a season = named units recorded in it in the real table. share = min(0.9, (unit's days ÷ rows of its resident seasons) ÷ 0.6); arrival chance a = share·0.4/(1 − share), clipped to 0.01–0.5. First row: present with chance share. Each later row: one step per day since the previous row, at most 7; a present unit stays with chance 0.6, an absent one arrives with chance a. Recording: nothing with chance 0.10; else each present unit is detected with chance 0.9; if several, with chance 0.6 only one is kept: yesterday's single unit if detected (chance 0.7), else a random one.

| World | Change | T2 must give | T1 use |
| --- | --- | --- | --- |
| IND | none | SUPPORTED ≤ 5% | PAIR_k trained on a random 80% of block pairs, scored on the rest, put through the T1 rule: NOT EXPLAINED ≤ 5% |
| IND-BOAT | one unit kept with chance 0.9 | SUPPORTED ≤ 5% | same |
| WINDOW | units in alphabetical fours; each four may arrive (chance min(0.9, 2a)) only inside one random block of half the season's rows; nobody present at start | SUPPORTED ≤ 10% | reported |
| PAIR3, PAIR5, PAIR10 | odds of arrival of A times 3, 5, 10 while FU is in the area, and the reverse | reported as power | reported |

**If a "must" line fails, T2 is not scored** and the page reports T1 only. BELOW is read as "no excess of the size planted in the weakest PAIR world that gives SUPPORTED in 80% of runs"; if none does, BELOW says only that no excess of 0.10 was seen. Architect's pilot (100 runs, own code, synthetic data only): IND 0 SUPPORTED, mean Δ 0.002, spread 0.038; WINDOW 3; PAIR3 20; PAIR5 34; PAIR10 55. **T2 is weak:** only an excess near 0.15 is likely to show. An all-pairs version (a transition table over 66 pairs as cue) found nothing even at odds times 5 in the pilot and is dropped.

**Gate result, 23 December 2026, before any real score** ([output](results/gate.txt), 200 runs per world, seed 2312). WINDOW gave SUPPORTED in 30 of 200 runs (15%, limit 10%). **T2 fails the gate and is not scored.** IND and IND-BOAT gave 2 of 200 each. The T1 rule gave NOT EXPLAINED in 0 of 200 in both, so T1 goes ahead. It also gave 0 of 200 when one pair really was coupled at odds times 10: T1 judges the published number and cannot show that units do not influence each other.

## Sensitivity checks, after the score

- T1 with UNK as the `UNK` column only; with F, U, F&U merged; on runs that allow a two-day gap.
- T1 leaving out each year; accuracy on 10,000 random sets of 72 pairs.
- T2 with the arriver also absent on day t−1, where t−1 is the calendar day before t (of the 173 arrival transitions with a named unit on day t, 107 have such an arriver; the eligible ones for the pair are to be counted); leaving out each year; time reversed (who was there the day before).

## Ways to kill a positive result

- **T1 NOT EXPLAINED:** try k with an error of ±1 on a fifth of days; check whether PAIR_k beats MARKOV_k on held-out years (if not, no cross-unit knowledge is visible in this table).
- **T2 SUPPORTED:** compare with the decoys; check the WINDOW rate from the gate, since units that visit in the same weeks give the same sign; check the two directions and reversed time. A unit present but not photographed on day t counts as an "arrival".

## Known limits

- No sound, and a family unit as "listener". A positive would not show that a call was heard.
- The log records what the boat found. One group can be followed at a time.
- Same rows as the paper: an audit, not a replication. Our pairs differ from the paper's by about 5%, and its test split is unknown.
- 84 eligible transitions for T2.

## Searches for earlier work (23 December 2026)

- Main (`theories`, `discoveries`, `experiments`, `LITERATURE.md`): `Unit_presence_absence`, `mesoscale`, `top-k`, `expert knowledge`, `0.681`, `0.304`, and the index pages for `unit`, `companion`, `arrival`.
- All 2,358 PR subjects: `mesoscale`, `unit presence`, `presence log`, `Mevorach`, `LSTM`, `which unit`, `social dynamics`.
- Files new in the last 900 PR refs (`theories`, `discoveries`, plans), two passes: `Unit_presence_absence|mesoscale|unit presence|presence log|field log of units` (no hit) and `Mevorach|s41598-025-23733|social dynamics|unit-arrival|encounter-gap|which unit … next` (24 files).

Nearest: #1093, #1115, #1663, and pages that cite the paper for pulse intervals or T-1663 for date overlap (#1469 group, #2129, #2131, #2318). None scores the forecast claim. The first 1,458 PR refs were searched by subject only.
