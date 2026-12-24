# [T-1533] Does the Map Task positive control depend on role direction?

Owner: @SeiOkami, with Codex. This is a pre-score plan for a reanalysis of already-scored human controls. It is exploratory and does not use new whale outcomes.

## Question and closest result

The frozen T-1533 content test found Map Task talkers in 97% of 200 confirmation samples of 897 pairs, and strangers in 3%. T-1533 notes that a shared task can produce structured dependence even when nobody answers the other. Does the positive-control sensitivity concentrate in one of the task's two speaker-role directions? A strong asymmetry would show that the Map Task hit rate depends on the task's asymmetric instruction and route-following structure. It would limit the control's use as evidence about generic reciprocal dialogue. This asks about pairwise response dependence conditional on role; it is not a permutation of first-word prevalence.

## Data, overlap, and roles

Use only the eight Map Task groups held out by T-1533: `q4ec`, `q6nc`, `q1nc`, `q3nc`, `q8ec`, `q2ec`, `q5nc`, and `q6ec`, with the same 64 conversations and the same group split. These groups and all their conversations were already used in the T-1533 human confirmation, so every result here is exploratory and no group is independent of that positive control. The source is HCRC Map Task NXT annotation archive v2.2, SHA-256 `d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416`, licensed CC BY-SA 4.0. Keep the archive outside Git and publish no transcript words, rows, or excerpts.

The source filename suffix defines `g` and `f` speakers. Target direction is the target speaker B: `g→f` means a `g` run is the last intervening cue and the next eligible target run is `f`; `f→g` is the reverse. Keep the two directions separate. Read only timed-unit elements with numeric start and end, end ≥ start, a nonempty lower-case `[a-z']` form, `punc` other than `true`, and `c` other than `.` or `CD`, matching T-1533. A run is consecutive words by one speaker joined when the next word begins less than 0.5 s after the prior word ends. Retain speakers with at least 20 runs. A pair requires a target run after the target's previous run by 0–30 s and at least one cue-side run ending strictly after that previous target end and no later than the new target start; use the last such cue-side run. Sort runs by end time before pairing, as in the T-1533 window sampler.

## Frozen matched comparison

Make the same 200 Map Task samples as T-1533's `map2` confirmation: use the exact 14-date S19A shape (897 total pairs, each recording segment at most 30 pairs), the same held-out group pool ordered by SHA-256 of `content-test` concatenated with group ID, and the same source/window sampler. Use `numpy.random.default_rng([20261222, i])` for sample indices `i=0..199`. Do not tune the symbol, model, or null to these outcomes. For every sample, derive the eligible cue-target events and count each role direction. Set `m` to the smaller direction count. With `numpy.random.default_rng([20261223, i])`, select exactly `m` events without replacement from each direction after sorting by group, conversation, and target time; ties use source filename then target run index. Require `m ≥ 250` and at least six of the eight held-out groups to contribute events in both directions. At least 180 of 200 samples must pass these coverage gates; otherwise the result is inconclusive.

For each matched direction separately, apply T-1533's frozen statistic unchanged: first word as label; nine most common labels plus `other`; ridge penalty 1; same last-two-target, previously-heard cue, pause, date and side predictors; same removal of copy and target-habit directions; same sum-of-squares score; circular cue-label turns within blocks of eight source-side calls; 99 null turns; and `p=(1+number of null scores at least the observed score)/100`. Derive the ten-symbol map from all runs in the sampled windows before the directional split, using T-1533's sample order, A/B order and `Counter.most_common(9)` tie handling. The direction-specific fit and table use only the matched events in that direction, while null turns use the original full source-side call blocks. Use a new `numpy.random.default_rng([20261224, i, d])` for each sample and direction, with `d=0` for `g→f` and `d=1` for `f→g`. A sample is a directional hit when its p-value is at most 0.05.

Report the hit shares `H(g→f)` and `H(f→g)` among coverage-passing samples, their signed and absolute difference in percentage points, and all 200 sample pair counts. Also repeat the complete summary eight times, leaving out one held-out group at a time. For each leave-one-group-out run, regenerate the 200 samples with the same 14-date shape, remaining seven groups in the same hash order, and the same sample and match seeds above. Set turn seeds to `numpy.random.default_rng([20261224, i, 2 + excluded_group_index, d])`, with excluded-group indices `0..7` in full hash order and direction index `d=0` for `g→f`, `d=1` for `f→g`. Treat repeated samples as Monte Carlo descriptions, not independent observations; the participant group is the uncertainty unit. Do not claim a population p-value from 200 samples.

