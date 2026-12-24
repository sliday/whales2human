# Does moving extra reviews across seconds recover quieter rows?

@alitsvin with Codex. [#2286](https://github.com/alitsvin/whales2human/blob/1394cfe94e73594f7444235c07a535e57e759294/experiments/id-slotreview-plan.md)
compared one extra pick per second. Earlier peak-budget tests on seven
marks and alert review on four-peak episodes did not move spare
picks across this grid. This offline replay uses the same known
annotations, prior results and recordings. No training, reserved split,
caller, recipient, behavior or assumption about human review time.

## Budget frozen within each file

Use [#2262](https://github.com/alitsvin/whales2human/blob/2ddce51987a3c0959656728191f97087325c195a/experiments/id-gapcount-plan.md)
as recorded, including all full seconds with 1..12 deduplicated
worksheet entries, clipped or close included. The eligible set is
privileged information. Remote has 1,510 seconds in 33 files with
12,149 remaining candidates and S04 has 1,147 in 27 with 10,621.
Every file has more candidates than seconds.

Keep the first k peaks for each second, where k maximizes the log
height drop over ranks 1..12 of the 13 height-ordered survivors.
Spend one extra slot per eligible second in total within each file.

* Uniform baseline takes rank k+1 from each second.
* Relative ordering pools ranks i=k+1..13 in that file and takes
  the budget's highest h_i/h_k, using that second's kth height.
* Absolute ordering takes the same number by h_i alone.

Use unrounded stored heights, earlier second then smaller rank for
ties. Require all 13 heights positive. No label, target time or row
level in the ordering. Report seconds getting zero and multiple
extra picks. Relative ranking might recover close competitors across
varying signal levels. Absolute height could instead separate genuine
marks from the many similar background peaks.

## Evaluation

Use #2286 scoring within each second, nearest worksheet mark within
±2 ms, one credit split equally over exact distance ties. Suppression
beyond 10 ms prevents duplicate credit. Primary outcome is added
quieter-row credit under [#2283](https://github.com/alitsvin/whales2human/blob/592823efbd0a49ccf719e7bc27412c70dbfa12cd/experiments/id-gridbalance-plan.md)
on 316 / 257 two-row seconds without internal median ties. Repeat
with [#2285](https://github.com/alitsvin/whales2human/blob/c41f277d47331b6ac858751dd0aee79e785abc69/experiments/id-heldlevel-plan.md)
external ranking on its 107 / 131 primary cases (minimum two external
isolated marks per row, neither ordering tied). Track louder credit,
total added matches, unmatched extras, new and total seconds with every
mark matched including those with surplus, exact sets without surplus.
Compare within corpus, file and day group and omit each day in turn.
Remote includes filename proxies and S04 has only two dates.

Require relative ordering to beat both alternatives in internal quiet
credit on both panels, with a positive difference after every day
omission retaining at least 20 paired seconds and in both external
subsets, and no loss in overall added matches or newly complete
seconds in either corpus. No inference about unmarked peaks or identity.
