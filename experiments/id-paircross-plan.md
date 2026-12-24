# Does U 5R1 transfer between catalogue releases?

Exploratory local check for @alitsvin after #2510 contextpairs,
contextperm and pairblind. [#1201](id-verification.md) pooled both
late names and contextpairs compared its dense pooled panels.
[Calftransfer](https://github.com/alitsvin/whales2human/blob/41191c2d05038c394c0735a714fb071007c2b64d/experiments/id-calftransfer.md) changed type partitions in cumulative gated
prediction. Here compare single late pairs and separate decisions on
exact overlaps and each whole release. No independent replication.

Use every S01 and S24G date. Focus strictly on 5R1 with five clicks.
Audit both directions from each release's five-click 5R1 records to
the other including unmatched, ambiguous and noise. Match unique
day, count, duration and all nine gaps at four decimals as in
[#1950](caller-truth-screen.md). Require absolute raw discrepancies
at most 1e-12 for common support. Use unit mapping ADFJNRTUV and
uppercase supplied codes. Tabulate unit, type and ID agreement
before and after selection. Remove same-date gap copies before any
label filter in each archive. Require positive duration and gaps,
a single alphabetic unit and positive four-digit name. Compare
strict intersection with identical unit, type and ID using each
side's numbers, versus full native panels at four decimals.

Replay #2510 using two names on each of two shared dates within
unit. Match all cross-name late singles to earlier mean gap shares
or earlier mean duration by lower total squared distance. Also score
each call separately with equal name weights. Split ties at 1e-12
squared cost. Average cells by later date then dates equally.
Report ID pairs, units, dates and coverage, excluding 5562/6058
together and excluding both names entirely. Tabulate all available
five-click 5R1 names and shared dates even without paired support.
The lead fails to transfer if shape trails duration on either full
U panel. A new disjoint comparison needs two shared dates free of both
names. Reused calls cannot validate physical attribution.

Run `python3 -IB experiments/id_paircross.py ../inputs`.
