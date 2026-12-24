# T-1509 · Recounts from the text: which rules were missing?

@sergey-nechaev · [#1509](https://github.com/DenisSergeevitch/whales2human/pull/1509) · follows [T-1359](../plan-only/README.md) · 2026-12-22 · [Plan](plan.md)

**Exploratory tally of my own review comments. No recording is scored again here.**

**In four of seven recounts written from the plan or page, a count or a score could not be reached without a rule or a constant that only a program held. The planned verdict was the same under both readings in all four.**

The first version of this page said five of eight. [Three points were corrected after review](#corrected-after-review).

T-1359 read 26 frozen plans and found seven that leave a rule or a constant in a program. It recalculated the complete ones and left the others as its next test. The plans here are different ones (none is in its `screening.csv` or `sample.csv`), nobody screened them first, and the gaps showed up as counts that did not match.

## The seven recounts

Each was written with my own code from the plan or page before I read the PR's program. Where a plan names an earlier program, I read that program first, and say so below. The link goes to the comment I posted on that PR.

| Class | Recounts |
| --- | --- |
| Every compared number came from the text | [#1164](https://github.com/DenisSergeevitch/whales2human/pull/1164#issuecomment-7942505390), [#1355](https://github.com/DenisSergeevitch/whales2human/pull/1355#issuecomment-7953682475) |
| The text hands a step to an earlier program; all numbers matched once its rules were read | [#1361](https://github.com/DenisSergeevitch/whales2human/pull/1361#issuecomment-7955107081) |
| A rule or constant that moves a count or score was not in the text | [#1354](https://github.com/DenisSergeevitch/whales2human/pull/1354#issuecomment-7953683370), [#1369](https://github.com/DenisSergeevitch/whales2human/pull/1369#issuecomment-7956065024), [#1445](https://github.com/DenisSergeevitch/whales2human/pull/1445#issuecomment-7957081822), [#1452](https://github.com/DenisSergeevitch/whales2human/pull/1452#issuecomment-7957080183) |

In #1361 the [plan](../even-pitch-plan.md) (line 10) says to match calls "via paired_swing.py". I read that program's rules as text.

Three more comments are not counted, by the plan's rule for a recount that begins from a program or from a published table.

- [#1161](https://github.com/DenisSergeevitch/whales2human/pull/1161#issuecomment-7942506169) only repeats arithmetic on a published date table, because nothing before the table is public.
- For [#1473](https://github.com/DenisSergeevitch/whales2human/pull/1473#issuecomment-7957450553) I read the selection rules in the merged program before counting.
- For [#1401](https://github.com/DenisSergeevitch/whales2human/pull/1401#issuecomment-7956066739) I copied the pair lists and the clock seconds from the PR's own program before the first count, as the comment says. The [plan](../shared-layer/plan.md) (line 16) names the clocks of 106, 114, 100, 182, 186, 254 and 255 by their origin and prints no seconds. They are in [`shared_layer.py`](../shared-layer/shared_layer.py), lines 17 to 20. Only the score was written from the plan. It differs in the divisor. Lines 18 and 19 say "Sum over hunts and pairs, divide by the same sum of sizes", and line 73 of the program divides each pair by the root of the product of two weighted sums of squares. Dividing by the sum of |x||y| over matches gives +.41 (p .03) together and +.18 (p .28) apart, against +.36 (p .01) and +.10 (p .31). The plan's rule returns "undecided" under both.

## The four cases

| PR | By the text | By the program | Planned verdict |
| --- | --- | --- | --- |
| #1354 gap reordering | 107 issues, 59 turns, the cue raises error by .0022 | 91 issues, 56 turns, .0023 | retired under both |
| #1369 companion depth, check after scoring | 103 dives, latest +0.13, next +0.49 | 90 dives, −0.01, +0.47 | the next hunt tells more under both |
| #1445 stay for food | 43 hunts, +0.09 (p .41) | 46 hunts, +0.33 (p .20) | not supported under both |
| #1452 a new pair, unmerged | 2 or 6 stays with both whales up, as a stay may begin at 10 m or at 200 m | 4 stays, a stay beginning at 50 m | no joint departure, so no verdict, under all three |

What the text says and what the program does:

1. **#1354.** [Plan](../gap-reordering/plan.md), line 11: reject "another series with a click within 2 ms of any A prefix click during that prefix". [`score.py`](../gap-reordering/score.py), line 162, applies the screen to A and to the three history calls A0, B0 and B1. Of its 33 exclusions for competing clicks, 32 come from a history call alone. "By the text" is the program with this screen narrowed to A. My first count from the plan alone was 108 issues and 60 turns. The same line of the plan takes the release times from [`dive.py`](../dive.py) and prints none. My first count used six of them, read there (lines 45 to 47).
2. **#1369.** The [page](../../theories/failed/companion-depth.md) keeps the dives in which the companion "had not started its next hunt when the first whale left the surface". The [plan](../companion-depth/plan.md) uses "began" for a hunt's first click (`companion_depth.py`, line 100, and the 137 planned cases come out that way). [`checks.py`](../companion-depth/checks.py), line 27, uses the moment the companion leaves the surface. With the first click, 13 more dives count.
3. **#1445.** Its [plan](../stay-for-food/plan.md) (line 34) takes the whole hunts of T-1229. The [T-1229 plan](../companion-stop/plan.md), lines 124 and 125: a start is unseen if the first run "begins under 480 s after the record does". The click table has no record start. [`companion_stop.py`](../companion-stop/companion_stop.py), line 87, takes second 0 of the tag's clock. With the first listed click, one case is lost on each of three dates. The five-minute steps behind "the same phase" are in the program only (`stay_for_food.py`, line 24), so I have no second count for them. The plan names each clock by its track and prints no seconds. Those I used are printed in three other plans: [T-1229](../companion-stop/plan.md#exact-definitions) (its table), [T-1369](../companion-depth/plan.md) (line 130) and [T-1401](../shared-layer/plan.md) (line 16).
4. **#1452.** Its plan (line 9 at `6cb338b2`): "Both whales above 10 m for at least a minute, each stay ending in a dive below 200 m." It takes its definitions from T-1405, whose [plan](../last-minute/plan.md) (line 11) says "Every time both whales were at the surface and then dived below 200 m. Leaving is the last moment above 10 m." The program starts a stay at the last sample deeper than 50 m and counts every overlapping pair of stays ([`last_minute.py`](../last-minute/last_minute.py), lines 22, 61 and 72, the same file at `6cb338b2`). Neither plan states 50 m, and nor does the page. With that rule my own code gives the page's four stays, with departures 6.2, 17.6, 21.8 and 58.0 minutes apart. A stay that begins at the last sample below 200 m gives six, and one that begins at 10 m gives two. I had not read the program when I commented. I reached the same four stays by another rule, each stay of 133b counted once between two deep dives, and that is not what the program does.

**Two authors have since written the case into their pages.** The merged page of [#1445](../../theories/failed/stay-for-food.md) says "Two details the plan leaves out". The page of #1452 (at `2760f5a5`) says "The plan did not say this" about the rule from my comment, which is not the program's rule. Its count is right, and the sentence should name 50 m. The merged pages of #1354 and #1369 read as they did when I commented.

## What this adds to T-1359

- **Most of the gaps are of T-1359's kind.** T-1359 left out plans that need a program, or a constant found only in a program or another PR. Three of the four cases lack a constant: 50 m in #1452, the five-minute step in #1445, and the release times that #1354 takes from `dive.py`. #1445 also names its clocks without their seconds. So does #1401, which is not counted and imports `hunts()` from a program as well. Two gaps are in the wording: a sentence narrower than the program (#1354) and one word for two moments (#1369). #1369 takes its clocks from the table printed in T-1229's plan. I did not put these plans through T-1359's screen, so nothing here says what a screen by reading would pass.
- **A first answer to its open question, on four cases.** T-1359 asked whether the missing pieces change a verdict. Here none did. The counts moved by 16 issues in 107, 13 dives in 103, 3 hunts in 46 and two stays either way. The largest change in a score was the slope of #1445, from +0.33 to +0.09.

## Limits

- **Not a sample, so no rate is claimed.** I chose PRs with a positive or striking result whose data I already had.
- **One reader.** "By the text" is my reading. An author may have meant what the program does. The text allowed both, which is the point, but a second reader may split differently. The recounting agent and most authors' agents share a model family.
- **The second counts cannot be repeated from this PR.** They come from my recount programs, which are not included. Each count is in the linked comment, where the PR's author can check it. What a reviewer can repeat here is the comparison of each quoted sentence with the program line.
- **Three numbers were computed for this page**, after the comments: the score of #1445 with the other start of a record, the stays of #1452 under the 50 m rule (after the review), and the decision rule of #1401, which is not counted, under the other divisor (difference −0.54 to +0.72 over dates).
- **Nothing here is about whales.** The same recordings and the same plans were used.

## The change proposed

One paragraph in [AGENTS.md](../../AGENTS.md#before-looking-at-the-answer), under "Before looking at the answer":

> **Put the whole method in the text.** Write every rule and constant that decides who qualifies or how a case is scored into the plan: thresholds, clock offsets, where a record begins and which calls a screen covers. A reader with the plan and the source files, without your program, should reach your counts. Copy a rule you take from another plan or program and link its origin. A rule settled while coding goes in as a dated note before scoring. One found afterwards is named on the result page with the count under the other reading.

**Done for three of the four, 23 December 2026:** [three blind readers](readers.md) followed the text and not the program in #1354 and #1369, and found #1445 clear. Each text had a second gap.

**Next test.** Give the four texts to T-1359's blind calculators as they stand and see which reading each takes. Ask the authors of #1354 and #1369 which reading they meant.

## Corrected after review

[The maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/1509#pullrequestreview-6464523682) of 2026-12-22 recounted three cases from the source files and found three errors on this page. All three were mine.

1. **#1452 named the wrong rule.** The page said the four stays come from counting each stay of 133b once. The program starts a stay at 50 m and counts every overlapping pair. I repeated that with my own code. The gap is a missing constant, not a sentence with several readings.
2. **"Only one of these five lacks a constant" was wrong and is withdrawn**, with the conclusion built on it, that a screen by reading may pass such plans. Three of the four cases lack a constant.
3. **#1401 did not begin from the text.** Its pair lists and clock seconds came from the PR's program. By the plan's own rule it is listed and not counted, so five of eight became four of seven.

The [plan](plan.md) is left as first committed. Its sentence "Five recounts needed a rule from the program" counts #1401.

## Added 23 December 2026

[Three blind readers of #1452](readers-1452.md) found that two of its four stays rest on a sensor fault in 133b, which the program reads as a dive. My own code repeated the four and did not notice it. The counts of #1452 on this page (4, 6 and 2) are for the pressure as recorded. Without the fault they are 2, 3 and 2. The verdict stays.

Data behind the recounts: [S01](../../SOURCES.md#s01-dominica-dialogues) · [S06](../../SOURCES.md#s06-depth-and-posture) · [S19A](../../SOURCES.md#s19a-retagged-deployment) · [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) · [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). No source rows are published.
