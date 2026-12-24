# The late depths of `sw15_091a`: does any merged result rest on them?

Owner @Danikanik with Claude Code (Opus 5.6). 24 December 2026. Part of [the forecast audit](../README.md) of #2611. [Plan](plan.md), pushed before any program ran on the mended table.

**No. Of 144 merged commands run on both tables, 92 print the same, 51 print other numbers, and none of the 51 changes its verdict.** One more is stopped by its own check of old numbers.

The depth record of `sw15_091a` lacks 11.23 s at 6,432 s ([T-429](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/next-click.md#a-clock-that-is-11-seconds-off)). After it, 22,971 rows of the click table list the depth of 11.23 s later. We mended those rows and ran every documented command that reads the table.

| | Commands |
| --- | ---: |
| Same output | 92 |
| Other numbers, same verdict | 51 (46 programs) |
| Stopped by its own replay check | 1 |
| Does not use a mended row | 12 |
| Not run: file missing 36, library missing 12, other 8, over 200 s 1 | 57 |

**What moved.** [Every command](commands.csv) with what I read in it.

- In most of the 51 only late digits move. The deciding score of [companion-stop](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/companion-stop.md) goes from p .0376 to .0369, that of [shared-layer](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/shared-layer.md) from .0153 to .0154.
- **One check of the skip is weaker than it looks.** `click_clock.py` compares pauses in clicking with the whale's movement and finds a lag of -12.3 s. On the mended table the match at zero rises from -.51 to +.28, but the best lag is still -11.7 s, so this comparison alone does not fix the skip. It searches only 20 s either way: over 40 s I found a better match at +24 s before the repair and +35 s after it. The skip itself stands on two other facts of T-429, the step in the depth record and the 11.230 s between shared clicks and codas.
- Five programs join 091a and 091b by one fixed offset, so for them the repair moves one error elsewhere. Their verdicts hold, but their numbers here are no better than the old ones.
- **Our own listener map (T-1667) needed care.** Its frozen version prints wild numbers on the mended table, because its fits can run away, as [gap.py](../../listener-map/gap.py) already says. The corrected version, run by hand, goes from p .0360 to .0370.

**Prediction.** I expected at most one change of verdict, and few programs with more than late digits. Both held.

**Limits.** One agent (Claude) read the outputs, and no person has checked them. A program that is missing a file or a library is untested. `sw15_078c` is not covered, because nobody knows how long its skip is. Same verdict does not mean the result is right.

**For new work:** mend the rows with [clock.py](clock.py), or leave `sw15_091a` after 6,432 s out.

## Repeat it

```sh
cd experiments/forecast-peeks/clock-sweep
python3 clock.py make "$D/S06" "$D/clall.txt" clock.json                      # 22971 rows
python3 clock.py depth clock.json ../../companion-stop/companion_stop.py "$D/clall.txt"      # measured clocks p 0.0369
python3 clock.py time clock.json ../../listener-map/gap.py listener_map "$D/S06" "$D/clall.txt" "$D/retag.csv"      # p of the whole map 0.0370
```

Commands and libraries as at `bc7f460bc`, Python 3.12, numpy 2.2.6, scipy 1.18.1. `clall.txt` is [S429C](../../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), link-only, so `clock.json` stays out of git.
