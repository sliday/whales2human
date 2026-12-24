# Can different A tracks reuse one B event in weakarray?

Local dependency audit. #1600 removed repeated track links and
lagtag required unique seed support in a different grid. Here
measure actual conflicts among late A event predictions under
the frozen weakarray timings and remove every affected query
before re-averaging the existing contrasts. No new scores.

Compare all A queries from the same B file, even across blocks,
before excluding other-track cases or testing controls. Identify
identical A sample indices, identical predicted B centers, overlap
of inclusive ±160-frame target intervals (distance ≤320), and
overlap of any potentially compared 160-sample B cuts (centers
less than 480 frames apart). Count common B SW times across
all tracks and common #1622 ungrouped peak times in both gates.
Also count repeated nearest times per stream within 160 frames,
breaking ties earlier, and report how many conflict pairs involve
different A tracks. Use sample times within recording as event
keys. No comparisons between unrelated files.

If conflicts exist remove all endpoints of the union of these
conditions across the full windows, including cut overlap and
duplicate A times. Recount retained weakarray missing and
positive contrasts, plus weakassign ungrouped held-channel
contrasts. Keep shifted comparisons intact. Summarize transfer
and clock screen separately, also the [11.02,13) guard, with
original query and equal block, file and date weighting.
Report conflict-free support and date omissions. If no conflicts
stop after support. Distinct sample windows cannot establish
independent encounters, unique sources or species.
