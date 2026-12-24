# Plan · Does the ending rule need a listener?

Frozen before the end of any buzz was measured. Claude Opus 5.6 for the contributor. 23 December 2026.

[W01](../../discoveries/closing.md) says: in a fast call, a long gap from click nine on leaves room for at most two more clicks. It has been called whale punctuation. A mark is made for somebody. So we take the same rule to clicks that are made for nobody: hunting buzzes, the fast series that end a chase. The same head makes both sounds, at a like pace.

- **If the rule needs a listener,** a long gap near the end of a buzz should say nothing about how many clicks are left, beyond counting clicks.
- **The rival is the body.** This may be how a sperm whale stops any fast series. Then the rule works in buzzes as well.

We expect the rival to win. The buzz data are described by their authors as having a last phase in which the rate falls.

**Closest result.** [T-1762](../../theories/current/rhythm-universals.md) by @boris-timofeenko: ordinary hunting clicks, 0.2 to 2.5 s apart, end about 7% late. It left out buzzes and says that its result does not speak about limits that act only in fast series. This plan tests those. **What would tell the two apart:** the number of clicks left after the first long gap, in buzzes that end in silence.

## Data

| | Source | Used for |
| --- | --- | --- |
| Calls | [S01](../../SOURCES.md#s01-dominica-dialogues), the 115 calls of the launch comparison | templates and yardstick |
| Buzzes off Dominica | [S744C](../../SOURCES.md#s744c-buzz-counts), Zaffina et al. 2026, `buzz_clicks.csv` and `buzz_events.csv`, 3,686 buzzes of 20 whales | **the test** |
| Buzzes off Norway | [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) and [S101B](../../SOURCES.md#s101b-buzz-tables), Isojunno and Miller 2018, 28 males | the same score once, after the verdict on Dominica |
| Buzzes off the Azores | [S744A](../../SOURCES.md#s744a-azores-click-trains), Tønnesen 2020, one whale | numbers without a vote |

The Dominica buzzes and calls come from the same tag programme and years. The release hides names and dates, so encounters shared with S01 cannot be matched. That is no harm here: the calls lend their lengths and limits, and no whale is compared with itself.

Usable by the definition below, counted only: 2,836 buzzes of 20 whales off Dominica, 1,145 of 27 off Norway, 76 of the one off the Azores.

**A buzz** is the release's own definition, by the clock and not by ear: clicks less than 0.2785 s apart. So nobody chose the last click, and a gap of 0.1 s can occur in it. We take buzzes of 60 clicks or more **followed by at least 1 s of silence**. Otherwise a slowing buzz may only be turning into search clicks. Norway: the same definition on the click table. One audited buzz must cover the middle of the series, its audited end must lie within 0.3 s of the last click, and 1 s of silence must follow in both tables.

**Seen so far.** Numbers of buzzes and clicks, median rates, lengths of the pauses, the first rows of the tables. The authors write that the rate falls in a last phase, and for Norway that buzzes often end with unevenly spaced clicks. In more than half of the Norwegian series the audited end is not the last click of the series. No gap near the end of a buzz was measured. The outcomes of the calls are published. Our own version of the rule, written from the page, gives its counts: 71/74 and 52/54 against 32.67, in the Pacific 268/285 and 123/129 against 105.17.

## The score

Buzzes are faster and much longer than calls. So each call lends a **template**: its number of clicks *n* (9 to 25) and its limit in units of its own pace, *r* = 100 ms / pace (1.7 to 3.3). Every template is laid over the last *n* clicks of every buzz.

1. The pace is the median of the first six gaps of the piece. If the larger of its first two gaps is at least *r* times the median of the six after it, those six are used. That is W01's step 2.
2. From click nine on, the first gap of at least *r* times the pace makes the rule fire. It is **right** if at most two clicks are left.
3. **Counting alone:** of the 115 calls that reach this click, the share that ends within two more. A rule that knows nothing about the end scores this much.
4. **Skill** = (right − counting) / (1 − counting). One is perfect, zero is no better than counting.

On the calls themselves the rule fires in 64.3%, is right in 95.9%, counting gives 62.4% and the skill is **0.892**.

Whales count equally. The 95% interval draws whales anew. A whale needs 20 forecasts.

**Controls.** The same pieces cut at a random click in the middle third of each buzz. And the rule in milliseconds: any opening up to 60 ms, limit 100 ms.

## Verdict, in this order

1. **Belongs to calls:** the upper end for how often it fires is at most 16% (a quarter of the calls).
2. **No verdict:** it fires in the middle more than half as often as at the end. Then lost clicks make the long gaps.
3. **Works without a listener:** lower end of the skill at least 0.446 (half of the calls) and it fires in at least 32%.
4. **In between:** rule 3 holds only for the version in milliseconds.
5. **Belongs to calls:** upper end of the skill at most 0.223 (a quarter).
6. Anything else is in between.

**Reported without a vote:** the rule with its own numbers (30 to 60 ms and 100 ms) on the pieces that qualify, clicks left when it fires, and the measure of T-1762, the last gap over the median of the five before it, against the 12th gap from the end. If the rule fails and the last gap is still over 10% late, buzzes slow down in a way of their own.

## Can the test tell?

Made-up buzzes, 60 for each of 20 whales, 2% of the clicks lost:

| Planted ending | Fires | Right | Skill | Verdict |
| --- | ---: | ---: | ---: | --- |
| Stops dead | 1% | | | belongs to calls |
| Ends like a call | 95% | 94% | 0.89 | works without a listener |
| Slows down over 10 clicks | 99% | 32% | 0.10 | only in milliseconds |
| over 20 | 69% | 8% | 0.00 | belongs to calls |
| over 40 | 34% | 58% | 0.04 | belongs to calls |

So it does not ask whether a buzz slows down at all. It asks whether it stops the way a call stops.

## What a pass would not show

That calls carry no mark. A listener can use a habit of the body. It would show that nobody needs to be addressed for the rule to work, so W01 is no evidence of punctuation. Other whales may also overhear a buzz. A buzz ends because the prey is caught or lost, a call for reasons of its own.

**Check:** a second program without shared code, before the page is written.

[score.py](score.py), [rule.py](rule.py) and [buzzes.py](buzzes.py) are frozen with this plan.
