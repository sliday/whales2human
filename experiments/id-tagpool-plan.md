# Local transfer of #2287 peak allocation to one stereo deployment

Development audit after #2280, #2284 and #2288. Their role-imbalance
results, the k+1 mixed-second control and the ceiling at 13 are known.
#2287 used S04 and Remote file budgets. Here treat one tag deployment
as a single pool per channel. This tests a different recording from
those corpora but reuses sw061b and depends on selected crop coverage.

Start with all 139 eligible whole seconds of #2280 and preserve the
first k picks. Before reading roles or target offsets allocate exactly
one extra slot per retained second in aggregate. Uniform takes rank
k+1 each. Absolute takes the largest heights among all remaining
ranks through 13 pooled across the deployment. Relative uses h_i/h_k.
Earlier second then lower rank breaks ties. Use channels separately.
Freeze these choices and repeat allocation from scratch excluding
each of the five #2280 clusters in turn, reducing the budget to the
remaining seconds. No tuning or use of roles, mark counts or matching
information to choose any additional rank.

After selection credit the nearest same-second worksheet mark within
240 samples, equal split on ties. Show additions, unmatched proposals,
Focal 0 and Focal 1 gains restricted to #2284 mixed seconds, and
joint two-mark minimum per role relative to worksheet opportunity.
Report original and new coverage. Quantify concentration via number
of seconds and clips receiving additions, maximum slots per second
and per chosen clip, and per-cluster usage. Inspect whether absolute
beats each comparator on added hits and Focal 0 gains on both
channels after all exclusions. This is offline proposal accounting.
The channels are linked, and worksheet roles cannot establish sources.
