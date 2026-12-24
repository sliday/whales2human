# How often could a perfect four-peak selector rescue naming?

Local exploratory follow-up. #2296 found 20 seconds with a clean
two-plus-two subset among the top 13, including 13 with both labels
seen earlier. #2299 found no exact full-grid assignment on the first
four. Namecomb varied isolated anchors with both names and grouping
given. Here supply every admissible four-peak subset, without any
labels or partition in the scoring rule. This deliberately uses
annotations for eligibility and hindsight for an upper bound.

Keep #2296's 257 complete seconds, PCM unions and 13 frozen ranks.
Require exactly two original names. For each, take all two-element
subsets of the uniquely matched clean peaks for that name (nearest
within 88 frames in the same second, excluding repeated and
nonisolated windows as in namedaypool). Cross these choices and
require four full real [-88,353) cuts in the union, with no padding
or replacement. Record support loss before scoring. Use height rank
as input order, with no grouping or assignment hints. No additional
pruning. Do not select by earlier outcomes.

Apply the fixed namepipeline rules, summed absolute two-mark lag
distances over all three partitions and ordered distinct past names,
or an RMS split followed by the same naming. Use strictly earlier
component-median references, excluding clips touching any duplicated
window. Refuse all ties or fewer than two labels. Both names in the
actual earlier gallery define primary support. Describe missing-name
cases separately even if other labels could be issued.

For each second and model count exact, incorrect and refused quartets,
including wrong splits and wrong names on correct splits. Report
fraction of supported seconds with at least one exact quartet,
fraction correct under uniform quartet choice within second, and
any wrong and any refusal. Also report by day, pair and equal
component weights. All 257 seconds form the grid denominator for the
annotation-constrained maximum. Do not count dependent combinations
as separate evidence. No success on any quartet rules out selection
alone for that second under the fixed rule. Any success is an oracle
opportunity only. No independence, detection or identity claim.
