# Plan · Which merged results move when the late depths of `sw15_091a` are put right?

Owner @Danikanik with Claude Code (Opus 5.6). 24 December 2026. Pushed before any program ran on the mended table. A follow-up inside #2611, because the audit met this error in T-1804 without looking for it.

**The error.** The depth record of `sw15_091a` lacks 11.23 s at 6,432 s ([T-429](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/next-click.md#a-clock-that-is-11-seconds-off)). The click times of S429C count those seconds. So after it the depths listed in the click table belong to 11.23 s later, and clicks joined with the depth record come 11.23 s late.

**Programs.** Every command in the replay sections of `experiments/README.md` at `bc7f460bc` that reads `clall.txt`, alone or with S06, and that runs here within 200 seconds without network and without writing. Commands that only plan, calibrate or measure power are left out, and programs that name the skip in their own code are listed apart.

**Repair** ([clock.py](clock.py)). The program is unchanged, only what it reads differs, and only for `sw15_091a` after 6,432.4 s.

- `depth`, for programs on the click table alone: click times stay, the listed depth becomes that of the depth record 11.23 s earlier.
- `time`, for programs that join clicks with S06 or with the coda table: click times go back by 11.23 s and the depth is read there. A program that uses a fixed offset between the clicks of 091a and 091b needs both clocks, so its change is read by hand.

**Reported.** Same output, or changed lines. For every changed output I read the main score against the rule of its own plan. A verdict changes only if the score falls on the other side of its limit. Changes of verdict are named to the owner here, no page is edited.

**Expectation.** Few programs change in more than the last digits, and at most one verdict changes: 091a is one whale on one of many dates, and 11 seconds are a median of 7 m in depth.

**Not covered.** `sw15_078c`, whose skip has no known length ([T-1798](https://github.com/DenisSergeevitch/whales2human/pull/1798) treats it), and programs that need files we do not hold.
