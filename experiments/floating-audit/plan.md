# Plan: which published results read a floating tag as a whale?

Written on 2026-12-24 before the first run. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by @boris-timofeenko shows that sixteen of the 27 depth records of S06 go on after the tag had left the whale at 130 to 610 m. The tag floats up for 7 to 45 minutes and then lies at the surface. In depth it looks like a slow ascent and a rest, in posture like a whale that holds still. That PR rechecks its author's programs and says that nobody has checked the pages of others. Two of our own pages turned out to use it.

**What runs.** The published commands that read S06, as listed by @sergey-nechaev in [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032) for `main` at `4ba6d7d26`, with the runner of that PR (`audit.py`): every block of a page in its own order, no network, writes only to its own folder, two minutes per command. In place of the repair of sensor faults stands `floating.py`, which ends the sixteen records at the moments of #1953. Every command runs raw and cut. If the outputs differ, raw again, so that random lines do not count.

**What is reported**

1. How many commands print the same, differ, or could not be tested, and why.
2. Which **verdicts** change: the planned score of a page falls on the other side of its own written limit.
3. Which pages keep the verdict but print a sentence or a side result that no longer holds.

I read the page and its written rule for every command whose output has another word of verdict, a changed sign, or a p on the other side of .05 or .01. Of the other differing pages I read those whose totals move by more than 5%.

**Forecast.** At least a quarter of the tested programs differ, because most of the sixteen tags are used often. At most five verdicts change. More than ten would mean that the depth results of this project need a new look as a whole.

**What it cannot say.** A tag that came off near the surface leaves no such sign, so more records may be too long. The moments are not ours and are good to about a minute. Fewer minutes make a test weaker. A verdict lost is not a result refuted, and the same output does not show that a study is right.

**Seen before writing this.** The recheck in #1953 of 24 programs by one author. Our own two pages. The table of #2032, which says what sensor faults change.
