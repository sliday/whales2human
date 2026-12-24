# Does cautious feedback help on later days?

Exploratory after #1754, #1802 and #1814 on their same S01/S07 clips.
#1570 tested feedback within tracks. #1968 varied prior weight for
within-tag reconstruction. Here the acoustic reference for a name
can change only after a whole date. #1932 and #2025 tested reference
counts and clip index. Neither enters our decisions.

Freeze the four Jan 23 2005 labels from #1754 (78 clips). Use all 153
later clips through March 2, including 16 of unseen 5130. Apply final
state to #1754's 13 Feb 15 2007 absences per channel without updating.
Each view repeats the same event. No independent localization or
recipient inference. At clip end compute cost to each reference as
log(1 + absolute strongest lag difference in samples) plus two
1 minus centered cosine distances on autocorrelation x9..38 and
cepstrum c0..29 (zero norm maps to zero). Start with median cost
per name. Freeze a radius per name at the nearest-rank 90th percentile
of its enrollment members' median costs to all other members.

Unique lowest cost wins forced choice. Issue only if best <= radius
and runner-up minus best >= 0.25 cost units. Update only issued clips
with #1407 odd/even peak difference <=4.41 samples, a stability proxy
rather than signal-to-noise. For each name with eligible updates on
a day blend 75% previous cost function with 25% mean distance to those
new clips. No updates inside a date. Keep radius fixed. Later labels
are hidden except for reporting and the explicit oracle control.

Compare frozen, all unique winners, confidence only, stability only,
both (primary), and true enrolled labels on stable clips with no
confidence requirement. Report update contamination including outsiders.
Rerun from day one with each name absent and all its later queries
still present. Count issues on that missing name. Repeat frozen and
both after removing #1754 exact-overlap flags from enrollment and
queries. Check predictions under hidden future labels and within-day
row reversal. No hyperparameter search.

Primary equal-date forced accuracy on known labels Feb 1 through Mar 2
(exclude Jan 26 warmup only). Require ≥3 percentage points over frozen,
positive after omitting each evaluation date from the mean and no loss
of total correct selective names or increase in wrong selective names,
masked issues or natural false calls per panel over all later queries.
Report counts by date and name. Days share histories. A failed gate
or dependence on one day rejects this rule for deployment.

2026-12-23 before scoring. The gap comes from id_pulse.py (#1399,
used by #1407). Earlier reference to #1407 describes reuse. No change
to the split or cutoff.
