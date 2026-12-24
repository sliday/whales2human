# Can the same acoustic comparisons test date-specific label alignment?

Exploratory post-score identifiability check for @alitsvin. Same 2005
S07 encounters and labels as audiolink 10b8baa60 with audioscreen
d85428cce (229 retained clips). Audiobalance varied disjoint packs,
audioassignment forces two different answers, offerblocks permuted
timing labels for suggestions. None asks whether date-by-label
permutations can keep the *same* admissible acoustic trials. The 2,656
screened trials and previously reported unscreened scores are known.
Stable block or recording differences could suffice without any
specific matching of individual calls. No listener or behavior target.

Take every retained clip and permute its catalogue label jointly
with all same-label clips of that calendar day, bijectively among
that day's represented labels. One mapping per date for all roles.
Never break a cluster or randomize individual clips. Freeze time,
type, PCM components, marks, level, profile and durations. Reconstruct
all later queries and unordered earlier competing pairs, including
those failing only the name condition. Follow audiolink. All three
clips must have at least four detections spaced at least 486 samples
apart, equal detected and annotated counts across clips respectively,
three distinct PCM components, same category excluding empty, 0,
na and unknown case insensitively, and max/min duration ≤1.10.
Both references from one earlier date and different labels.

Keep permutations if and only if membership of the query label in
the two earlier labels stays the same for every such comparison.
Count assignments, distinct vectors of correct sides, movable trials,
and the weaker bound conditioning only on originally admitted triples.
Enumerate admissible daily bijections exactly with pairwise date
constraints. Same earlier label pair and date and same query block
share one orientation. If no orientation changes or exchangeability
cannot be supported, stop at feasibility. Otherwise use uniform
conditional block relabeling, half ties as in audiolink, reversing
credits on swaps. Compare profile and profile minus level upper
tails inclusive with original equal weights by query date, label,
query, earlier date × rival, then exemplars. Conditioning preserves
these partitions. Uniformity requires exchangeable catalogue labels
within each date given the roster and eligibility graph, including
independence from recording paths. Without that assumption, even
many assignments cannot establish an identity effect. This test
cannot separate within-block variation from stable block differences.
