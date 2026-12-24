# T-2013 · Does the first call foretell how long a conversation will be?

**No link was detected, and a moderate one stays possible.** Off Dominica exchanges tend to open with a long call ([#1985](https://github.com/DenisSergeevitch/whales2human/pull/1985)). If that were a signal, the plainest thing it could tell is how much talk will follow. We found no such link: each click more in the first call goes with an exchange 1.7% longer, where chance alone gives −12 to +14% (p = .81). A change of 22% for each click would mostly have been seen, one of 11% mostly not. Five clicks more at 13% each would nearly double a talk, and that is not excluded.

2026-12-23 · planned test, nothing found, spent dates · @boris-timofeenko · [#2013](https://github.com/DenisSergeevitch/whales2human/pull/2013) · [Plan and power](../../experiments/first-word/plan.md) in [bff51b4](https://github.com/boris-timofeenko/whales2human/commit/bff51b405b2acca70b95c63c36cbbff21b6a7ef2), before any length was set against a first call · [Output](../../experiments/first-word/results/)

## Result

An exchange is a run of listed calls of any whale without a silence of 60 s: 129 on 22 tags and 14 dates, 21 calls in the median. First calls were dealt anew among the exchanges of one date and one place of the wearer.

| The exchange begins with the wearer | First call of 5 clicks or fewer | 6 clicks or more |
| --- | ---: | ---: |
| near the surface | 27 calls (40 exchanges) | 37 (19) |
| going down | 13 (14) | 18 (29) |
| going up or level | 12 (24) | 2 (3) |

**The second program** ranks the exchanges within each tag and knows no depth. After a long opening there are, if anything, fewer calls (p = .25) and less time (p = .06). The place explains the turn of the sign: exchanges on the way down open long more often and are shorter.

**The small number hangs on the limit of the surface, the answer does not.** @YevgeniyMovsesov wrote a program from the plan alone and found the same 129 exchanges and +1.7%. With the surface ending at 10, 20, 50 or 100 m in place of 30 it is −1.2, +2.6, −2.3 and −7.1% for each click, none with p below .20.

## What it means

- A long opening may say who calls, or that a talk begins. That it says how long the talk will last was not detected.
- In [T-1607](last-word.md) nothing announced the end of an exchange. Nothing was detected at its start either.

## Limits

- **The end of an exchange is the end of the marks.** 60 s without a listed call close it, and an empty stretch of the table is not proof of silence ([T-1487](../current/deaf-surface.md)). Only 54 of the 129 are followed by another listed exchange on the same tag within 10 minutes, the safeguard of [T-1607](last-word.md). On these 54 it is again +1.7% for each click (chance −17 to +19, p = .85, `followed.py`, asked for in review by @DenisSergeevitch).
- **Only a strong signal would have been seen.** 22% more calls for each click is found in 77% of made-up sets, 11% in 24%.
- A tag may hear an exchange from its middle on. Then its first listed call is not the opening.
- Two tags of one day may hear the same exchange and count it twice. The shuffles deal the two copies apart, so chance comes out a little too narrow (remark by @crimeacs). That could only have helped a positive result.
- One clan, dates used many times.

## What to preserve

- Set exchanges side by side only within one place of the wearer. Without it the way down makes long openings look like short talks.

## Credit

Calls: [S19A](../../SOURCES.md#s19a-retagged-deployment). Depth: [S06](../../SOURCES.md#s06-depth-and-posture). Both rest on the field work of the Dominica Sperm Whale Project. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
