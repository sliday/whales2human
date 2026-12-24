# Are two new enrolled errors specific to removal of collision endpoints?

Exploratory @alitsvin / Codex. pcmpurge 0a4914062 on the same #2221
231 S07 crops found two new .80 agreement errors on 5561 when both
sides of 13 unavoidable collisions left historical fits. #2144 used
fixed cuts and held-date verification. Markfit and markdrop examined
64 ambiguous detections and forced reranking. Test whether loss of
26 historical examples alone, conditional on their date and name,
frequently produces at least two enrolled errors. No new encounters,
source, listener or behavioral inference.

Use the 144 fixed natural slots from pcmpurge (including flagged
queries), January 23 and 26 2005 seeds, test February 1, 2, 3,
7, 17, 18 and March 2 using only strictly earlier dates. Keep the
original #2141 components, features and all #2221 all-prior settings
in [the frozen refit plan](../../research-id-pcmpurge/experiments/id-pcmpurge-plan.md)
and #2221 code 0e77beb33. Reproduce intact and 26 endpoint results.
Use tied optional_drop in pcmexclusive b7944d50e to define targets.

Following markdrop draw 199 masks per condition using NumPy default_rng
seeds 26341 and 26342. In ascending (date, label, category) order draw
uniformly without replacement from clips in feature order, exact counts
of target deletions per stratum. Include targets in the pool and reuse
each map across dates. Primary category constant. Secondary uses original
component status (singleton, multi-clip single name, multiple names).
Count possible and sampled masks and distinct histories. Show minimum
overlap with target deletions per cell and how often the same errors
on 213 and 219 occur together. Report every observed count of enrolled
agreement errors, their mean and fraction >=2, plus agreement hits,
newcomer errors and forced rerank hits, both total and dropping each
test date from totals. A fraction >=.05 under either control defeats
a descriptive rarity claim. No significance inference. Report failed
support explicitly. Both controls condition on retrospective labels.
