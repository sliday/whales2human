# Does a late 5R1 accuracy loss remain against an unchanged gallery?

Exploratory after pairnovel (62a193f1b), including inspection of its
date scores. [Calfseason](https://github.com/alitsvin/whales2human/blob/41191c2d05038c394c0735a714fb071007c2b64d/experiments/id-calfseason.md) froze S24G peer routing by year.
[#1360](../theories/failed/duration-shape.md) held out dates with
log templates. Here reuse pairnovel S01 known-name queries and test
the identical earlier gallery on two distinct periods. Local search.

Keep every single-unit positive four-digit five-click 5R1 label with
positive duration and gaps at four decimals, removing same-day gap
copies across the file. Average daily means of gap shares on strictly
previous dates. Nearest Euclidean forced choice (split ties within
1e-12 squared cost) and #2333 (unique winner, at least two candidates,
strict half nearest-rival separation). Report within supplied unit
and globally, before 2011 vs later, by name, unit and date, separating
singletons, missing names and competitive known names.

For each early competitive known ID-day freeze its exact roster and
templates before that day. Compare those early calls with every
post-2010 day for the same ID and unit under that freeze. Retain all
such early anchors. Average calls within date, date combinations
within ID and IDs equally. Report single ID omissions. Show selection
from all known to competitive to shared IDs and equal weights.
Without common support leave the comparison empty.

On these identical late calls vary updating earlier incumbents and
adding all subsequent names independently (four combinations).
Separately freeze at end 2010 for all later known names then enrolled
and repeat this decomposition. Never evaluate early calls with the
end-2010 snapshot. New names retain their then-current templates.
No target-day updates. Show hits, errors and abstentions. Divergent
ID signs or very few shared names preclude a general drift inference.
No physical identity claim. Run
`python3 -IB experiments/id_pairdrift.py ../inputs`.
