# T-2635 · Two whales told apart at 99.4%: it holds on new days, for an unusual pair

**The published result holds, and we expected it not to.** In 2019 a network told two Dominica sperm whales apart by the timing of their
codas with 99.4% accuracy. The authors say openly that it was scored on the same 516 codas it had learned from. We left out whole days
instead. A simple rule still named the right whale for 95% of the codas and the authors' network, rebuilt, for 97%. Counting every day
equally, they score .98 and .97. For the simple rule, none of the other 41,183
ways to deal the names to the days did as well (p = .00002).

**But the pair is an easy one, and "new days" is not the same as "new years".**

- One of the two, 5722 (Fingers, an adult female), mostly makes four-click and seven-click codas. The other, 5727 (Scar, a male of 8 to 10
  years in 2005), mostly makes five-click codas. The number of clicks alone gets 89%.
- Fingers' seven-click codas were recorded only in February and March 2010. When the rule may learn from other years only, it names just
  170 of her 300 codas right instead of 285. Her four-click coda carries over all years, 169 of 169.
- Of ten pairs we could check, this one scores highest. For the seven pairs without Fingers the middle score is .78, where .50 is
  guessing.

So "99.4%" should not be read as how well sperm whales can be told apart.

*Words used here.* A **coda** is a short pattern of clicks. A **unit** is a family group that lives together. `4D` is a four-click coda,
`7D1` a seven-click one, `1+1+3` is two slow clicks and three quick ones, `5R1` is five even clicks.