## Interpretation fixed in advance

Evidence of strong role-direction dependence requires at least 180 eligible samples, an absolute full-sample hit-rate difference of at least 30 percentage points, and a same-signed difference in at least six of eight leave-one-group-out summaries, with median leave-one-out absolute difference at least 20 points. The higher direction and all group exclusions will be shown. This supports a task-role qualification of the positive control; it does not establish that task structure caused the asymmetry.

If both directions have hit rates at least 60% and differ by less than 20 points, report that the positive-control sensitivity appears robust to this role-direction check. Every other outcome is inconclusive about direction dependence. Failure of the coverage gate is also inconclusive. No outcome permits a new whale claim, a claim of generic language-like reciprocity, or biological replication.

The matched rival is the T-1533 within-source block-shift null applied separately by direction. It preserves each speaker's first-word sequence, timing, role and sampled task conversation while disrupting local cue-to-target alignment. A direction gap is consistent with task-structured role asymmetry, but the annotations do not measure route-progress state independently; this design cannot distinguish task progression from any other role-specific conversational process. The source's move labels are excluded because T-1533 identifies them as a context-informed ceiling.

## Reproduction

After the plan is reviewed, implement the smallest scorer and independent recount. The exact replay command will be:

```sh
python3 -I experiments/task_role_control.py --archive "$P/hcrcmaptask.nxtformatv2-2.zip" --samples 200 --turns 99
python3 -I experiments/task_role_control_check.py --archive "$P/hcrcmaptask.nxtformatv2-2.zip" --samples 200 --turns 99
```

Both commands must verify the archive SHA-256 before reading annotations. The checker will independently extract run times and role direction from the archive; it must reproduce eligible counts, matched sample sizes, hit shares, and the eight leave-one-group-out summaries. Do not score or execute these replay commands until the coordinator verifies the Draft PR for this plan.

## 23 December 2026 · Implementation details added after review

