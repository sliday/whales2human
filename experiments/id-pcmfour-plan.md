# Which February 2 exclusions allow errors on clips 213 and 219?

Exploratory @alitsvin / Codex check after pcmpurge 0a4914062
and pcmplacebo 71ce4f097. Both errors on 5561 were seen on February 3
in the full 26 deletion fit. Four removals are forced under component
category matching. Markinfluence varied January 23 components,
markgallery removed nonfinalists and pcmoffers varied galleries at
fixed fits. Here test whether those four removals alone reproduce
both errors and whether deleting the other 22 alone does too.
Sufficiency fails if either call differs from the full erroneous pair.
Necessity as a group fails if both errors persist without any of the four.

Use [pcmpurge's exact fit and scoring rules](../../research-id-pcmpurge/experiments/id-pcmpurge-plan.md)
and original #2221 all-prior implementation 0e77beb33. Keep all 144
natural queries, features and original #2141 components fixed.
History starts January 23 and 26 2005 and expands strictly before
each of February 1, 2, 3, 7, 17, 18 and March 2. Intervene only on
history in both fits and the gallery. Enumerate every subset of
197, 200 (5561), 207, 208 (5130) crossed with deleting none or all
of the other 22 tied optional_drop clips from pcmexclusive. This
includes intact, four, other 22 and 26. Report actual prior counts,
failed support, agreement hits, enrolled errors, newcomer errors,
abstentions and forced hits by day and total. For 213 and 219 trace
top two, leader score >=.80, direct probability for larger ID,
agreement, and minimal sufficient subsets in each background.
Check against intact and 26 reference outputs. Subsets reuse the
same encounters and need not be collision free. This is a catalogue
decision audit with no emitter or behavioral inference.
