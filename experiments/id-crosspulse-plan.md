# Does an individual peak retrieve its temporal counterpart by spectrum?

Exploratory BLE AMAR transfer test. #1608 and [mutual](id-mutual.md)
compared track summaries. [#1622](id-peakquality.md) filtered candidate
peaks given a grouped query. HydroMoth #2151 tested another instrument
pair. #2214 conditioned on bilateral directional tracking. Here both
sides are ungrouped channel 2 peaks with a frozen early time link.
No source, identity or biological-event truth. The selection uses
relative peak level but never spectrum.

Timing support is known from a local audit. For a different question
about directional transitions, 71 transfer blocks gave four or more
late pairs versus 47 and 32 with displacement. That failed a threefold
support gate. Do not test transitions or use held channels. For the
present pairwise ranking 77 blocks have ≥2 temporal pairs (793 peaks
per side) versus 73/324 and 72/264 displaced. Controls may contain
real periodic matches. Timing defines the reference, so this cannot
measure improvement over a timestamp oracle.

## Frozen links

Keep #1600 manifest, -51 s correction and first file pair per date as
a separate screen. Use #1622 peak caches, only relative level and
12 centered log-power bands, strongest eight per file second on both
sides. For nine 20 s blocks per pair, choose lag on A [2,7) vs B
[0,10) by #1615 repeat votes over ±2 s in 1 ms steps, tolerance
2.5 ms, closest to zero then smaller lag. Require eight votes and
lead of two outside ±20 ms. In A [12.51,17.49) match within 5 ms
of prediction. Repeat separately with −0.5 and +0.5 s added to the
same predictions. Minimum peak spacing 12 ms ensures one-to-one
matches. Keep all matches and show singleton counts. No late fitting.

## Scores fixed before feature comparison

For each A peak rank B candidates from the same matched block by
Euclidean distance of the 12 bands. No times in rank. Primary score
is the fraction of alternative B peaks farther away than the paired
peak, ties half. Compare absolute difference in relative level.
Also report top-one retrieval with fractional ties versus 1/n. Average
queries within blocks, then blocks within file, files within date and
dates equally. Report dates and each date omission. No pooling screen.

Uniformly permute B partners within block, 9999 replicates (NumPy
default_rng 2214), for a descriptive upper-tail comparison to mean
rank (plus-one correction). Serial dependence limits exchangeability.
Use nearest *other* matched B peak in time to the paired B peak
(earlier tie) as a proximity control. Also compare all three timing
conditions on common eligible blocks with this nearest alternative.

Require transfer mean rank ≥0.55 and above permutation 95th percentile,
above 0.5 on all date omissions, above both shifted means, and nearest
comparison above 0.5 and both shifts on common blocks. Only describe
an advantage over level if the primary comparison beats level after
each date omission. Otherwise report the failed criteria. This is
a repeatability test conditional on time matches. No new threshold,
channel or independent panel will be selected.