This note records the scored implementation and corrects the original plan where they differ. The plan above is preserved. [Independent review by @YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/2010#pullrequestreview-6480549633)

### Runs, windows and matching

1. Read the pinned archive's timed-unit XML files in filename order. Use direct child elements named `w` or `tu` and the punctuation and category filters above. Take `starttime` and `endtime`, falling back to `start` and `end` when absent or empty. Lowercase the text and strip characters outside `[a-z']`. Sort the retained entries by (start, end, cleaned word, ID) and group each speaker's entries into runs. The merge condition is next start minus the current run's latest end strictly below 0.5 s. Extend the end to the maximum end of all words in the run, and label the run with its first word. Keep speakers with at least 20 runs. Filename order makes the conversation order within each group lexical and the speaker order within each conversation `f`, then `g`.
2. In each window and for each target speaker B, use a stable end-time sort for both speakers. A target B run must start more than 0 and at most 30 s after the previous B run ends. Its cue is the last A run in end order with end strictly after the previous B end and **strictly before** the new B start. A cue ending exactly at the new B start is excluded. For the older-A predictor, use the last A run in the same window whose end is **at or before the previous B end**. This older A may overlap the previous B, and a tie at its end qualifies. The previous two B runs are taken from that window's B sequence. Missing older A or second-previous B is an all-zero indicator vector.
3. For each full sample index `i=0..199`, seed a new NumPy `default_rng([20261222, i])`. Concatenate fresh permutations of the held-out group indices in the hash order above until there are at least 14 entries. Assign one group to each of the 14 date slots from this list, in order. Draw the following window sizes in pairs, in the displayed order within each date slot (84 windows and 897 requested pairs).

   ```text
   22 16 2 18 7 6 14 13 13 7 3 30 14 30 30 30 30 30 30 30 4
   24 22 17
   5 5 3 1 3 1 18 24 30 4 8 5 6 13 12 2 8
   20 3 7 9 5 2 3 13 1 6 6
   6 1 3 2 8 8 13
   8 7
   17 2 28 3 4
   6 3 5 5 8 3
   12 8 7
   15 2
   11
   5 6
   11 1
   7 7
   ```

4. For each requested size `n`, draw a conversation index with `rng.integers(number_of_conversations)`, then a first-speaker slot with `rng.integers(2)`, both from the orders in step 1. The other speaker takes the second slot. Sort the eligible target start times from both speakers together, retaining ties. If there are fewer than `n`, retry from the conversation draw in the same group, up to 500 attempts total. Otherwise draw `i0=rng.integers(number_of_eligible_starts - n + 1)`. Use the start at zero-based index `i0+n-1` as the upper bound `hi`. Sort all run ends strictly below `hi` and binary search this list for the latest lower bound `lo` that retains at least `n` eligible pairs when both speakers are restricted to runs with end `≥ lo` and start `≤ hi`. The search starts with the lowest end as its lower index and the list length as its upper sentinel. An eligible count equal to `n` moves the lower index up. Recount pairs inside the accepted window. Several targets at the same upper boundary are kept if eligible.
5. Pool all runs for the symbol dictionary in sample window order, first-speaker slot then second-speaker slot, in end order within each slot. Use `Counter.most_common(9)` (ties by first occurrence) and map every remaining label to the tenth symbol. Order the event list by sample window, then target slot (first then second), then ascending target run index. The implementation uses this order for both role-direction candidate arrays. Count common group support before matching and apply the coverage gates above. With one fresh `default_rng([20261223, i])`, call `rng.choice(indices, m, replace=False)` first for target `f` and then for target `g`, and keep the returned order, including when the candidate array already has length `m`. This differs from the group/conversation/time sort specified above.

### Fit, table and null

- For each direction fit ridge once on the `m` matched events. Stack one-hot vectors for B's previous run, second-previous run and older A, then the natural logs of the two gaps plus 0.05 s (target start minus previous B end, and target start minus cue end). Finish with date-by-target-slot indicators in order `2*date + slot`, with two columns per date from zero through the largest date in the matched events. The target symbol is one-hot. With outcome matrix `Y` and predictor matrix `X`, solve `(XᵀX+I)W=XᵀY`, penalizing every column with weight 1. Subtract the column means from the residuals `Y−XW`.
- For target symbol `s`, set `q[s] = (number of matched B targets with symbol s)/m + 1/m`, without renormalizing. Sum centered residuals by heard label `h` and divide cell `(h,s)` by **`√((n_heard[h]+1) q[s])`**, where `n_heard[h]` is the heard count in the current observed or shifted alignment. The added heard count also defines the scale for unseen heard labels.
- For each label `h`, count matched transitions from B's previous-run symbol `h` to each target symbol `s`. Add `q[s]` to each target cell and normalize the row by its sum to get `P[s|h]`. From heard row `h` remove the copy direction `(1[s=h]−q[s])/√q[s]`, then B's usual next-symbol direction **`(P[s|h]−q[s])/√q[s]`**. Orthogonalize the latter against the normalized copy row before removing it. Normalize each direction by its Euclidean norm with a floor of `10⁻⁹`. Sum the squares of the remaining cells.
- Use the full source-run sequence within each accepted window to make null blocks, in the same sample window and target-slot order used for events. Each target slot contributes its opposite speaker's run blocks in end order, including blocks with no matched cue. Take blocks of eight runs, attaching a short remainder to the final block (one block if the sequence is shorter than eight). Score zero shifts first without a draw. For each of the 99 turns, draw `rng.random(number_of_blocks)` once in block order, multiply elementwise by block length and take the integer part. The new cue label is at the block start plus (cue's within-block index + shift) modulo block length. Hold the fit, habit directions, timings and all other labels fixed. Count a null score as large when it is at least the observed score minus `10⁻¹²`. Recompute the heard counts for each shift and use the same scale formula as for the observed score.
- Draw null shifts with a fresh `default_rng([20261224, i, d])` for each direction (`d=0` for `g→f`, `d=1` for `f→g`). In each leave-one-group-out replay remove the group before drawing sample windows, keep the remaining groups in order, and restart the sampling and matching generators at the same seeds above. Use `default_rng([20261224, i, 2 + j, d])` for its null shifts, with `j` the omitted group's zero-based index in full hash order. A leave-one-group-out gap enters the scorer's verdict only when at least 180 of its 200 samples pass coverage.

The scorer reconstructs the windows and fits the directional statistic. The supplied checker reads the score exports and checks the source digest, licence and role-file manifest, full-sample coverage and hit flags, and summary arithmetic. In the checker command, `--samples` names the full score CSV. To replay from the repository root, set `MAPTASK_ZIP` to the pinned archive in a writable private directory and `OUT` to an existing output directory.

```sh
python3 -BI experiments/task_role_control.py --archive "$MAPTASK_ZIP" --samples 200 --turns 99 --output "$OUT/full.csv" --loo-output "$OUT/loo.csv"
python3 -BI experiments/task_role_control_check.py --archive "$MAPTASK_ZIP" --turns 99 --samples "$OUT/full.csv" --loo "$OUT/loo.csv"
```
