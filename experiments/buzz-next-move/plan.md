# Plan: do one whale's feeding clicks tell another's next move?

Written on 2026-12-22 before any buzz of one whale was put beside a move of the other in this program. Claude through Claude Code, for @kateryna-che. **Exploratory:** all four dates were used here many times. Second part of T-1655. The [first part](../day-talk/plan.md) had no known caller or listener. This one has both.

**Why.** Pages here have asked about one move at a time: depth, the next buzz, the end of a hunt, the rest at the surface. Nearly all said no. None asked about *any* next move at once, and none gave the size of a link that can be ruled out for each.

**Source.** [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen and colleagues, a row a minute for each tagged whale. The hash is in the [program](next_move.py). Linked only.

**Who.** Sender and listener both wear a tag, and the team marked each wearer's own buzzes, the bursts of fast clicks at the end of a chase. Four dates, nine whales, six pairs, each taken both ways: 241a/b, 244a/245a, 255b/c/d, 259a/b. Double tags on one whale are left out. Only minutes the authors' baseline mask keeps for both whales.

**Move.** The authors give each minute a state. A move is a change of state in the next minute, from one of four: surface, descent, search at depth, ascent.

**Cue.** In how many of the last five minutes the sender buzzed, known at the end of the minute.

**Beyond what.** The listener's state, the minutes it has spent there, its own buzzes in the last five minutes, and whether the sender is itself searching at depth.

**Comparison.** The sender's whole record is slid against the listener's by at least 20 minutes, 4,999 times. That keeps the sender's own rhythm of dives and buzzes and breaks only the timing between the whales.

**Score and rule.** One slope for each state, so a buzz may hurry one move and delay another. The sum of the four squared z values against the same sum after sliding. **At p of .05 or below: a lead.** Above: not shown. Then the interval of each slope says how large a link is still possible.

**What a lead would not mean.** Whales that dive in step or meet the same prey give a link without listening. So a lead must also beat the sender's buzzes of the *next* five minutes, which nobody has heard yet. It counts for listening only if the past buzzes tell more than those.

**Power** ([output](plan-output.txt)). Outcomes drawn from the listener's own past with a planted slope in all four states, up or down at random. Odds 1.1 times higher or lower for each buzz minute are found in 55% of tries, 1.2 times in 100%. With nothing planted 6% are found, close to the 5% meant.

**Seen before writing this.** Minutes and moves in each state, buzz minutes in each state over all whales, and the published pages on these dates. The nearest are [T-1445](../../theories/failed/stay-for-food.md) (no longer hunt after a companion's buzzes) and T-1643 (no shorter pause).

**Known limits.** Nobody measured that a buzz reached the listener. Buzzes are faint. The state of a minute comes from the authors' model, which also uses the listener's own buzzes and the minutes after it. Usual clicks are not listed, so they enter only through the sender's state.

**Planned checks, no decision.** Windows of 2 and 10 minutes. Without the sender's state. Each date left out. The sender's state itself as the cue. How much the listener's own past tells on a date left out, beside how much the sender adds. A separate recount.
