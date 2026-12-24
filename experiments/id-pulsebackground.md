# Spectral pairing is strongest at the selected peak

[Plan](id-pulsebackground-plan.md) · [Query scores](id-pulsebackground-scores.csv)
· [Dates and omissions](id-pulsebackground-results.csv) · [Replay](id-pulsebackground-replay.md)

**Both panels met the planned criteria.** On the same temporal pairs
the center spectrum beat more alternatives than the preceding or
following spectrum on all ten dates. Subtracting the average local
spectrum preserved part of the advantage but reduced performance.
The stronger evidence is for localized similarity. The peak itself
was selected by level and temporal coincidence. This comparison
cannot show that spectrum would improve lag selection or identify
an animal.

## Fixed searches on two AMAR recorders

Keep #2216's exact channel 2 candidates at both receivers. Compare
128-sample Hann windows centered at the peak and ±128 samples from
it (8 ms at 16 kHz), moving both receivers together. Use 12 centered
log-power bands and Euclidean distance. For subtraction use the
center vector minus the mean of the two flank vectors at each mark.
All candidates remain in the search. Rank is the fraction of alternative
B peaks farther away than the paired B peak. Near uses only the nearest
other matched B peak in time. Top one requires the paired peak to rank
first. Average queries per block, blocks per file, files per day and
days equally. Values are percentages.

| Panel | Window | Rank | Near | Top one |
|---|---|---:|---:|---:|
| Transfer, 793 queries | Center | 66.67 | 66.41 | 26.79 |
| | Before | 53.62 | 49.98 | 16.63 |
| | After | 56.66 | 58.64 | 17.24 |
| | Subtraction | 59.28 | 58.09 | 21.40 |
| Interior, 2,711 queries | Center | 64.73 | 63.95 | 20.38 |
| | Before | 50.46 | 50.01 | 12.47 |
| | After | 51.49 | 52.29 | 13.05 |
| | Subtraction | 61.79 | 61.53 | 19.15 |

The center exceeded the stronger flank by 10.01 and 13.24 percentage
points, respectively. All date omissions favored center. Subtraction
gave 58.46–60.40% on transfer omissions and 61.20–62.45% on interior
omissions. Subtraction can introduce noise through both side windows.
Its loss cannot quantify a background contribution.

## Overlapping activity

The initial #1615 detector keeps peaks at least 12 ms apart. A flank
still overlaps another peak's 8 ms cut when its center is less than
16 ms from the focal mark. Check the dense stream before the top-eight
filter. At least one of the four flank cuts was flagged on 539/793
and 1,806/2,711 queries. For the unflagged summary retain the same
candidate lists, including flagged alternatives. All dates remain.

| Panel | Queries | Blocks | Center | Before | After | Subtraction |
|---|---:|---:|---:|---:|---:|---:|
| Transfer | 254 | 70 | 67.15 | 52.25 | 57.94 | 60.26 |
| Interior | 905 | 217 | 66.26 | 49.88 | 51.32 | 63.10 |

The trailing window still carried similarity on transfer, especially
against the nearest temporal alternative (64.20% unflagged). Tails,
reflections, shared local conditions and unresolved peaks remain
possible. Neither flank is a verified noise sample. The four interior
dates use different recordings from the six transfer dates but share
the same site and instruments. Both panels have been studied before.

All center rank, near and top-one credits agreed with the pinned input.
A second calculation sorting squared distances reproduced all 14,016
ranks and top-one decisions. Summary replay from CSV was byte-identical.

[Post hoc cross-window comparison](id-pulsebackground-cross.md) found no consistent preference for a trailing over a preceding cut.
