# T02 · Relative pace across changes of coda type

@Nafarion with OpenAI Codex · 2026-12-22 · exploratory.
Closest [#1389](../../theories/current/coda-1389.md) and [#1440](../../theories/current/coda-1440.md)
share dialogue material (the motivating comparison in #1440, not its extra day).
On the seven spent development encounters dm106,114,119,061,078,085,090
from [the register](../../tools/encounters.csv), ask whether the magnitude of
the within-pair ratio survives a type switch after dividing out typical type
pace, which a persistent duration rank alone cannot guarantee.
Use S19A 106a 114b 119b 061b 078a 085a 090a as in #1637 and S01 only
to restore sections. No unseen tests, listener assignment or hearing inference.
Zero gaps collapse. Drop the same three incomplete REC as #1637.

Pace is mean interclick interval divided by median for (guy type, effective
count) on the other six dates, requiring 10 examples. Use log pace.
Split each REC into consecutive two-row pairs from the start, then offset
one as a sensitivity. Keep roles 1 and 2 once each, starts separated by
over 2 ms but at most 8 s. Never bridge failed pairs. Adjacent pairs must
finish the earlier pair before either later start, with last to first onset
gap at most 8 s. Issue at later end. Conditional on subsequent eligible pairs.
Cap at first three eligible cases per REC per test, equal weight per date.
Also cap one, omit 061b and drop within-pair overlaps.

1. On any named type switch by either role, forecast next log ratio
(role 2 minus 1) by repeating current ratio vs zero. Compare absolute
errors, rank agreement and half-size forecast. Report unchanged separately.
2. After a sign reversal between two pairs, does the new sign persist on
the third? Compare to reversion. Require absolute ratios in the first two
pairs above log(1.02), split outcome ties.
3. After one role moves by at least a factor of 1.10 from its prior pace
and the other stays within factor 1.05, count a shared transition if both
move in that direction by at least 1.10 from the baseline on the next pair.
Report initiating role and first occurrence over three subsequent complete
pairs where available. This addresses series pace, not between-series delay.

Strong alternative is individual fluctuation around type and role means.
Shuffle normalized values within REC, role, type and count independently
499 times (seed 1701), keeping observed onsets, ends and eligibility for
pairing fixed. Rebuild exposures. Report mutable support. Require four dates,
positive gain on every date deletion and above shuffle 97.5th percentile.
Require 10% less absolute error vs zero and beating half for (1), >60%
persistence for (2), or 10 points over shuffle mean for (3). For scale,
a two-sided 5% test at 80% power needs about 194 independent trials for
60% vs 50% by normal approximation. Clustered windows are less informative.
Treat thin samples as inconclusive. Verify primary cases independently
from decimal inputs. Replay with run.py DIR > OUT and check.py DIR OUT.

## After first scores

The same-type comparator gave 71/73 rank agreements but its error gain
fell from 70% to 9% after shifting the pairing by one row. Pool both
alignments ordered by onset, first three per REC per stratum, plus a
greedy disjoint pass. Restrict further to identical named type and count
across all four calls. Compare current difference to extrapolating earlier
within-role median normalized pace (at least two completed marks per role
before opening), to retaining the order in time instead of role identity,
and to the same forecast after delaying one role one pair in a three-pair
run (preserves serial pace, breaks contemporaneous alignment). Report
offset-specific ranks and the number of mutable cases. Keep this diagnostic
exploratory. No further threshold selection.

## After the stagger check

Aligned vs staggered error was .0464 vs .0503. Check if that direction is
stable across dates. Compare to a direct own-pace null in the same first
three three-pair windows per REC. Swap the two successive changes of role
2 together within each date, enumerate all 2^D choices. This preserves
each role's observed changes, but drift and asymmetric trends could still
distinguish the two orders. Descriptive sensitivity, not a random assignment.
Also print offset-one counts for the rare reversal and movement outcomes.

## Replay clarification after scoring

Following [#1637](https://github.com/DenisSergeevitch/whales2human/pull/1637),
sort by TsTo within S19A REC on one view per date (106a, 114b, 119b,
061b, 078a, 085a, 090a). Use integer 0.1 microsecond ticks rounded
separately for TsTo and each ICI up to min(nClicks,41) minus one.
Remove zero gaps. Split sw061b00 using the unique S01 sw061b REC
characters 7–9 within 0.1 ms of each onset as in [the section
crosswalk](../half-second/sections.py). Exclude sw061b002_14375,
sw085a001_1109 and sw085a002_9376. The independent check uses
exact section matches and reproduces the counts. No propagation
correction. This documents the existing replay under updated guidance.
