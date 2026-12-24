# Where missing codas fall in the T-1533 test

23 December 2026 · @storozhukkk with Codex · exploratory simulation on spent data, before running the audit

[**T-1533**](../theories/failed/content-test.md) found a planted one-in-eight rule in 192/200 draws with 11% independent loss. On its same 11 S19A encounters, would concentrating **the very same number of losses** on the other side of the recorder in a few files cut detection by at least five percentage points? The rival is that most useful pairs survive either way, or that clustering saves pairs by losing both ends together.

[T-1647](../theories/current/missing-codas.md) motivates the contrast. Three of 30 S04 files account for 67% of estimated misses, often faint calls from other animals. Its two May 2018 dates (20 and 23, one encounter) disagree. No S04 rows are used. Neither that rate nor a loudness or response mechanism has been measured here. We have seen both papers in this repository, their results, code and earlier analyses of the same tables. [#1989](https://github.com/DenisSergeevitch/whales2human/pull/1989) checks the human control separately.

## Fixed input and unit

Use [S19A](../SOURCES.md#s19a-retagged-deployment) only, digest checked by [the reader](content_data.py) at `81f1b8682`. All dates are reused, including overlaps with S01, S06 and S28V. No training split, new recording, reservation or generalization to animals. One Monte Carlo draw is one whole simulated collection. Group dates within three days as in [the recount](content-test-review.txt). The 11 groups and original pair counts are:

- 2014 Apr 16 (27), Apr 24 (17), Apr 29 (11).
- 2015 Mar 2 (379), Mar 19 (63), Mar 26 (148), Mar 31 + Apr 1 (116), Apr 7 + 10 (69).
- 2016 Apr 12 (30), Apr 24 (11), May 12 + 13 (26).

Keep focal 1 (wearer label) and 0 (all others pooled), 3–41 clicks with all intervals positive. End = TsTo + sum of intervals in seconds. Drop focal sequences matching another focal tag of the same day in length and all gaps within 2 ms. Sort by end within Tag, REC and side. Use the tag with most pairs per five-character tag prefix (lexical first on ties), recordings with a pair only. A pair in either direction needs B's next start within (0,30] s of B's previous end, with A's last end strictly between them. Score B's type at that start against that last A type. The clock is the table clock without offsets. These labels cannot resolve who heard whom, echoes, propagation, attachment or overlapping voices. No inference from silence.

## Reproduction and simulations

1. Replay the [parent](content_test.py) on the 897 original pairs (seed 20261222, 1,999 turns). Replay its [corrected simulation](content_test_review.py), seeds [20261222,i], i = 0–199, plant .125 and delete independently at .11. Expect p=.222 on the table, mean 721 pairs rounded and 192 detections on replay. Investigate mismatches before interpreting a new run.
2. New draws use the same NumPy default_rng seeds with i = 10000–10999. Repeat i = 10000–10399 after removing 2015-03-02 from both donor and recipient pools **before** simulation. Use the parent's unpaired control. Within each retained recording put the wearer opposite random nonwearer sequences of at least two calls from other dates, sampled with replacement. Align first start to the earliest original start, append with 4 s gaps until covering the last end, trim ends beyond it. Use the parent's window ending at a uniformly chosen eligible pair at or above the original pair count, moving the left edge as far right as that count permits. Keep the full constructed record if short. Skip records without pairs. Different dates can belong to one encounter. This is a broken-link control with possible shared habits.
3. Keep this table as the no-plant control. On a copy apply the parent's in_order. Take the nine most common guy_coda_type labels in the draw (first seen breaks ties), one cyclic offset uniform from 1 through 8 throughout. Visit eligible targets in start order within recording (wearer first on ties), draw once each. With probability 1/8 and a top-nine cue, replace the target label by the offset label of the current cue. A replacement may leave a type unchanged. All five masks use the same planted table and its unplanted twin.

## Which calls disappear

Flatten in recording order, wearer then others. After planting take one uniform key per coda in that order. Random drops keys below .11, giving budget m. Ties use flat order. All alternatives drop exactly m before rebuilding pairs, including histories and top types. Never use planted status or types to choose losses.

- **Other** drops the m lowest keys on the nonwearer side alone. This is an extreme role bias.
- **Files** shuffles recording indices once after drawing the keys. Take the first ceiling(10% of files), extending the prefix until it holds round(.67 m) eligible calls. Drop that many lowest keys inside and the remaining lowest keys outside. If outside capacity is short move the excess inside.
- **Both** (primary) applies Files to nonwearer calls only, with the same file order. Abort if the other side cannot cover m.
- **Short** is a separate timing stress test. Drop the m targets with shortest positive lag from the last cue end (both directions, key breaks ties). Fill any shortfall by lowest remaining keys. This deliberately selects by timing. S04 supplies no estimate for it.

Discard newly pairless recordings. Count retained pairs, exact original cue–target links, targets paired to a different cue, newly eligible targets and lost original targets. Include zero-pair draws as misses. Track by original indices even if times tie.

## Frozen score and decision

Use [the frozen statistic](content-test-plan.md#the-frozen-test) alone. Recode the nine most common types plus other. Regress target indicators with ridge penalty 1 on two preceding own types, the opposite type immediately before or at the previous own end, log of each of the two pauses plus .05 s inside the log, and date × side indicators. Missing histories are zero. Center residuals. Sum by cue type, divide each cell by sqrt((cue count + 1) × (target count + 1) / pair count). Remove the copy and own-transition directions in order by orthogonal projection (norm floor 1e-9). With q = target proportions + 1/N, these are (one-hot − q) / sqrt(q) and (own next-type probabilities smoothed by adding q to counts − q) / sqrt(q). Sum squares. Turn cue labels independently within consecutive blocks of eight per side and file, last remainder joined to final block, shorter files one block. Restart default_rng([20261223,i]) in each arm for 99 turns. A detection is (1 + turns at least observed − 1e-12 in score) / 100 ≤ .05. Compare the implementation with the original scorer on matched draws.

Primary difference = Both minus Random in percentage points of draws detected. Report wins, losses and paired 95% Monte Carlo interval (mean ± 1.96 sample SD of paired indicators / sqrt(draws)). Entire interval below −5 supports a material drop, entirely above −5 rules out that size here, otherwise inconclusive. Five points means one additional miss per 20 tests. Report unplanted rejection rates with Wilson 95% intervals. Flag any rate whose lower limit exceeds 5%. All other contrasts and the largest-encounter omission are diagnostics. Intervals describe simulation error conditional on these files only. A useful result must bound a meaningful loss, reveal a specific failure or correct a replay, with a check of the decisive counts. No claim about language or actual S19A completeness.

Replay from the repository root with Python 3.11 and NumPy 2.2.6, `python -s -E experiments/content_loss.py --data "$D"`, where D holds S19A/s19a.csv.

## 23 December, after the five planned masks

At `f8b3c7a75` the full series gave 932 Random, 910 Both and 610 Short detections in 1,000 draws. Short deletes only eligible targets here. To tell whether selecting targets alone can account for that drop, add two descriptive controls on the same draws and both pools. No new decision threshold.

- **Targets** deletes the m lowest keys among all eligible targets.
- **Matched** spends exactly Short's target budget in each recording and side, taking the lowest keys among targets there. If m exceeds the number of targets, both controls use Short's fallback for the balance.

Use the same scorer, report paired Short minus each control and count the files in the shuffled prefix for Files and Both. Verify the first five arms against the original run. These comparisons were chosen after seeing Short.

## 23 December, clarification after independent review

These details describe the program at [6896eae47](https://github.com/DenisSergeevitch/whales2human/tree/6896eae47817ed16b4a7ac4c79ecbba1d7e5fc31/experiments). The [first plan](https://github.com/DenisSergeevitch/whales2human/blob/850d9574cbdfa0cb1c486aa3934223a850538fc4/experiments/content-loss-plan.md) and all original scores stand.

1. **Dates and duplicates.** The [reader](content_data.py#L89-L114) groups by the first five characters of Tag. Ignore the raw Date string, including variant month spellings such as `02-מרץ-2015` and `02-03-2015` for sw061. Map the prefix to the ISO date in [deployments.csv](galapagos-ocean/extensions/dominica/deployments.csv) for the [encounter groups](content_test_review.py#L120-L135). Before choosing a tag, compare each eligible focal row against the full set of eligible focal rows on other tags with that prefix, across all REC values. For equal numbers of gaps with every absolute gap difference ≤ 0.002 s, **drop both copies**. Drop every row with such a match, even in a chain. No start-time proximity condition or first-copy exception.
2. **Donors.** Process retained records in lexical (Tag, REC) order, each side stably ordered by end. For each wearer record, list all donor **records** from other date prefixes with at least two nonwearer calls, preserving the record order. Sample uniformly from that list with replacement. In the reduced pool remove 2 March before building either list. Use the first start in donor *end order* as the anchor. For every donor start or end x, compute (x + insertion time) − anchor in that order. Begin at the minimum original start on either side and continue while insertion time is less than the maximum original end. Set the next insertion time to the last shifted end + 4 s. Remove shifted calls ending past the maximum and sort by end. Keep the original wearer.
3. **[Window](content_test.py#L155-L167).** Let n be the original recording's pair count. Sort the synthetic target starts from both directions, including ties. If there are fewer than n, keep the entire synthetic recording. Otherwise choose the right edge H uniformly by rank from n through the last rank (one-based). For the left edge use the latest call end L strictly before H that retains at least n pairs. Search the sorted list of ends from both sides by bisection, rebuilding pairs on calls with **end ≥ L and start ≤ H**. A call may straddle an edge. Keep all such calls, even if more than n pairs survive. Do not truncate the pair list. Skip zero-pair records. Use the same generator for successive donors and windows, then for planting, keys and the recording permutation in that order.
4. **[Projection](content_test.py#L80-L89).** Apply Gram–Schmidt within each row. For copy vector c and habit vector h let u = unit(c), v = unit(h − (h · u)u), with unit(x) = x / max(‖x‖, 1e−9). Subtract the projection onto u from the scaled row, then subtract the projection of that residual onto v. Use these same directions for every rotation. The own-transition counts use previous own type and target type on eligible pairs, adding the vector q to each row before normalizing.
5. **[Random streams](content_test.py#L295-L307).** The historical 200-draw replay continues the same `[20261222, i]` generator through planting, independent deletions (recording order, wearer first) and 99 rotations. Only the paired arms restart `[20261223, i]` for rotations, separately for each mask and each twin. For each turn use one vector of uniforms in recording order, nonwearer cue blocks then wearer cue blocks, with shift = floor(uniform × block size). Add the shift to each cue's position modulo its block size.

### Post hoc diagnostic specified before the additional draws

The [recount](https://github.com/DenisSergeevitch/whales2human/pull/1994#issuecomment-7994667752) reported about 867 pre-loss pairs versus 864, and different secondary contrasts without 2 March. Count shortfalls and any excess over n in all 1,000 original full and 400 reduced draws. Compare the original pair counts with the published draw means and print checkpoints for draw 10000. Quantify the alternative duplicate and projection readings separately.

For the reduced pool only, run **4,000 disjoint seed indices 20000–23999**, in ten consecutive blocks of 400. Keep the same two seed prefixes, donor rule, planting, masks and 99 turns. Compare planted Other minus Random, Short minus Targets and Both minus Random with the same paired intervals as above. Print every block and the pooled differences. These runs assess Monte Carlo variation under our implementation. They add no encounters and do not replace the original draws or decision.
