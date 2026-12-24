# Can three successive codas run on a Morse clock?

[T-2356](https://github.com/DenisSergeevitch/whales2human/pull/2356) · 23 December 2026 ·
@eugeneasib with OpenAI Codex · [Plan](../../experiments/morse-timing/plan.md) ·
[Replay and sources](../../experiments/morse-timing/README.md)

**Only 4 of 1,726 windows (0.23%) fit the onset reading and none fit the
gap reading with both dots and dashes.** Neither reaches the planned
50% criterion for routine use. The four hits come from a single date.
This exploratory test says nothing about intent, decoding by a whale or
other possible codes. The plan was fixed locally before scoring and
uploaded afterwards.

## Test

[#1815](https://github.com/DenisSergeevitch/whales2human/pull/1815)
considered prefix conflicts and [#1885](https://github.com/DenisSergeevitch/whales2human/pull/1885)
considered reversal. Here even a favourable clock must explain the
interval to the next coda. We allowed one freely chosen dot length for
each triple, 20% tolerance on every interval, one character per coda
(A–Z or 0–9) and either letter or word boundaries. At least one dot
and one dash must appear. An ambiguous window counts once.

- **Onset.** A click begins a mark. Internal intervals must span 2 or 4
  units. From the last click to the next coda the final mark and space
  take 4, 6, 8 or 10 units. The final mark length is inferred.
- **Gap.** A click interval represents a mark of 1 or 3 units. Between
  codas allow 3 or 7. These are two proposed transcriptions of timestamps.

On [S19A](../../SOURCES.md#s19a-retagged-deployment) we kept one tag view
per date as in [#2339](https://github.com/DenisSergeevitch/whales2human/pull/2339).
Of 3,933 rows, 892 were alternate views, 284 provided only a closing start,
15 failed coda checks, 229 failed the pause rule and 207 were in short runs.
That left 2,306 codas in 290 runs from 111 excerpts on 14 dates. Use only
consecutive marks of the same local role in the same excerpt. No inference
of identity, tag attachment, actual silence or audibility. A fourth start
is needed for the third boundary. Missing marks can distort the spacing.

| Change to the primary reading | Windows | Onset hits | Gap hits |
| --- | ---: | ---: | ---: |
| S19A, 20% | 1,726 | 4 | 0 |
| First triple, then step by three | 688 | 1 | 0 |
| 10% tolerance | 1,726 | 0 | 0 |
| 30% tolerance | 1,726 | 16 | 0 |
| Ignore between-coda intervals | 1,726 | 923 | 175 |
| [S01](../../SOURCES.md#s01-dominica-dialogues), 20% | 1,726 | 5 | 0 |

All four primary hits were on 2 March 2015 (4/778, sw061b), leaving 0/948
elsewhere. Of 1,726 windows, lengths alone permitted 1,339 onset and 1,466
gap readings. Neither denominator change rescues coverage. The main windows
overlap. Stepping by three avoids reusing character bodies, although a
boundary may be shared. Dropping the pauses leaves the last onset mark
unobserved. S01 has 13 dates and shares recordings with S19A. Its equal
window count is incidental. No S,O,S letter triple occurred in either
primary reading. We did not test a continuous distress prosign.

## Why the control matters

Permuting intact gap vectors within each run while fixing the pause slots
gave 2.31 onset matches on average. Only 38 of 1,999 draws reached four
or more (39/2,000 with the observed case). That clears the planned .025
order threshold, but misses coverage. The gap reading has tail 1. This
control also breaks local click-count sequences and tempo trends.

**After scoring**, we kept each position's click count as well, permuting
within run and count with seed 23122026. We omitted from this shuffle
runs that could never yield a hit even if the same candidate could be
used repeatedly. Their observed and shuffled contribution is always zero.
The mean was 3.26. Now 499 of 1,999 draws reached four (500/2,000).
These reference fractions describe the chosen controls on this archive.

Three primary onset windows admit V V V with word-sized spaces. Two share
codas. The fourth permits V H H or V VH. In every count-preserving draw,
V V V occurred at least twice. Four fairly regular clicks can supply the
three short internal spacings, with a long following interval allowing
the final dash and word space. These letters are possible matches only.

Retire these two routine readings. Any different code needs a specified
clock, grouping rule and independent observations before a meaning claim.
