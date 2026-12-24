# Plan: which other merged results on the click table change without the whales exposed to sonar?

Written on 2026-12-23. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) found that 32 of 150 tags in S429C are from whales exposed to sonar and left other people's pages open. [#2373](https://github.com/DenisSergeevitch/whales2human/pull/2373) recounts ours. This is the list for all others, as asked in [#2006](https://github.com/DenisSergeevitch/whales2human/issues/2006).

**Which programs.** Every command in the replay sections of `experiments/README.md` at `4ba6d7d26` that needs `clall.txt` and no other data. Each runs twice, unchanged: on the whole table, and through `without.py` with the lines of the 32 tags left out. No network, no writes, up to 400 seconds each. Runs that only plan, calibrate or measure power are skipped.

**What is reported for a program**

1. **Not run**: needs another file or library, or takes too long. Its result stays open.
2. **Same**: both outputs agree in every line. The exposed tags do not matter.
3. **Names an exposed whale**: it stops without them. Its result rests on an exposed whale, and the page should say so if it does not.
4. **Changed**: some lines differ. Then the main result of the page is read against the rule of its own plan: does the verdict change?

**A verdict changes** if the planned score falls on the other side of its own limit. A p that moves on the same side is no change. Side results that cross their limit are listed apart. Where no rule is written, the numbers are given without a verdict.

**What it cannot say.** Fewer whales give a weaker test, so a verdict that is lost is not refuted. No effect of sonar can be read from this. Nearly all exposed whales are from Norway.

**Seen before writing this.** That `companion_stop.py` changes in 2 of 72 lines, not which. Our own pages, #1953 and #2040.
