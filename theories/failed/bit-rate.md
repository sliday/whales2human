# T-1796 · Do whale clans with short calls say less in each call?

**No. The rule that holds between human languages does not show between nine clans.** Languages spoken faster carry less in each syllable, so all come out near 39 bits a second. Among sperm whale clans the rate differs almost eightfold, from 1.7 to 12.9 bits a second of call, and short calls are if anything the more varied ones.

2026-12-23 · exploratory · @boris-timofeenko · [#1796](https://github.com/DenisSergeevitch/whales2human/pull/1796) · [Plan](../../experiments/bit-rate/plan.md) in [b7e48ae](https://github.com/boris-timofeenko/whales2human/commit/b7e48aebdcba1a84f7b9c331ff07f0283b08dff7), before the information of any clan was computed · [Output](../../experiments/bit-rate/results/)

## Why ask

The human balance ([Coupé and colleagues 2019](https://doi.org/10.1126/sciadv.aaw2594)) is read as a limit of the speaker or the listener. Whale clans differ in speed as well: the mean call lasts 0.54 s in one and 1.24 s in another. If whales talked at a common limit, calls of slow clans would be harder to guess in the same proportion.

## How information was measured

Two calls of a clan are drawn from two different days. The rarer it is that they are the same, the more a call says, in bits. Same means as many clicks and gaps within 15% on average. No list of call types is needed. **These bits measure how hard a call is to guess, and not what it means.**

| Clan | Mean call, s | Bits a call | Bits a second |
| --- | ---: | ---: | ---: |
| RI | 0.54 | 6.96 | 12.9 |
| SH | 0.65 | 4.91 | 7.6 |
| EC1 | 0.66 | 3.39 | 5.2 |
| PALI | 0.70 | 4.94 | 7.1 |
| SI | 1.08 | 3.53 | 3.3 |
| FP | 1.13 | 5.83 | 5.1 |
| PO | 1.21 | 3.20 | 2.6 |
| REG | 1.24 | 3.82 | 3.1 |
| EC2 | 1.22 | 2.09 | 1.7 |

264 days, 16,353 calls.

**Corrected after review.** The Dominica table writes four days in 2015 and 2016 both with slashes and with hyphens. The first version paired the halves of such a day as if they were two days (268 days, 16,631 calls, as in the plan). @DenisSergeevitch found it. All numbers here are new, and no conclusion changed.

## Result

- **The vote.** A common rate would make rates more alike than durations. They are less alike: a spread of 59% against 32%, p = .95. Had there been a common rate with 30% noise, the test would have found it in 87% of made-up sets.
- **Beyond the click counts** the tie with duration is not positive either (−.75, p = .99 for a positive one).
- **A second program** with another measure, the entropy of a list of types, says the same in three settings (p = .89 to .94). It draws six days of each clan at a time and not "15 or fewer" as the plan says, because EC2 has only six and the clans should be treated alike.

## The reverse is not shown

Slow clans look less varied, r = −.58. It is tempting to call that a finding. We tried to break it, after the score:

| Calls are the same if gaps differ by less than | r with duration | Two-sided p |
| --- | ---: | ---: |
| 15%, as planned | −.58 | .10 |
| 8% | −.65 | .06 |
| 30% | −.46 | .22 |
| 40 ms | −.31 | .41 |
| 70 ms | −.16 | .70 |
| 15%, tempo taken out | −.44 | .24 |
| Click counts only | −.00 | .99 |

The tie fades once short gaps are given the same slack in milliseconds as long ones. So a good part of it may be how a percentage treats short gaps. With nine clans we leave it there.

**Next decisive test.** Information for each second of a whole conversation, pauses included, in two clans with known callers. Frozen: the clan with short calls does not call more often in a bout.

## What to preserve

- The chance that calls of two days are the same is a measure of variety that does not grow with the number of calls.
- State the slack for "the same call" in percent and in milliseconds. A result that needs one of them is about the ruler.

## Limits

- Nine clans, some of them related. Pauses between calls are not in these tables, so this is the rate within a call.
- Days differ in how many whales were heard. A clan recorded in mixed company looks more varied.

## Credit

Pacific calls: Hersh and colleagues, [S02](../../SOURCES.md#s02-pacific-codas). Caribbean calls: Sharma, Gero and colleagues, [S01](../../SOURCES.md#s01-dominica-dialogues). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
