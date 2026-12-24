# Can one Pacific coda per comparison still support W01?

W01 · follow-up to [#843](../theories/current/disjoint-peers.md) and
[#46](../theories/failed/clan-shared-ending.md) · @d0kukin with OpenAI
Codex · 24 December 2026 · exploratory

[W01](../discoveries/closing.md) has 123 hits on 129 matched forecasts
against 105.17 expected on 28 Pacific dates. I know these totals, the
clan and length splits and [#691's timing check](../theories/current/pivot-stress.md).
I checked the source digest and header. I have not computed disjoint pairs.
#843 found at least four extra hits among 28 disjoint pairs in Dominica.
On **different recordings** here, all reused from W01 and #46, a positive
minimum even without either leading field effort would rule out both
repeated use of a few calls and dependence on one effort for that sign.

## One spent collection

Use only Hersh, Gero, Rendell, Cantor, Weilgart and colleagues'
[S02 Pacific table v2](../SOURCES.md#s02-pacific-codas), SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
One row is one annotated coda. Use all dates (1978–2017), no training
or reserve. Keep all rows of a date together, including any repeat views.
No S19 reprints, S03 (2023), S01 or other sources enter. Require that
none of the [37 uncertain dates](../SOURCES.md#which-recordings-overlap)
qualify (rows 21927–21962 and 19264, header = 1). List the matched dates.
No caller identity, localization, known listener or coverage past the
marked end. Ties in identity, missed clicks, echoes and a shared practice
for cutting calls can survive disjoint rows.

## Reconstruct [the launch comparison](closing.py)

Use seconds, Python 3.12 floats and built-in sums, in file order. Read
ICI columns in order with blanks as zero, trim trailing zeros. Stop if
a row reaching nine clicks has an internal nonpositive gap. Require
eight gaps, each of the first eight ≥ 0.015 − 1e−8 and the first two
≤ 0.23 + 1e−7. Pace is the median of the first six gaps unless the larger
of the first two (first on ties) is ≥ 0.1 − 1e−10. Then use the six gaps
immediately after it. For six values average the middle two. Keep pace
in [0.030, 0.060]. From the gap ending at click nine, issue once at the
first gap ≥ 0.100, when its right click arrives. Otherwise abstain.
Predict at most two more annotated clicks.

At that click number k, a peer passes the same opening, is on the same
date, has reached k and has no gap ≥ 0.100 ending at clicks 9 through k.
It may trigger later. Require absolute differences in elapsed time (sum
through click k) ≤ 0.100 and pace ≤ 0.010. Rank by elapsed difference
plus four times pace difference, breaking ties by source row. Use up to
the first three. Without a peer, skip the comparison. Require the W01
totals above (peer hit fractions summed, rounded to two places), 354
eligible, 285 forecasts and 268 hits. Stop and investigate any mismatch.

## Decision

Use [#843's optimization](disjoint_peers.py). Each candidate pair scores
the forecast hit minus the peer hit at the **same** k, each 1 for zero,
one or two further clicks, else 0. Within each date choose as many
pairs as possible with no row in more than one pair, across **both**
roles. Fix that number. Minimize and maximize the sum of scores over
those choices. Sum date bounds because dates share no rows. Eligibility
and ranking never see the outcomes. Only the bounds use them.

Predict a strictly positive minimum overall, after removing each single
matched date, and after removing each of the two efforts in #46
separately. Drop all rows with `loc=GAL` in 2013 or, in the other check,
`loc=JPN_Og` in 2007–08 (year from date) before matching again. A tie
or loss in any required check defeats the prediction. No pairs in a
required comparison or an unsolved optimum gives no verdict.

Also drop both efforts together and repeat with **every** eligible peer
instead of three. Neither changes the decision. Show row reuse, exclusions,
date ranges, dates forced positive or tied, and an example where
choosing peers matters if one exists. Verify the graph and bounds with a
second calculation. Run `python3 -IB experiments/pacific_disjoint.py "$D/S02/pacific_coda_data.csv" --details`.

These are selection bounds, not a confidence interval or a replication
on fresh dates. Next use independently marked continuous recordings
with separate source assignment and coverage after the supposed ending.

## After scoring · 24 December 2026

The planned calculation gave 71 pairs and +6 to +10. An independent
reader and graph matching algorithm agreed on all eight comparisons.
Reading the same printed numbers as exact decimals instead gave +7 to
+10, with two differences in the nearest-three edge list and one with
no cap. Before tracing them, isolate the changed rows and show both
readings, including whether they change a campaign conclusion. Keep
Python 3.12 floats as the primary rule.

How much does asking for **as many pairs as possible** matter? In the
nearest-three graph, seven dates force +1, one forces −1, and only
three dates have a losing pair. Check whether any set of 66 or more
disjoint pairs can tie or lose, and whether 65 can tie. Use the
per-date minima and the number of distinct forecasts with a losing
peer. This post hoc bound applies only to the original candidate list.
