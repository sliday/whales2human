# Can a gap recover the outside opening flag without reading the label?

T02 · @ormeilu · 23 December 2026 · exploratory, no scores for this rule yet

The [#2170 audit](https://github.com/DenisSergeevitch/whales2human/pull/2170)
left only .00390 nats per return for identifying an opening after adding pooled
click times. Perhaps removing labels still leaves the boundary visible. On
the [#794 clock](marked-grid-plan.md), compare two windows with the same
number of pooled clicks. If a pause immediately before those clicks marks a
fresh series, it should identify the outside opening better than an equally
long pause half a second earlier. Shared activity alone could favor both.

The outcome here is a **catalogue label**. The secondary test asks separately
whether the same rule predicts B's next mark. I know #794's gains and the
mixed [May transfer](../theories/failed/marked-grid.md), #1808, #1823,
#2015, #1810, #2170 and [#1408](../theories/current/joining-summary.md).
This is a new test of how much the comparator already reveals, not another
claim about causation. No new synchronized listener records for this test
identified in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
All dates spent. No fit or threshold search.

## Data and clock

Use the later seven [S19A](../SOURCES.md#s19a-retagged-deployment) tags
from [#794](marked_grid.py), Assayag et al., DSWP, one per date. 091a, 097a
and 100a on 1, 7 and 10 April 2015. 103a, 115b, 133a, 134a on 12 and 24
April, 12 and 13 May 2016. Same [manifest](wearer-join.sha256). Exclude
all earlier dates. S19A uses the full tag clock, no cross-sensor merge.
Use TsTo plus each positive ICI until the first absent or nonpositive
gap or click min(nClicks,40). Require all roles known on each tag.
Round start and each gap separately to integer microseconds with Python
round(float(x)*1000000). Pool exact duplicate timestamps once.

Apply unchanged to [S04](../SOURCES.md#s04-may-recordings), Gubnitsky
et al., DSWP and CETI, 20 May 2018 sw140a clips 2,3,15,16 and sw140b
11,12,13,14,25, 23 May sw143a 1 through 7 and 9. Use first sheets,
rows after header, second column Focal, nonblank times from fifth onward,
round each absolute mark as above. Stop at FLAC duration floored to whole
microseconds. Use [XLS](inputs.sha256) and [audio](may-audio.sha256)
digests. Exclude all other clips including overlapping sw140b 19,21,26.
No pooling across file edges, keep all views of a day together. Drop
140a 15 and 16 together in a credit sensitivity. One catalogue or clip
cannot establish continuous annotation or independent callers.

Focal 1 means B, 0 pooled A. At every multiple t of 200 ms from zero,
retain if latest B opening ≤t is 1 through 8 seconds old inclusive.
No requirement of a later mark. In May require t+200 ms within audio.
Verify 4,235 / 2,648 / 2,125 ticks and 152 / 107 / 69 B targets in
(t,t+200 ms] in the older panel and the two May dates, as in #794.
This clock assumes past B openings supplied. It cannot run unaided on audio.

## Tests

Restrict to ticks with at least one pooled click in (t−800,t−200] ms.
Let u be the first such mark. Require u ≥ 1 s from clock zero for both
comparisons. The information for each flag ends at u. The primary target
is at least one marked A opening in that same band. I predicts yes if
[u−500,u) ms contains zero other marks. O uses [u−1000,u−500) instead.
Half a second divides the one-second history of #2170 in two. A click
at either lower edge counts. Thus neither rule knows row order, caller,
future clicks or how many marks follow u. Check earlier-only invariance.
If there is no eligible click abstain from both contrasts.

For each panel (older pooled, 20 May, 23 May), report each rule's
TP/FP/FN/TN at eligible ticks and balanced accuracy BA = (sensitivity +
specificity)/2. Also stratify within recorder stream and exact uncapped
band count. Within each stratum with both labels compare every positive
with every negative. Credit 1 for flagging just the positive, 0 for
flagging just the negative and half otherwise. Pool by pair, no pairing
across strata. This measures discrimination at equal count, not independent
trials. Give number of positive and negative ticks in mixed strata and
per-stream contribution. Require ≥20 positives and ≥20 negatives in mixed
strata on ≥2 streams per panel in aggregate, else inconclusive.

Support the gap prediction only if on each panel BA ≥.65, matched score
≥.60 and ≥.05 above O on that matched score. Require matched advantage
still positive after dropping each contributing stream, and after jointly
removing 140a 15 and 16. Undefined scores are insufficient. Retire on
failure if support is sufficient. Give per-date scores, leave-one-stream
range, counterexamples and repeat the comparison on the grid offset by
100 ms as sensitivity only. Counts share calls, files and individuals.

For the secondary B target use the very same eligible ticks, labels and
matched comparison with B outcomes replacing A in forming pairs. Require
≥5 positives and ≥5 negatives in mixed strata per panel, else inconclusive.
Require I matched score above .5 and above O on all three panels for
a directional timing lead. Also show the actual opening flag as a benchmark
on the same pairs. Within-stream activity and B's age screen cannot control
all movement, prior rhythm, masking or source errors. A positive diagnostic
alone does not show a response. Check all counts with a separate reader
and comparison. Keep later challenges separate.

    python3 -IB experiments/opening_gap.py OLD MAY

OLD holds S19A, MAY holds S04. Python 3.11+, xlrd and soundfile.
