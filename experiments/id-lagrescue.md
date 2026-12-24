# Spectrum did not resolve ambiguous inter-array timing

[Plan](id-lagrescue-plan.md) · [Candidates](id-lagrescue-candidates.csv)
· [Counts and date omissions](id-lagrescue-results.csv) · [Replay](id-lagrescue-replay.md)

**Both panels failed.** In 46 ambiguous transfer blocks spectrum
changed 25 lag choices. Twelve improved later adjusted agreement,
12 worsened and one tied. The mean gain was 0.07 percentage points
against a planned two points. On four other dates the spectral rule
lost 2.22 points, with 30 improvements, 42 losses and five ties
among 77 changes in 137 ambiguous blocks.

## Equal decision budgets

Time picks the largest early coincidence count then the lag closest
to zero. Among separated lags within one vote of the best, spectrum
picks the strongest average within-lag ranking of matched partners
against other matched peaks. Level uses relative amplitude instead.
Uniform averages over candidates. No method abstains on an ambiguous
block. The outcome is the fraction of later A peaks coinciding within
5 ms on B, adjusted by subtracting the mean under ±500 ms displacements.
The final column uses ±100 ms instead. Average blocks within files,
files within dates and dates equally. Values are percentages.

| Panel | Rule | Raw | Adjusted | Short shift |
|---|---|---:|---:|---:|
| Transfer | Time | 24.10 | 15.26 | 16.45 |
| | Spectrum | 25.60 | 15.33 | 18.62 |
| | Level | 21.40 | 11.83 | 14.71 |
| | Uniform | 21.40 | 11.90 | 14.43 |
| Interior | Time | 21.86 | 12.80 | 14.06 |
| | Spectrum | 19.66 | 10.58 | 12.01 |
| | Level | 19.57 | 10.77 | 11.67 |
| | Uniform | 18.48 | 9.72 | 10.55 |

| 2019 date | Ambiguous blocks | Time adjusted | Spectrum adjusted |
|---|---:|---:|---:|
| Oct 28 | 2 | 18.01 | 21.34 |
| Oct 29 | 3 | 7.35 | 6.16 |
| Oct 30 | 11 | 21.95 | 16.08 |
| Oct 31 | 14 | 15.64 | 16.79 |
| Nov 2 | 5 | 19.48 | 15.21 |
| Nov 5 | 11 | 9.13 | 16.38 |
| Interior Nov 1 | 50 | 11.17 | 8.15 |
| Interior Nov 4 | 29 | 17.53 | 13.17 |
| Interior Nov 6 | 29 | 12.31 | 13.79 |
| Interior Nov 11 | 29 | 10.18 | 7.20 |

Leaving out Nov 5 turned the transfer gain into a 1.37-point deficit.
The interior deficit persisted after every date omission. Exact ties
gave 14.21 vs 12.78 adjusted on 18 transfer blocks but 9.37 vs 10.31
on 52 interior blocks (spectrum vs time). With a one-vote gap the
corresponding values were 15.96 vs 17.05 on 28 and 11.09 vs 13.27 on
85 blocks.

Including unambiguous calls yields 125/126 and 374/414 supported
blocks. Adjusted spectrum vs timing was 16.01 vs 16.17 and 15.28 vs
15.66. The separate six-file-pair clock screen gave 10.54 vs 12.55
on 19 ambiguous blocks out of 54, below minimum support.

All 132 file names and SHA-256 digests are distinct, with six main
dates disjoint from four interior dates. The hardware, site and
analysis history are shared. Interior coverage relies on automatic
selection. #2216's conditional spectral ranking used already chosen
timing matches. Here a plausible spectral ranking could pick a lag
supported by a different or short-lived sequence. Periodicity can
also inflate shifted matches. Neither test establishes emission times
or source identity.

A sample-index recount with sorted pair differences and squared
Euclidean distances reproduced all 914 candidates, votes, both early
scores and all five later counts. CSV-only replay reproduced the
summary exactly.
