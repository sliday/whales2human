# A shared earlier recording leaves a fragile profile advantage

On 71 triples the profile earns **73.42%** balanced credit against
58.33% for level, 54.17% for interval shape and 58.94% for duration.
The [planned](id-audiosharedref-plan.md) stability test fails. Removing
February 3 in every role puts level ahead (69.79% versus 66.25%).
Removing February 1 puts shape ahead (73.13% versus 65.00%).
Dropping 5130 also puts shape ahead (63.50% versus 57.00%).
Every trial involves 5560. Removing that label leaves nothing.

| Earlier date in 2005 | Pairs | Trials | Profile hits | Balanced profile | Level | Shape |
|---|---:|---:|---:|---:|---:|---:|
| Jan 23 |2|24|10|33.75%|43.75%|51.25%|
| Feb 1 |3|43|43|100%|44.44%|46.30%|
| Feb 3 |2|3|3|100%|0%|25%|
| Feb 7 |1|1|1|100%|100%|100%|

All 14 profile errors use January 23 references. Weighting eight
earlier components equally instead yields 86.11% profile, 42.67%
level, 51.15% shape and 66.60% duration. Each single earlier component
omission preserves the profile advantage with the original query-day
weights. No earlier pair receives both query labels on one later date,
so preference for one reference within that date remains possible.

## What shares audio

The complete bank gives 2,765 triples before separating earlier
components. Of these 2,656 are the original screened panel. **109**
have direct PCM overlap on 13 earlier pairs. The time audit's narrower
substitution check found only 100 because it required both references
to occur separately with this query and these labels. Disjoint nominal
click cuts reduce 109 to 84 on nine pairs. Requiring separation under
every tied mark set leaves 71 on eight pairs. Independent #2144 clocks
and literal sample sets confirm the cut exclusions.

These 28 later queries over five days use four catalogue labels and
one type, 1+1+3. There are 40 clips and 31 PCM components across all
roles. Zero pairs guarantee separation of the full marked spans.
Interleaved sounds, propagation and unequal annotation quality can
still drive the result even with a common earlier receiver. No source
assignment follows. A decisive test needs repeated known labels
on separate dates, both query directions, and separated calls from
one documented recording.

[Support](id-audiosharedref-support.csv) · [Trials](id-audiosharedref-triples.csv) · [Omissions](id-audiosharedref-summary.csv) · [Code](id_audiosharedref.py)

## Local replay

Reuse the Dominica Sperm Whale Project recordings and annotations
via Paradise et al. [S07](../SOURCES.md#s07-wham-clips) and Sharma
et al. [S01](../SOURCES.md#s01-dominica-dialogues). Use [the main inputs](id-audiolink.md#scope-and-replay) and the committed screen. Place [PCM runs](https://github.com/alitsvin/whales2human/blob/99ebd0950dad7553d05e803e666a3c005c41f58c/experiments/id-pcmshort-all.csv) and [alternative marks](https://github.com/alitsvin/whales2human/blob/4db5d7aeb0440b69c4128848975459fa7e67697f/experiments/id-markambiguity-sets.csv) under `../inputs/` by original name. The script checks digests
and reproduces the #1754 profile features from PCM.

```sh
python3 -IB experiments/id_audiosharedref.py ../inputs
```
