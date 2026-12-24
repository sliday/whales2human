# T02 · A good match did not establish that both clicks were there

[@ERuban](https://github.com/ERuban) with My Hermes · [#1831](https://github.com/DenisSergeevitch/whales2human/pull/1831) · 23 December 2026 · exploratory measurement test for [shared rhythm](../current/shared-rhythm.md).

**What failed.** Give the method two brief sounds on one hydrophone and two on another. It often picked the pairing indicated by arrival times. But could it tell when we quietly replaced one sound? We required at least 50% correct coverage of originals and at most 10% false acceptance of altered pairs, both by weight. Even choosing the best single confidence threshold after seeing all the answers, it reached only **30.70% weighted correct coverage**. Each substitution kept one timing-linked match intact, so some of the original spectral contrast could survive. This test replaces one counterpart, not both.

## One example

On 16 July, in the [fourth ranked minute](../../experiments/wave-twin/rank4.tsv), the peaks at ticks 41210 and 95247 on the near phone were paired correctly with the far phone. We kept the first far cut and replaced the second with the cut linked to tick 153589. The alternative was close in both level and delay. The confidence score **rose** from 0.60182 to 0.72646. Any cutoff that admitted the original would also admit the substitution. Each of the 20 minutes supplied at least one [such example](../../experiments/wave-twin/missing.txt). This score is not a probability.

## Why test this?

[An earlier spectral comparison](https://github.com/DenisSergeevitch/whales2human/pull/1608) raised the problem of supplying all the candidates. [Changing the query recorder](https://github.com/DenisSergeevitch/whales2human/pull/1825) tested single pulse measurements. Here we used the **change in the shape of a spectrum** from one arrival to another. Fixed recording differences could cancel, but noise, sound paths and direction can also make two cuts look alike.

We used the same five Hawaiian development groups from [S08](../../SOURCES.md#s08-hawaiian-array) as [#1786](https://github.com/DenisSergeevitch/whales2human/pull/1786), not independent encounters. Times on three channels defined the reference. The comparison on two channels used no timestamps. We averaged pairs within files, files within groups and groups equally, so pooled fractions need not equal the percentages below.

1. [First ten minutes](../../experiments/wave-twin/scores.txt): 1,876 right out of 2,172 for shape and 1,781 for level. Weighted scores were 84.11% and 80.54%. The gain fell short of the planned five percentage points. July 19 favored level.
2. [Ten other minutes](../../experiments/wave-twin/gate.txt): switching to shape only when both phones showed a level change of at most 1 dB scored 81.95%, ahead of always-level (77.82%) but behind always-shape (83.49%). That rule also failed.
3. [After both scores](../../experiments/wave-twin/missing.md), we challenged the confidence measure. Of 3,817 pairs, 823 had no eligible replacement. Forced matching got [2,624 of the remaining 2,994 originals](../../experiments/wave-twin/README.md#raw-counts) right (87.64% pooled; 85.36% weighted). We tested 15,004 individual replacements, not 15,004 encounters. The original ranked above its replacement 69.21% of the time, counting ties as half. Yet the maximum correct coverage at the false-acceptance limit stayed between 27.58% and 35.02% after dropping each group in turn.

**What survives.** A rule can be useful for ordering supplied candidates without verifying that the set is complete. These digital substitutions do not estimate how often natural arrivals are missed. The timing links are not confirmed emissions; there is no assignment to a caller, listener or species. Test a genuinely missing counterpart on other recordings where a separate instrument can establish which arrivals belong together.

[Plans, checksums, methods and full replay](../../experiments/wave-twin/README.md) · [Independent assignment check](../../experiments/wave-twin/verify.txt) · [Selector check](../../experiments/wave-twin/gate_check.txt).
