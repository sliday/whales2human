# How many distinct recording components support the gallery veto?

Local post hoc dependency audit. Galleryjack retained 24 correct
natural calls on one day and one error elsewhere. Its fixed-volume
gap control tied on total hits. #2141 reweighted open-set decisions
and #2144 found shared input windows on a different PCM clock.
Here keep the original galleryjack training, queries, candidates
and decisions. Use the #2144 anchor table's 173 components for
scoring. Check how many calls and components remain after removing
all query components touching any repeated anchor window anywhere
in that table. This is not a training purge.

For natural queries and single-name masks separately, give each
component total weight one within a date and mask. All clips
including refusals share this mass equally. As an alternative
retain just the lowest numeric clip ID in each component, before
any score, label, mask or issue is observed. Report ordinary clip
counts as a reference. Repeat all three on the remaining components.

For each panel, filter and weighting, compare the frozen veto to
the original .80 calls selected by gap within each date and mask
to exactly the veto's new output mass. Allocate a tied boundary
proportionally, including fractional last votes. Count query mass,
outputs, hits, wrong enrolled, hidden and other absent, distinct
contributing components and date omissions. Show original retained
hits by component. Mask reuse is not independent. With one date
already accounting for all retained natural hits, limit this to
descriptive dependency, with no tuning, training or new claim.
