# Does interval agreement add to supplied catalogue categories?

Exploratory for @alitsvin after audioanchor a4eb607a1 found all
ten hits and clip 97 coded 5-NOISE. [Pairtiming](id-pairtiming.md)
used type alone for forced binary choice. [Pairviews](id-pairviews.md)
restricted acoustic references. Audiotiming and audiosingle tested
count-only agreement. Here keep #1802 adjusted 23 January gallery
offers fixed and condition on the manual annotation.

* Audit intact, omitted, outsiders separately. Preserve original
  full same-count support and median Euclidean share votes (unique
  to 1e-12). Compare compatibility (winner has that category and
  count), and unique highest reference count for that category.
  Also check same-category medians only where the winner and at
  least one rival have actual matching references. Report losses
  and how many correct-label opportunities have a matching rival.
  A restricted contest cannot stand for complete roster coverage.
* Permute query shapes within date/count/category over all later
  clips, including refusals. Keep all offers, masks, category,
  January references and outcomes fixed. Use each 2007 channel
  separately. Calculate exact expected retained hits and errors
  and permutation variance per cell from the assignment matrix,
  then sum over cells. Count dates where the total can change
  separately from dates containing multiple ID labels. Use each
  query once per outcome, applying that query's own roster to all
  donor shapes. No shuffling of names or cross-day references.
* Separately enumerate the eleven choices of one 5-NOISE shape
  for 5703 among January examples. Leave ten for 5561 and every
  other annotation unchanged. Report retention of the selected ten
  and false agreements across all offers. Under masks never import
  a hidden label, so this swap requires both labels available.
* Exclude NOISE from both timing references and queries and
  repeat. Report loss of complete support separately from smaller
  contests. Acoustic evidence remains frozen throughout. No
  threshold fitting, field availability or independent trials.

Run `python3 -IB experiments/id_audionoise.py ../inputs`.
