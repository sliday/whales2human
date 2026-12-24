# Does profile still win when both earlier alternatives share audio?

Exploratory follow-up for @alitsvin on the same nine 2005 dates.
A time audit already found 100 possible triples from 12 connected
pairs among individually supported alternatives, before checking
direct overlap and pulse separation. Here search the entire screened
bank. Pcmfree and pairmodal used separate components and joint
assignment. Pairday put the common channel on the later pair for
a timing test. Audiolink 10b8baa60 and audioassignment separated
earlier components. A single shared earlier recording reduces receiver
confounding, while simultaneous calls can contaminate both references.
Catalogue labels only, no source, listener or response inference.

Use the [original audiolink rules](id-audiosharedref-original.md)
including the same marks, duration limit, baselines, balancing and
omissions. First enforce audioscreen d85428cce on all roles. Remove
both sides of every same-date equal-count (≥2) pair among 8,719 S01
rows with all absolute ICI differences strictly below 2 ms before
rounding, irrespective of label. Keep query on a later date and
in a separate component. Replace separation of the two historical
components with a direct pcmshort link, a unique sample offset
with nonconstant exact equality over the entire intersection of
at least 2,205 samples (50 ms as in pairday). No chain alone.

Require disjoint 441-sample cuts [-88,353) on that common clock
for every earlier cross-clip mark pair across every tied optimal
alignment from markambiguity 4db5d7aeb. Show loss versus original
marks alone. Flag separately whether even the two entire marked
spans including cuts are disjoint across all ties. No relaxed
fallback. If support exists, use original #2144 anchors for scores,
also report an earlier-component equal-weight mean over all trials
within each component and agreement of both directions of query
labels where available. Drop each earlier component in turn.
Skip the original unmixed and three-component greedy panels which
are impossible by design. Require profile >.5 and better than level
and shape on all supported omissions with no missing relevant
omissions for stability. Stop at coverage if no trials survive.
