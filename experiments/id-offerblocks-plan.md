# How much evidence remains after keeping repeated calls together?

Exploratory local study for @alitsvin. Offerslots (d9226c8d3)
identified four variable cells, three dominated by 5562. Outcomes
and support are already known. [#1275](../theories/current/caller-by-type.md)
permuted whole name blocks for held-date classifiers. Here freeze
chronological offers and all refusals, center each reassignment
against its own mobile-slot expectation and constrain repeated
participants across dates.

Use exactly those four date/unit/type/count cells from offerslots
and the pinned offerstable (97fd94db4) queries. Keep sound events
and predictions fixed. As in #1275 permute entire true-ID blocks
among names present and enrolled on that date in that cell. Never
invent a block for an absent historical name. No within-day order.
Evaluate every permutation product separately by date and require
a single bijection on recorded IDs across dates as a second check,
preserving each date's present roster. Include identity and show
the consistent swaps explicitly. No refitting later labels.

Statistic is summed hits minus the sum within cells of each
suggestion count times its reassigned true count divided by all
queries in that cell. Recompute this expectation on each allocation
using exact fractions. Also show equal-cell mean excess per query.
Report inclusive upper ranks for all, U, F, individual dates and
each date omission. Count distinct labels, date blocks, possible
mappings and unique score values. Repeats and receiver conditions
limit independence. No biological claim.

Run `python3 -IB experiments/id_offerblocks.py experiments/id-offerstable-queries.csv experiments/id-offerslots-cells.csv`.
