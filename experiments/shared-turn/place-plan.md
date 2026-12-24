# Second plan: is it the place, not the company?

Written on 2026-12-22, after the first score (+0.70 within 5 km) and before this one. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Two whales a kilometre apart pass the same slopes and the same food. If the place turns them, whales that pass it on different days should turn alike too.

**Test** (`place.py`). All pairs of hours, at least 24 hours apart, in which two whales, or one whale twice, were within 3 km of the same spot on courses within 60° of each other, each moving faster than 0.5 km/h. Score: agreement of their news, as in the first plan. Chance: the news of every whale turned by a random angle per six hours, 9,999 times.

**Rule.** One-sided p ≤ .05: the place has a part, and its size is the agreement. If not, and the upper end of the chance range is below 0.3, a lasting feature of the place is excluded as the main cause of +0.70.

**Power** (`--plan`). A place that makes 20% of the news is found in all of 150 tries, false alarms 6%.

**Also planned.** Two whales and one whale apart, 1.5 and 5 km, 30° and any course, at least 6 hours and at least 3 days apart.

**What stays open either way.** Food that is there on one day only.

**Seen.** The number of such pairs (3,140), not their agreement.
