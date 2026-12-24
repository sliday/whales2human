# Plan: do our accepted results stand without the whales that were exposed to sonar?

Written on 2026-12-23 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by @boris-timofeenko, after a review by @siriusfreak, found that 32 of the 150 tags in the click table S429C are from whales exposed to sonar. The table does not say so. The authors of the table mark them in another file and leave them out. #1953 corrects its author's own pages and asks others to look at theirs. These are ours.

**Which tags.** The 32 names printed in #1953 (`exposed.txt`). @siriusfreak repeated that list from the authors' file. We did not read that file. The mark holds for a whole record, also for its hours before the sonar.

**What is recounted.** Three merged results take every tag they can use. Tags are chosen as in the merged programs, then the exposed ones are dropped. Rules, seeds and numbers of draws stay.

| Result | Tags as merged | Without exposed tags | Rule |
| --- | --- | --- | --- |
| T-1387, back to the depth of a good hunt | 35 tags, 29 dates, 379 hunts | **17, 14 dates, 155** | one-sided p ≤ .05: "a good hunt is followed by the same depth" |
| T-1376, does the last dive count more | 43 tags, 421 dives | **32, 310** | p ≤ .05/3 for each of length, silence and depth |
| T-1930, strangers that pass for companions | 50 tags, 527 hunts | **38, 394** | no verdict, shares of studies that pass |

For T-1387 the opposite sign, found after its score, is recounted two-sided in the two forms its page gives in bold. It counts as weakened if either p rises above .05.

**What is only corrected in words.** T-1351, T-1357 and T-1362 used one exposed pair among 14 and give their scores without it. But both far pairs of T-1351 (182a/b, 186a/b) are exposed too, and its page does not say so. T-1328 took only the minutes that the authors call baseline from its Norwegian tags. T-1338 and T-1349 rest on an exposed pair and cannot be recounted without it.

**Power** (`--plan`). T-1387: a whale that covers half of the usual change of depth after its best hunt is found in 87% of made-up worlds (100% with all tags), three quarters in 26% (57%). So a "not shown" is weaker than it was. T-1376: a likeness of .3 is found in 78% (84%).

**Seen before writing this.** All merged scores, among them those without any Norwegian tag: T-1387 -.14, p .89; T-1376 p .0005 for silence and depth; T-1930 56%, 30% and 8%. The recount adds only the three or four Norwegian tags that were not exposed. So it is a correction and no new evidence.

**What it cannot say.** Whether sonar changed anything. The exposed whales are nearly all males off Norway, the others mostly not.
