# T02 · A spectrum forecast from four clicks of the intervening series

[#2412](https://github.com/DenisSergeevitch/whales2human/pull/2412) · T02
@Shalimov04 with OpenAI Codex · 24 December 2026 · local L029.
[Shared rhythm](../current/shared-rhythm.md) · [Plan](../../experiments/prefix-spectrum-plan.md)
b10e1c869 · [Replay](../../experiments/README.md#predicting-another-spectrum).

**The time-direction check failed.** In [the follow-up](#time-order)
the later voice was at least as useful under one of two assignments.
The forecast below measures local similarity. It does not show
that the earlier whale's sound elicits a change in the next one.

**Initial exploratory lead.** Giving the most recent four-click prefix
10% of the forecast weight lowered error by 4.57% and 2.12% under
two different ways of separating apparent voices. Both passed the
planned within-data checks. The methods selected only 12 of the
same triples. We cannot identify two animals from this evidence.

## What was predicted?

[The spectral mirror](https://github.com/DenisSergeevitch/whales2human/pull/2387)
found a movement toward the intervening voice under one assignment
but little under a second. We used the same 33 [S62R](../../SOURCES.md#s62r-remote-codas)
pairs from Project CETI, DSWP and the University of Haifa, credited
to Gubnitsky and colleagues. Earlier work and L025–26 used these
encounters. Credit @tot1342 for the comparison and @lemonleks for
the pulse measurement. This is a new question on spent recordings.

A series called B1 was followed by a distinct pulse pattern A.
At 60 ms after A's fourth mark, forecast the frequency profile of
the first new B-like row starting within 15 s. Compare adding A
with adding the recent mix of voices, keeping 70% on B1 and 20%
on B's recent mean. Each spectrum is a vector of 24 band levels
relative to their mean. Eligibility uses prefix measurements alone.
No later spectral value or return time goes into the forecast.
Each file has one clock at 96 kHz, mono or averaged channels.
Measure the first four clicks through 50 ms beyond click four.
The guard controls lookahead at the recorder. Worksheet grouping
can use later clicks. No direct path to B has been measured.

## What counted?

Of 1,184 rows with two or more marks, 2 were short or at the edge,
80 repeated the same first four times, and 55 failed quality.
Of the remaining 1,047, the envelope autocorrelation method
qualified 720, the overlapping-segment correlation method 562.
There were 264 and 203 forecasts, with 159 and 146 unmeasured.
Missing does not imply silence. The 105 and 57 measured forecasts
involved 101 and 56 distinct targets. Their intersection of 12
full triples spans six files in only three groups. A few targets
can be forecast from more than one B1.

| Mean squared band error (dB²) | Primary | Second |
|---|---:|---:|
| Copy B1 | 56.3591 | 54.8979 |
| Own history | 52.6345 | 52.1141 |
| Recent context | 50.1754 | 48.0314 |
| Current A | **47.8830** | **47.0135** |
| Earlier A-like row or context | 50.3646 | 47.6780 |
| Reverse the adjustment | 53.4406 | 49.6342 |

Average decisions in files, then files within chains of adjacent
encounter numbers, then groups equally. These need not be distinct
dates or social units. Current A improved 64/105 and 29/57 individual
forecasts, 8/9 and 7/7 group means. Exhaustive whole-group sign
tails were 5/512 and 1/128. Gains after single-group deletions
were .901 to 2.635 and .877 to 1.141 dB². These tests are
descriptive. The groups and the two analyses are not independent.

| Group | Primary n | Gain | Second n | Gain |
|---|---:|---:|---:|---:|
| CETI22-027 | 15 | .534 | 1 | .431 |
| CETI23-037..038 | 2 | −.449 | 3 | 1.792 |
| CETI23-104..109 | 3 | 13.425 | 1 | 1.356 |
| CETI23-163..164 | 1 | .036 | 0 | — |
| CETI23-190..192 | 1 | .387 | 1 | .282 |
| CETI23-203..205 | 16 | .797 | 6 | .415 |
| CETI23-213 | 2 | 4.033 | 0 | — |
| CETI23-221..225 | 64 | .900 | 42 | 1.861 |
| CETI23-239 | 1 | .969 | 3 | .789 |

Removing unresolved intervening starts left 63 and 22 forecasts,
gains 1.214 and .850. With the 100 ms guard there were 105 and
55, gains 2.292 and 1.022. On the common 12, gains .722 and .610.
An actual earlier A-like row was available for 63 and 30.
CETI22-027 rows 70, 68 and 66 show a costly miss, 148.70 to
161.99. With the second method CETI23-224 rows 40, 39 and 37
cost 61.70 to 69.63. Both had intervening unassigned marks.

## Arithmetic and uncertainty

The first run at 297aae0f9 placed exactly 3 and 6 kHz below
their intended octave boundary due to rounding in the parent's
geometric grid. Errors were 50.0331 to 47.7498 and 47.8032 to
46.8121. The [correction](../../experiments/prefix-spectrum-plan.md#arithmetic-correction-after-the-first-score--24-december-2026)
at bad0caced used the specified left-closed bands. All 467 case
keys, flags and outcomes were unchanged.

A separate local raw-data implementation used a direct Fourier
sum, an FFT correlation for the primary pulse measurement and
explicitly centered lagged segments for the second. It reconstructed
all selections and both scores, maximum per-forecast discrepancy
below 3.3e−12 dB², and truncated later rows before checking the
forecasts. This is a calculation check only.

A pulse interval can vary within one animal or coincide between
animals. Echoes or masking can move the strongest peak. A shared
recording channel, motion and the recent noise field can shape
consecutive spectra. A gain on two proxy assignments says nothing
about intent or hearing. These same cases cannot confirm the lead.

## Time order

L030 · [Follow-up plan](../../experiments/reverse-spectrum-plan.md)
57da171b1, frozen after L029. Keep each spectrum intact and reverse
the order of the four-click prefixes. Run both rules anew. In
each file subtract updated error from context error. Compare only
files with estimates both ways, averaging first by file then group.
Reversed predictions are offline diagnostics.

| Assignment | Forward selected / measured | Reverse selected / measured | Common files / groups | Gain forward | Gain backward | Difference |
|---|---:|---:|---:|---:|---:|---:|
| Primary | 264 / 105 | 265 / 105 | 14 / 7 | 2.804 | 2.650 | +.154 |
| Second | 203 / 57 | 203 / 62 | 10 / 6 | 1.116 | 2.119 | −1.004 |

Common files contained 103 forward and 104 reversed forecasts,
then 56 and 61 under the other estimator. The sign tails were
61/128 and 35/64. Omitting one group left differences from −1.615
to 1.294 and −1.757 to .743. For example, CETI23-190..192 favored
reverse by 9.735 under the second assignment. CETI23-104..109
favored forward by 10.765 under the first. The rule needed an
advantage of at least .50 in both analyses.

The stronger comparison fixes B2, the baseline and all weights,
and substitutes the later spectrum of an A-like voice with a
similar lag. Later minus original error was −.496 in 25 pairs
(eight files, four groups) and −1.198 in eight (five files, three
groups). The latter misses the ten-pair minimum. In CETI22-027
after B1 row 90 and A row 88, forecasting row 84 with later row
78 gave 96.75 against 104.15 with row 88. No future value is
available for a real forecast. A second implementation rebuilt
all 935 direction-specific attempts, the pairing and all losses.

The planned primary comparison has enough support and fails.
The small shared subset and many unmeasured endpoints limit the
conclusion. A shared short-term recording condition or slow motion
remains possible. A definitive test needs fresh synchronized
encounters, independent assignment of both callers and a direct
check of the changing sound path. No discovery or progress change.
