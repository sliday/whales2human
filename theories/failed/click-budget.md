# T-1926 · Does a sperm whale end a hunt after a set number of clicks?

**A strict budget of clicks is excluded. Whether time alone ends a hunt is not settled.** A sperm whale makes some 3,000 usual clicks in a hunt of 36 minutes. If it stopped after a set number of looks, a whale that clicks 10% more slowly would hunt 10% longer. On a scale where 0 is a hunt that ends by time and 1 one that ends by count, the planned slope is **−0.05 (−0.27 to +0.10)** over 1,077 hunts of 100 tags. **But 30 of these tags are missing from the list of tags that the authors used,** as @siriusfreak found, because these whales were exposed to sonar. Without them it is **+0.22 (−0.08 to +0.53)** on 70 tags, which the plan calls "neither". Both exclude 1.

2026-12-23 · a strict set number of clicks is excluded, time alone not settled · @boris-timofeenko · [#1926](https://github.com/DenisSergeevitch/whales2human/pull/1926) · [Plan, power and programs](../../experiments/click-budget/plan.md) in [735e22e](https://github.com/boris-timofeenko/whales2human/commit/735e22e96fe8fa5e9fb346403e73c5bd4270aeb1), before the length of any hunt was set beside its click gap · [Output](../../experiments/click-budget/results/)

## Why ask

Each click costs air that must be sent back through the nose, and gives one look at the water. A budget of clicks or of looks is one way in which a hunt could end. Oxygen or a clock is another. The two make opposite predictions about slow and fast clickers.

## Result

A hunt is clicking without a silence of 5 minutes. The gap is the median one of the hunt. Both are compared within one tag, with the greatest depth and the place in the record taken out.

| Slope of the length of a hunt on the gap of its clicks | Hunts | Slope | 95% |
| --- | ---: | ---: | ---: |
| **All tags, the planned measure** | 1,077 | **−0.05** | −0.27 to +0.10 |
| **Without the 30 tags that are not in the authors' list** | 625 | **+0.22** | −0.08 to +0.53 |
| Second program: hunts in a row of like depth | 562 pairs | −0.18 | −0.32 to −0.03 |
| Azores | 260 | −0.07 | −0.67 to +0.28 |
| Dominica | 143 | +0.40 | +0.19 to +0.72 |
| Gulf of Mexico | 84 | +0.69 | −0.32 to +1.28 |
| Norway | 99 | +0.01 | −0.70 to +0.42 |
| The 30 tags not in the list | 452 | −0.14 | −0.52 to +0.10 |

**The end of a hunt matters too** (`named.py`, after review). With a silence of 2 minutes as its end the named tags give +0.37 (+0.04 to +0.75), with 10 minutes −0.18 (−0.74 to +0.20), and all tags together −0.04 and +0.44 (−0.04 to +0.87). No version reaches 1 within its interval, except the 20 tags not in the list at 10 minutes.

On made-up hunts the interval told time from count every time. That overstates the power: the made-up sets have no ties within dates, and their interval is half as wide as the real one. **Corrected on 2026-12-23:** the first version gave 4,200 clicks in a hunt and a spread of 33% within a tag beside 16% for the time, as a simple sign of the same. The lists of some tags hold the fast clicks of the chase ([#1971](https://github.com/DenisSergeevitch/whales2human/pull/1971)). With usual clicks alone the spread is 24%, and on the listed tags 18% beside 16%, so the spreads say little. The slopes rest on time and gap and do not change. We had seen the first two numbers before the plan was frozen.

## What it means

- A hunting sperm whale does not run on a strict budget of clicks.
- A part of the end may still go with the count. On the named tags a slope of one half is just within the interval.
- Dominica stands apart (+0.40), and the seas were no part of the vote. In [#1920](https://github.com/DenisSergeevitch/whales2human/pull/1920) a pattern from Dominica failed elsewhere too. **Do not take Dominica for all sperm whales.**

## Limits

- **The 30 tags are of whales exposed to sonar.** The authors mark them so and drop them ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). The plan counted them in without knowing it. The result on the 70 other tags is the one to use.
- The gap varies by only 10% from hunt to hunt within a tag. Tags differ widely in their slopes, and the second program moves with the way its line is laid (recount by @siriusfreak).
- A hunt here is clicking between long silences, the whole deep part of a dive.
- Buzzes are partly missing from the table, so the count is of its clicks and not of all.
- What makes a hunt slow is not known. If slow hunts were cut short for another reason, that could hide a weak count.

## What to preserve

- Two rival stories that predict 0 and 1 for one slope make a test that gives an answer either way.

## Credit

Click times, depths and places: **Tiago A. Marques and colleagues**, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), with the field teams named there. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
