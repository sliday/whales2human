# Can reciprocal selection distinguish the new weak peaks from wrong minutes?

Post hoc follow-up. Hydroblindweak found 29 below-threshold
time agreements in May and zero in June. Hydromutual used normalized
spectra on a stronger B pool. #2155 calibrated waveform rejection
on 32 earlier masked strong links. Here test that frozen rule and
reciprocity on the newly eligible weak B pool.

Use all 638 A queries and the exact six B pools of hydroblindweak
without consulting clock or status. Score every candidate by its
maximum absolute Pearson correlation against the 480-sample A
waveform over the same 289 offsets. Use distance one minus that
maximum. In each direction require a unique closest candidate.
The reverse competition includes every A query. Compare reciprocal
top one against ranking all forward choices by relative distance
gap, (second minus best)/second, at the same reciprocal count
within each file. Split boundary ties evenly. Preserve the #2155
wave cutoff strictly above 0.2769037594651947 as an independent
fixed gate. Also inspect its intersection with reciprocity and
compare with highest forward gaps at that intersection's volume.
No new calibration.

Separately swap the two later B minutes in each device pair.
All wrong-minute issues are false for exact event retrieval.
Use both full lists and size-matched lists as in hydrodecoy.
For a list of n peaks retain zero-based chronological ranks
floor((j+0.5)n/m) for j=0..m−1 with m the smaller count for
that pair, both intact and swapped. Evaluate assigned B centers
using fixed ±144-frame timing after selection. Report offers,
refusals, distinct winners, agreements and losses by file and
date. Show below-threshold queries only as a secondary breakdown,
without reranking. All queries count even without a new time link.

Require more agreements than equal-volume gap on each date
for reciprocal selection to be useful and fewer issues on
replacement than intact pools of matching size. No population
or identity inference. A zero-output rule offers no evidence
of useful rejection.