[#2635](https://github.com/DenisSergeevitch/whales2human/pull/2635) · @solucas1 with Claude Code · design by Claude Fable 5.2, work by Claude Opus 5.6 ·
24 December 2026 · exploratory, reused recordings · [plan, public before the score](../../experiments/two-whales/plan.md) ·
[how to repeat](../../experiments/README.md#two-whales)

The claim is from Bermant, Bronstein, Wood, Gero and Gruber 2019,
[Deep Machine Learning Techniques for the Detection and Classification of Sperm Whale Bioacoustics](https://doi.org/10.1038/s41598-019-48909-4).
This page checks only its whale identification.

## Why we doubted it

A network can score high on codas it has already seen for reasons that have nothing to do with the whale. It can memorise them. It can
recognise the day, since 196 of the 516 codas come from 12 February 2010. Or it can recognise the year.

| Doubt | Test | What we found |
| --- | --- | --- |
| It learned its own codas by heart | Same network, names dealt to the days at random so that there is nothing true to learn, scored on its own codas | 68% to 90%, mean 78%, in ten runs. Always saying the commoner name would give 50% to 65%. The real names gave 99.6% in each of three runs |
| It recognised the day | Whole days left out | Score .980, against a mean of .485 for shuffled names. By codas 95.0%, against 97.1% when days are split at random |
| It recognised the year | Learning from other years only (added after the review) | **Partly true.** Score .935, still the best of all ways to deal the names, but only 75% of the codas and 6 of Fingers' 114 on 12 February 2010 |
| It counts clicks | Prediction from the number of clicks alone, days left out | .9296 against .9798. The plan called timing useless if the gap was .05 or less. It is .0501, which misses that line by .0001, so we do not count it as evidence for timing. Most of the score is *which* coda, not how it is made |

The score is the share of codas named right, averaged over days and then over the two whales. That is why .935 can go with 75% of the
codas: the failures sit on a few large days. As planned, we also shuffled names only between days of one year. None of the other 4,031
ways did as well (p = .0002).

## Day by day

23 whale-days on 18 dates. A coda's five nearest neighbours were taken from other dates only.

- **5722:** 285 of 300 codas right. All 13 days at 89% or better.
- **5727:** 205 of 216 codas right. The lowest of its 8 scored days is 4 March 2010, 65 of 75, or 86.7%.
- **No single day carries it.** Without any one date the score stays between .972 and .984.
- **The rebuilt network** scored .970 on left-out days. Its lowest day is one of four codas, three right.

## Other pairs

This was added after the score, so it is a lead and not a test. We took every named whale with at least five usable days and compared
all pairs inside one family. The young ones are 5727 and 5978, the other seven are adults ([ages](../../experiments/role-from-voice-plan.md),
from theses by Gero and Konrad).

| Pair | Unit | Codas | Score | p |
| --- | --- | ---: | ---: | ---: |
| **5722 and 5727, the published pair** | F | 516 | **.980** | .00002 |
| 5560 and 5722 | F | 585 | .971 | .000002 |
| 5151 and 5562 | U | 418 | .934 | .004 |
| 5561 and 5722 | F | 436 | .898 | .0002 |
| 5978 and 5987 | J | 259 | .820 | .017 |
| 5560 and 5561 | F | 421 | .812 | .0006 |
| 5981 and 5987 | J | 243 | .784 | .006 |
| 5561 and 5727 | F | 352 | .721 | .007 |
| 5560 and 5727 | F | 501 | .715 | .003 |
| 5978 and 5981 | J | 256 | .565 | .094 |

The pairs share whales, so these are not ten separate results, and the p values are not corrected for ten looks. Still, nine of ten are
below .05 (the last digit of p for large pairs comes from 20,000 shuffles, for the two top rows from all of them). **Choosing between two family members from one coda works better than guessing on days not used to learn.**

**Age alone does not explain the top score.** Young whales use more coda types than adults (Gero et al. 2016), and the published pair is
an adult and a youngster. But the four other pairs of an adult and a youngster score .565, .715, .721 and .820.

[Gero et al. 2016](https://doi.org/10.1098/rsos.150372) had already described Fingers as the female who made the coda `4D` "more
frequently and consistently" than two others of her unit, in every year. The machine-learning paper says only that it kept
whales with enough data. Yet its program removes by name three others with more codas than 5727 (371, 342 and 285 against 216), 5560
among them. We do not know the reason.

## What we could not test

- **Whether the two whales make the same coda in different ways.** They share almost no coda types: 5722 has two `1+1+3` codas, 5727
  has 126. The planned check inside one type had 3 codas to work with and abstained, as the plan required. So the result supports a
  personal choice of codas. It says nothing about a personal way of making one.
- **How the names got there.** In the 2016 study a coda was given to the whale whose pulse spacing matched. That does not use the
  rhythm, which is good for this test. We assume the names in this table were made in the same way.

## Limits

- Three families off Dominica, used by many pages here: the published pair from 2005 to 2010, some of the others up to 2016. Repeating this needs other whales.
- The task is to choose between two known names. It gets harder with more names. [T-1275](caller-by-type.md) reached 28% for one
  `5R1` coda among eight names, against 12.5% by guessing. The two results do not conflict.
- The network was rebuilt in current software from the authors' published program. It gave 99.6% where the paper prints 99.4%.
- The paper says the two whales were balanced to half each, 258 codas. The published program has no such step for whales, and it and the
  table give 300 and 216, the same sum. We cannot tell which version produced the printed numbers.
- That a coda gives away its caller to a program does not show that whales use it.
- A separate Claude Fable 5.2 agent recounted the main score, the click-count rule and the pair table before publication. It found no
  error in them and two omissions: the effect of the year and the age of 5727. Both are now above. It did not rerun the shuffled
  names, the left-out days of the network, or the checks on invented data.
- @siriusfreak [recounted this page](https://github.com/DenisSergeevitch/whales2human/pull/2635#issuecomment-8036890311) and corrected two
  roundings on it. The network and the invented-data checks were not part of that recount.
- Our first run rounded too coarsely and printed one impossible p of 0. It was fixed, and the score and the checks on invented data were run again. No conclusion changed.

## Closest results

[T-1275](caller-by-type.md), [T-1201](../failed/id-verification.md) and [T-1195](individual-repeat.md) ask who called inside one coda
type, on the same dates. The open [#2510](https://github.com/DenisSergeevitch/whales2human/pull/2510) compares names pair by pair inside a
type. [T-27](role-from-voice.md) asks whether the variety of a whale's codas gives away its age. None of them scores this paper's claim or uses all codas of a whale together.

## Next

Two family members who share their coda types, on days not in this table. If the score falls to guessing inside one type, what marks a
whale is its choice of codas. If it stays, there is also a personal way of making them.
