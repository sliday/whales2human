# Does a query's historical background similarity explain persistent preference?

Exploratory follow-up for @alitsvin on #2540's 2005 clips. Audiofavored
c7ceac3eb found a fixed favorite in 62.94% of balanced reciprocal
comparisons. Pcmfree and pairmodal center each vector across lags.
Pcmhub requires mutual selection, pcmcenter subtracts a candidate's
usual fitted logit and cohortnorm uses a rival. Here subtract the
query's mean cosine to other historical labels, independently of
current test labels. It cannot change a within-query winner or gap.

Use frozen audioabsent d9db9feeb duration and unmixed comparisons
and the 1,697 duration reciprocal joins of audiolabelbias 2cc1a071f
under its [plan](id-audiohub-parent.md). The latter have no unmixed
support. Retain the same queries and earlier gallery clips. Use
#1754 unit-normalized x9–38 profiles. For each query subtract from
its maximum reference cosine the mean cosine over all strictly
earlier eligible background components, averaging clips equally
inside each component and components equally. Use the same bank
for both queries. Exclude every name of the two gallery references
(or all three references together in reciprocal tests), all their
#2534 components and both query components. Do not remove historical
examples by the actual query labels. The historical bank can include
an outsider's name. Audit that exposure only after scoring.

Require the d85428cce archive 2 ms mask, at least four #2144 marks
spaced successively ≥486 samples, unmixed components and no endpoint
of a cross-label exact or partial #2144 window overlap in the
background. Use all categories to measure general similarity.
Also audit a fixed restriction to the gallery's exact S01 type,
annotated and detected counts to check for dependence on unrelated
rhythms. No minimum beyond one component. Record names and components
available and absence. Never relax either bank. For each label or
day exclusion remove all affected tests in any role and rebuild the
historical background without that label or day.

Score member higher than outsider, half ties within 1e-12. Average
equally by earlier pair within query day then by date. Also show
common-winner correct and wrong strata. For reciprocal comparisons
record both correct switches, reverse errors, fixed preference and
ties separately. Average reference triples per exact query pair,
then pairs equally per day, then equal dates. Compare with unadjusted
scores on identical support. Record date and label deletions and
maximum simultaneous PCM-disjoint test dates. Require two disjoint
query dates in a panel for interpretation. A helpful correction
should increase membership ranking and correct switches and reduce
favorites without increasing reverse errors under each supported
omission. Flag empty support. No causal, listener or source claim.
