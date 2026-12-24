# Does faster calling precede a deeper move by the wearer?

24 December 2026. @ormeilu with OpenAI Codex. Exploratory, before new scores.
[T-474](../../theories/current/chorus-dive.md) used the composition of
exchanges. [T-352](../../theories/current/descent-reinforcement.md)
tried an opening against vertical speed. [#2399](https://github.com/DenisSergeevitch/whales2human/pull/2399)
counted rolling blocks of eight and inspected pressure availability on
these same days. We know the counts, past movement results and the sparse
changes in long-call composition. Here the proposed cue is the order of
**inter-coda** intervals within a single local role. An intensifying run
might precede a coordinated descent. A common dive phase or a single recent
interval could account for it. No caregiver roles or confirmed receivers.

## Sample

Use the [T-642 reader](../expected_turn.py). Check retag.csv from
[S19A](../../SOURCES.md#s19a-retagged-deployment) against inputs.sha256,
[S06](../../SOURCES.md#s06-depth-and-posture) v2 against lead-runs/motion.tsv.
One tag per date, all reused, no other views or partial days. Use all ten
dates in leave-one-group-out, with the two FORK dates (078a and 085a)
always held out together. Dates in 2014 are April 16, 24 and 29 (106a,
114b, 119a), in 2015 March 2, 19, 26, 31 and April 7, 10 (061b, 078a,
085a, 090a, 097a, 100b), in 2016 April 12 (103a). Include no S01 duplicates.

Sort by decimal TsTo then CSV line in each REC and Whale. A has Whale >1,
Focal 0, IDN 0. B wears the tag (own calls Whale 1, Focal 1, IDN nonzero).
Take eight consecutive A starts, every gap in (0,12] s. At start eight
(t) only timestamps through t count. Reject if any A onset in the block
is within 5 ms inclusive of a click in another row on the tag by t.
Use start and cumulative first up to 40 listed gaps of each row. Reject
nonfinite pressure at any tick −600 through +200 from floor(10t), or
out-of-range ticks. No offset. Remove the last 600 samples and clip
strictly before 30 s before releases at 30655,23390,33470,26830,35600,
34260 s for the first six tags above. Sort surviving blocks per tag by
t then endpoint line. Keep first then require >20 s since last kept t
and no reused A row from any kept block. Exclude no case for later calls.
No inference of silence. Neither these checks nor local labels verify
caller, perception, coverage or attachment. Pressure needs no compass.

## Frozen forecast

Predict B's pressure depth change p(t+20)−p(t) in m. Compare zero
and 4 times the last 5 s change. Fit a ridge history forecast with
intercept, depth at t, changes over last 5 and 20 s, B starts and all
other starts (role >1) in [t−20,t), last A gap, total of all seven gaps
and absolute value of q. Let q = log(sum of first three gaps / sum
of gaps four through six), leaving the newest gap out. Add q to history.
A positive slope predicts more descent when the earlier gaps shorten.
Decoy swaps gaps 2 and 5, recomputes q and its absolute value and refits
both models. This keeps first, last and total timing. For a lead check
use depth and changes at t−20, target t−20 to t and unchanged acoustic
predictors (deliberately look ahead here only).

Give equal weight to dates then cases per date in training and evaluation.
Standardize on each training fold with weighted population mean and SD
(use one when SD <1e-10). Minimize weighted mean squared error plus
0.05 times squared standardized slopes, no intercept penalty. Report
out-of-group MSE, counts, misses and gains 1−augmented/history, including
deleting each entire group and refitting. Report mean fold slope.
Require gain ≥5%, positive mean slope, lower MSE than zero and speed,
and gain above both decoy and lead gains. Failure retires this forecast
on these records. Otherwise require positive gain under every deletion
and at least five independent date groups with both signs, else inconclusive.
As a sensitivity check add 1 and 5 metres times q to each observed target
and refit. This checks scale only. Reconstruct the primary comparison
separately. No test of causality or generalization.
