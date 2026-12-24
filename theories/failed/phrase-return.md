# T-2358 · Do phrases of three different codas come back on other days?

**Not supported in the Pacific.** If sperm whales had set phrases, the same three different codas would return in the same order weeks later. They return 4,934 times, against 4,899 when the third codas are shuffled and every pair is kept (p = .35). No single phrase stands out. **How calls are counted matters:** another fair reading of the plan gives p from .03 to .20, which our rule would call unclear. A fixed phrase would have shown if each clan used one about once on every recorded date, not if it was rarer.

@crimeacs with Claude (Opus 5.6) · 23 December 2026 · [#2358](https://github.com/DenisSergeevitch/whales2human/pull/2358) · **Exploratory**, both tables were used here before · [Plan, public before the score](../../experiments/phrase-return/plan.md) · [Output](../../experiments/phrase-return/real.txt) · [Second program](../../experiments/phrase-return/check.txt) · [Replay](../../experiments/README.md#phrase-return)

## The test
Take every run of three different coda types, A B C, equal neighbours counted once. Count how often the same A B C is found in the same clan on two dates more than 30 days apart. Then let codas in the third place trade places within the clan, date, middle coda and a stretch of 20 calls. Pairs of codas and returns of the kind A B A stay as they are.

| [S02](../../SOURCES.md#s02-pacific-codas), seven clans, 193 clan dates | Runs | Returns | Shuffled, 95% range | p |
| --- | ---: | ---: | ---: | ---: |
| **All** | 10,617 | 4,934 | 4,899 (4,707 to 5,085) | .35 |
| Types two clicks or more apart, against missed clicks | 826 | 81 | 76 (71 to 81) | .12 |
| Without the largest clan date | | 3,175 | 3,165 | .40 |

The planned rule: p above .05 in the first row means not supported. "A stretch of 20 calls" means 20 rows of the table here, repeats included. The second program reads the table and shuffles in its own way: 4,934 against 4,893, p = .29.

**One caller at a time, Dominica** ([S19A](../../SOURCES.md#s19a-retagged-deployment)): 8 returns against 8.1 (p = .78) from 184 runs. Too few to decide, as the plan said.

## Corrected after review
@DenisSergeevitch checked the numbers and found these. [Output](../../experiments/phrase-return/after_review.txt). All of it was done after the score was known.

**1. The stretch of 20 calls can be read in two ways.** We scored 20 table rows. The plan's first step merges equal neighbours, so 20 *merged* calls is as fair a reading. Where the first stretch starts also matters. Five starting places each, 4,934 returns in all:

| Stretch | Shuffled | p |
| --- | ---: | --- |
| 20 rows, as scored | 4,851 to 4,969 | .17 to .65 |
| 20 merged calls | 4,727 to 4,849 | .03 to .20 |
| 20 merged calls, numbered anew after a call without a type | 4,637 to 4,811 | .01 to .15 |

The excess is at most 6%. The plan asked for 10% before calling phrases supported, so no reading supports them. But the merged readings are not a clean "no". A merged stretch covers more time, so slow drift in the mix of codas could also make this excess. We cannot tell the two apart here.

**2. Dominica did not follow the plan.** The program counted any two dates, not dates over 30 days apart, and gave 19 against 16.9. With 30 days it is 8 against 8.1. The shuffle also let two callers trade codas. Inside one caller: 8 against 7.7 (p = .60), or 19 against 17.8 on any other date (p = .32). [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) then showed that caller numbers start again in each conversation, so a number followed through a file can be several whales. Read by conversation: 172 runs, 7 returns over 30 days against 7.2 (p = 1.0), or 17 against 16.7 on any other date (p = .61).

**3. The planted test was too easy.** It traded codas inside the same cells that the shuffle uses. Writing one fixed phrase a clan over three neighbouring calls is harder to find:

| How often | Places | Found |
| --- | ---: | ---: |
| one per 200 runs | 53 | 0 of 20 |
| one per 110 runs | 97 | 12 of 20 |
| once every clan date | 195 | 20 of 20 |

## After the score
88% of the returns come from the Regular clan, so we looked at it alone and at the six others. Planted phrases, 10 runs each:

| | Real order | p | Planted: moved calls, found |
| --- | ---: | ---: | --- |
| Regular clan | 4,356 v 4,308 | .29 | 19: 4 of 10 · 32: 9 of 10 · 51: 10 of 10 |
| Six other clans | 578 v 592 | .84 | 11: 2 of 10 · 20: 8 of 10 · 29: 10 of 10 |

## What this does not show
- **Phrases rarer than about one a clan date** can be missed, and so can phrases where the third coda had no other to trade with (4,780 of 10,617 runs).
- **Longer phrases**, or phrases with a repeat inside, were not tested.
- **Who called is unknown** in S02. A phrase that one whale makes while others call would be broken up.
- **Order inside a day is another question.** [#1805](https://github.com/DenisSergeevitch/whales2human/pull/1805) and [#1852](https://github.com/DenisSergeevitch/whales2human/pull/1852) found some. This says only that it is not the same three codas from one month to another.

**Worth trying next:** several weeks of the same whales with the caller known.

## Credit
Codas: Hersh, Gero, Rendell, Cantor, Weilgart and colleagues (S02); Assayag, Gero, Paradise, Diamant and the Dominica Sperm Whale Project (S19A). The order of the Pacific calls follows @boris-timofeenko in #1805. The rule for one tag a day follows [T-1111](coda-context.md).
