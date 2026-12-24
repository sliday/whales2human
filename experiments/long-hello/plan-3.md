# Third plan: does another whale join sooner after a long first call?

Written on 2026-12-23 after the second score of this folder and before any time to join was set against the first call. Owner @boris-timofeenko, written by an AI coding agent.

**Question.** Whales off Dominica begin an exchange with a long call. If it calls others in, another whale should call sooner after it than after a shorter first call. The page foretold this: 7 clicks or more against fewer, after a silence of a minute, sooner, one-sided.

**Seen.** How many exchanges another whale joins at all, 94 of 129, and how many begin with 7 clicks or more. Not the two together. In [T-258](../../theories/failed/opener-invites.md) a first call after a silence was compared with other calls and met too few cases. Here first calls are compared with each other.

**Data.** S19A, 22 tags, 14 dates, all spent. Exchanges after 60 s without a listed call. The roles in the table tell one whale from another within a tag. A missing call in the table is not silence, so a join that was not listed counts as none.

**Score.** Seconds from the end of the first call to the first call of another role, at least 0.5, and 60 if none comes. Logarithms. Long against shorter first calls within one date and one place of the wearer (depth under 30 m, going down by more than 10 m in 20 s, or neither), places weighted by their size, dates pooled.

**Vote:** sooner after a long call with one-sided p < .025, both with first calls dealt anew within date and place and by sign flips over dates.

**Rival.** Long calls may come when more whales are near. Not to be told here.

**Power, before the score:** 126 exchanges, 40 with a long first call, 8 dates that have both kinds in one place. Joining in half the time would be found in 37% of made-up sets, in a third of the time in 69%. **So this test sees only a strong pull. Nothing found will mean little.**

**Second program:** `join_check.py`, no shared code and no depth: share joined within 10 s, by tag.
