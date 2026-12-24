# What changes when the earlier date supplies the entire roster?

Exploratory extension of pairblind (0640ea666) and contextpairs
(a697c1e91). [#1275](../theories/current/caller-by-type.md) and
[#1360](../theories/failed/duration-shape.md) used other-day histories.
[Calfarrival](https://github.com/alitsvin/whales2human/blob/41191c2d05038c394c0735a714fb071007c2b64d/experiments/id-calfarrival.md) pooled all earlier dates and markdistractor
removed audio finalists' competitors. Here expand each binary S24G
comparison in place and then remove return-based selection. Local
novelty search only.

Use pairblind four-digit positive IDs, 3–10 clicks, known non-NOISE
type, positive duration and gaps at four decimals, removing same-date
gap copies across the full sheet. For every unit/type/count and two
dates train solely on the earlier date. Keep every earlier name
irrespective of later presence. Use Euclidean distances to mean
gap shares or mean recorded duration. Split forced ties within 1e-12
squared cost. Apply #2333 separately, requiring two candidates and a
unique winner strictly inside half its nearest rival distance.

1. Reproduce the 42 pairblind cells and compare only roster size
on their same targets. Balance names, cells within late dates and dates.
Separate expanded cells. Repeat with the gate.
2. On every date pair with two or more earlier candidates evaluate
every eligible later ID once per cell. Separate present and absent
names and flag first raw S24G dates among absent. Report counts and
equally weighted name, cell and later date averages. Reused calls
are exposures. Report three-or-more candidate support. Include U 5R1
separately. Drop each date in either role. For ID omissions remove
both queries and templates and recheck two-candidate eligibility,
dropping binary cells involving that ID. Mark empty results. No tuning
or biological inference.

Run `python3 -IB experiments/id_pairthird.py ../inputs`.
