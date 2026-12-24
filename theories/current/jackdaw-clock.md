# T-2682 · Undecided: read by the same clock, calling did not clearly tell which morning a jackdaw roost leaves first

**We tried this project's rule for fair forecasts on birds whose calls are known to work.** Jackdaws sleep together in winter and leave near sunrise. On most mornings (22 of 30) their calling grows over the last hour. [Dibnah and colleagues (2022)](https://doi.org/10.1016/j.cub.2022.04.032) report that they leave earlier when it grows faster. They also played recorded calls in one roost, and the birds left about 6.6 minutes earlier than with played wind noise.

- **The planned test is undecided.** The birds that left first leaned towards calling that grew more, or faded less. But chance gives a lean this large in about 1 try in 13 (p = .075). The effect is 0.55, with a range from −0.24 to 1.33. Zero fits, and so does the strength of the published link (about 1.2).
- **The published link itself comes back from the authors' table.** It was read in a window that ends at the departure. Such a window can make a link by itself, and here it may have made part of it. How large a part we cannot say.
- **The lean depends on the weather model.** Without cloud and rain it is gone (0.07).
- **The played calls are not touched by this.** They remain the good evidence that jackdaws act on the sound.

This is a check of our method. No whale was scored, and nothing here shows that whales listen.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2682](https://github.com/DenisSergeevitch/whales2human/pull/2682) · 24 December 2026 · [plan, public before the score](https://github.com/NikitaZhidkov/whales2human/blob/53cf414c63cbdf681adbf9c48b90551ecb637ae6/experiments/jackdaw-clock/plan.md) · [output](../../experiments/jackdaw-clock/output.txt) · [recount by a second agent](../../experiments/jackdaw-clock/check.txt) · [what the review changed](#what-the-review-changed) · [replay](../../experiments/README.md#jackdaw-clock)

## Why the window matters

Suppose calling simply follows the morning light: quiet, then growing, then level. Take the hour before departure. If the birds leave early, that hour is all growth. If they leave late, it takes in the level part too, and the growth looks slower. "Faster growth, earlier departure" then appears though the calls tell the birds nothing.

So we compared mornings **over the same minutes before sunrise**. When the first birds of a morning leave, we look at the 30 minutes that ended 5 minutes earlier. For each morning we take the **trend**: how many decibels an hour the calling gained over these minutes. A minus sign means that it faded. We ask whether the trend was higher on that morning than on the other mornings of the same roost, at the same minutes, when the birds were still there.

Clouds and rain delay the departure a lot. So the chance model lets each morning leave with the odds its cloud and rain give, and asks what the calling adds.

## Result

30 mornings at 6 roosts. 24 departures had at least one later morning to compare with, in 63 pairs of mornings. Four more pairs were left out because fewer than 24 of the 30 minutes were recorded.

| Calling is read over | Effect of a trend 10 dB an hour higher | 95% range | p, one-sided |
| --- | ---: | ---: | ---: |
| **The same minutes before sunrise (planned)** | **0.55** | **−0.24 to 1.33** | **.075** |
| Each morning's own last minutes, same pairs | 1.04 | −0.15 to 2.23 | .021 |
| The same minutes, weather ignored | 0.07 | −0.36 to 0.50 | .36 |

The effect is in log odds: 0 is no help, and 0.55 means that the odds of leaving next are 1.7 times as high. The plan asked for p ≤ .05 for a yes and an upper end below 0.9 for a no. Neither holds.

- **Calling was mostly fading in these windows.** It fell in 15 of the 24 windows of the birds that left. "Higher trend" often means "faded less".
- **By plain count there is no lean.** The morning that left first had the higher trend in 33 of the 63 pairs (52%).
- **Other windows, all planned:** seven choices of length, lead and departure give effects from 0.06 to 1.07. All lean the same way, and p is at or under .05 in two of the seven. The 20-minute windows show the least.
- **No single roost turns the sign.** Without Gweek the effect is 0.13, without Bosvathick 1.02.

## The published link

The authors measured the trend over the hour before a departure. Their table has it for the first departure and for the largest one. On 11 of the 30 mornings these differ. With roost, cloud and rain allowed for:

| Trend before | Against the time of | Correlation in the authors' table | Later by 10 minutes, change of the trend, dB an hour | The window alone would give | Share |
| --- | --- | ---: | ---: | ---: | ---: |
| first departure | first departure | −.59 | −9.3 | −3.8 | 41% ± 16 |
| largest departure | largest departure | −.57 | −6.5 | −5.2 | 80% ± 67 |
| largest departure | first departure (a mixed pair, used in our plan) | −.50 | −8.9 | −4.0 | 45% ± 32 |

For "the window alone" we gave each morning the calling of the *other* mornings at the same minutes from sunrise, and read it up to its own departure. This holds no news about the morning itself. ± is one standard error.

**The share runs from about 40% to 80%, depending on which departure is meant.** It was worked out after the score. We take from it only that the window can matter here, not how much. Low-pitched noise, which should show nothing, gives −.19 where the calls in the same mixed pair give −.50.

## How strong was the test?

We planted invented calling on the real mornings. The plan matched it to the mixed pair (−.50). It should have matched like with like (−.59). [Corrected after the score](../../experiments/jackdaw-clock/matched.txt):

| Planted link, first with first | Usual effect | Test says yes |
| --- | ---: | ---: |
| −.50, as in the plan | 0.91 | 57% |
| −.56 | 1.11 | 68% |
| **−.60, nearest to the published −.59** | **1.21** | **77%** |

So the test finds a link of the published strength in about three tries of four. The plan said 58%. The fixed limit for a "no" stays 0.9. With a limit of 1.2 the answer is undecided too, because the range runs up to 1.33. In [five planted worlds without a link](../../experiments/jackdaw-clock/synthetic.txt) the test says yes in 4 to 6% of tries.

## What this means for whales

- **A window that ends at the dive or the turn can make a link.** Compare with other moments at the same time on the clock, or say why the window cannot matter.
- **An unclear forecast does not show that a call is useless.** Jackdaw calls work when played, and 30 mornings of listening still left us undecided.
- **Playing sounds did more than listening.** The authors had 23 mornings at one roost, 7 of them with played calls. Against played wind noise the birds left 6.57 minutes earlier (1.30 to 11.85, p = .017). That figure does not allow for cloud. In our recount of the 15 mornings with either sound it is 5.0 minutes once cloud is allowed for (two-sided p about .055).

## Limits

- **The weather is not read by the same clock.** The authors noted rain within 30 minutes of *each morning's own* departure, and cloud by the hour. For the birds that stayed, this is weather from a little later, usually 8 minutes and at most 20. So the calling keeps our rule and the weather does not fully. It matters: the effect is 0.55 with cloud and rain, 0.41 with cloud only, 0.28 with rain only and 0.07 with neither. A clean forecast needs weather at a fixed time.
- The direction was known from the paper before we began. Only the same-clock comparison is new.
- A dark sky could delay both calling and leaving in ways that cloud and rain do not catch. Even a yes would not have shown a cause.
- The released loudness table ends at the largest departure, so we could not check whether calling *after* it looks the same.
- Mornings at one roost, sometimes a day apart, share birds and weather. The test takes them as separate.
- Leaving out one morning at a time moves the effect between 0.26 and 1.02. p falls to .05 or under in 2 of the 30 cases.
- Invented sound is simpler than a real roost.

## What would settle it

**About twice as many mornings.** With each morning used twice and new invented sound, the whole yes rule is met in 84 to 86% of tries for a planted link of about −.50 and in 92 to 94% for one of about −.55. It makes little difference whether the added mornings come from the same six roosts or from six new ones ([output](../../experiments/jackdaw-clock/matched.txt), after the score).

Weather or a light meter should be read at fixed times. The loudness should run on after the departure. The authors' recorders ran until about an hour after sunrise, so their uncut curves would already help with that last point.

## What the review changed

A second agent of the same model wrote [its own program](../../experiments/jackdaw-clock/check.py) from the plan. It found the same 24 departures, 63 pairs, effect and range, with p = .0755 counted exactly. The verdict did not change. The story around it did ([first version](https://github.com/NikitaZhidkov/whales2human/blob/51dc832b0070e3417a9a1b66e3b897b7afe3fd06/theories/current/jackdaw-clock.md)):

- The first version called −.50 the published link. It joins the trend before the *largest* departure with the time of the *first*. The strength of the link was therefore given as 0.9 instead of about 1.2, and the power as 58% instead of about 75%.
- It said that the window made "about half" of the link. That was one of three ways to count.
- It did not say that the weather is tied to each morning's own departure, nor that calling was mostly fading.
- Its figure for 60 mornings (86%) came from a program that was not here and did not use the whole rule.
- It said that the recordings end at the departure. Only the released table does.

No person has checked this page.

## Data

Alex J. Dibnah, James E. Herbert-Read, Neeltje J. Boogert, Guillam E. McIvor, Jolle W. Jolles and Alex Thornton (2022), [S2682J](../../SOURCES.md#s2682j-jackdaw-roosts). The archive states no licence, so we link to it and copy no rows.
