# Does one planted train survive each gain increase?

Read-only audit of @yesetsissenov's #1857 at
e58f251788759d6118959f4e68bd093876fbbdf1. The source reports recovery
rates at each level. Here follow every matched planting across levels
and compare its path with all possible within-planting orderings.
This uses adeon-trains/planted.csv, not the synthetic spacing plants.

Source review before outcomes: adeon_trains_quality.py laid() loads
host and donor, selects sample positions, taper, scale and direction
once. Each level starts from a fresh host copy. Only a multiplicative
gain on the same tapered multichannel donor cuts changes. This also
amplifies background inside donor cuts. The detector and tracker run
again. No original code will be executed. The table contains 150
unique hosts on 42 dates and 92 source trains in 66 donor recordings
on 20 dates. Host, donor, train, laid count and host context fields
are constant across each 12/15/18/22/26 dB quintet.

Primary reversal is a strict increase in found_clicks accompanied
by a strict decrease in recorded share over one adjacent level step.
Use exact published thousandths, zero when no qualifying train.
Report count and fraction among found increases and number of
plantings ever reversing, with a sensitivity requiring ≥0.05 drop.
Also tabulate gains/losses/ties in detection and share, zero to
positive pieces and back, one to multiple and reverse, wrong echo
flags and entry/exit. Echo is for the longest qualifying fragment
only. Separate untested, absent and tested non-echo. No continuity
of fragment IDs is observed.

For every outcome compare observed paths against mean counts over
all 120 permutations of each intact quintet (move whole rows,
not columns), and fraction of fully nondecreasing detection and
share paths. This describes order relative to arbitrary sequencing,
not randomized gain assignment or evidence of independent trials.
Also compare the first and last levels. Report raw counts, equal
donor train then donor file then donor date weighting, separately
equal host date weighting, and reversal sensitivity when each
calendar date is removed from either role. Require at least one
large reversal on three donor and three host dates surviving every
date omission with at least one event to call the pattern repeated.
Interpretation limited to the detector and selected loud donors.
