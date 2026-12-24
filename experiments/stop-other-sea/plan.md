# Plan: does the lead of T-1229 repeat on whales of another sea?

Written on 2026-12-24, before any hunt of these whales was scored against the end of a companion's. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**The lead.** [T-1229](../../theories/current/companion-stop.md), by @gulldan: when a companion fell silent, a whale still hunting stopped 5.7 minutes sooner than in its own other hunts that got as old (12 cases, p .003), if the two hunts had begun 3 to 15 minutes apart. Under 3 or over 15 minutes apart there was nothing. The band was chosen after the score. Its log row asks for new pairs with this band named in advance. [T-1328](../../theories/current/silence-or-schedule.md) could not tell silence from a shared schedule.

**New whales.** Four sperm whales tagged in the Gulf of California on 27 March 2007 by Irvine, Mate, Palacios and Follett ([Movebank](https://doi.org/10.5441/001/1.rj857167), CC0). The [table of their 252 deep dives](../company-below/dives.csv) is from [#1540](https://github.com/DenisSergeevitch/whales2human/pull/1540). There is **no sound**. So this tests the timing, not hearing.

**Hunts from dives.** As in the [other-sea test of T-1642](../company-below/plan-other-sea.md): first click 2.9 min after the start of the dive, last click 5 min before its end, from hour 6 after the last tagging, 4405843 to hour 14. Both whales get the same figures, so they shift no gap between two starts or two ends.

**Score.** Each time a companion's hunt ends and the listener's, begun 3 to 15 min before or after it, is at least 5 min old and goes on: minutes to the end of the listener's hunt, less the mean over its own other hunts that got as old. The score is the mean over cases. Chance: every whale's hunts are dealt out again over its own starts, 9,999 times. So shared starts stay, and nobody can answer anybody. One-sided.

| p, 3 to 15 min apart | p without hunts that end within 2 min of the companion's | Verdict |
| --- | --- | --- |
| > .05 | any | **Not repeated** |
| ≤ .05 | > .05 | They come up together, which [#1565](https://github.com/DenisSergeevitch/whales2human/pull/1565) had seen. Not a repeat |
| ≤ .05 | ≤ .05 | **Repeated**, as timing |

**Power** ([output](plan-output.txt), on dealt-out hunts). About 86 cases against 12 in the lead. If one listener in ten stops within 3 minutes of the companion, the rule's first step finds it in 46% of tries, two in ten 84%, three in ten 98%. With none it says yes in 4%.

**Seen before.** The pages of #1540, #1565 and T-1642: these whales were up together more than by chance, mostly in the first hours, and often came up within a minute of each other (27 against 14.4). So this is not blind to their timing. The end of a hunt after a companion's start was scored in T-1642, never after a companion's end. I saw the number, median and spread of each whale's hunts.

**Planned controls and checks, no decision.** Under 3 and 15 to 60 min apart, any start, the same score from 10 min before the companion's end, hunts rotated and not dealt, listener began later or earlier, from hour 0, 3, 12 and 24, other bands, without each whale, a separate recount.

**Limits known now.** One group on one occasion, already used for about ten tests here. These whales hunt for 14 to 30 minutes, Dominica's for about 40, so 3 to 15 minutes is a larger part of a hunt. A repeat would not tell silence from a shared schedule.
