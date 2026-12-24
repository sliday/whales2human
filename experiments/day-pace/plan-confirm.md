# Plan 2: from hunt to hunt, does the pace of two whales rise and fall together? Pairs not used before

Written on 23 December 2026 after the first test ([plan.md](plan.md), [output](output.txt), [hunts](output-hunts.txt), [checks after it](after.txt)) and before any link between the hunts of the pairs below was computed. Public before the score, as a draft PR.

## Why

Two whales wear tags on one clock. When one hunts at a faster pace than it usually does, does the other too, in the hunt that overlaps? Each whale is compared with itself, so size and family cannot make this.

In the first test this had no vote, because it was too small by our own rule. It gave r +0.56 on 8 pairs and 46 hunts. **That was too kind.** Its chance level shuffled the hunts, and a pace that drifts slowly over a day makes two strangers look alike. With strangers as the chance level the same 46 hunts give +0.50, p = .007, and with the wider rule below +0.35, p = .029, on 10 pairs and 61 hunts ([confirm-old.txt](confirm-old.txt)). Two days, 19 March and 1 April 2015, carry much of it.

## Data

S429C, click times and depths, cleaned as in the first plan. Pairs that the first test did not use and whose tags can be put on one clock:

| Day | Tags | Hunts | Clock |
| --- | --- | ---: | --- |
| 10 August 2010, Azores | pm10_222a, b | 5 | start times printed to the minute |
| 16 August 2010, Azores | pm10_228a, b | 13 | the same |
| 10 September 2003, Mediterranean | sw03_253a, b, c | 7, 5, 5 | clicks on two lists (T-1326) |
| 24 April 2014, Dominica | sw14_114a, b | 7 | tag-on log of S19A, no shared sound confirms it |

6 pairs, 4 days, 42 hunts. sw14_106a/b and sw15_100a/b have only two such hunts and drop out by the rule of four.

**Seen before:** the mean pace of each of these whales entered the first vote. How it changes from hunt to hunt was not looked at. Other pages here have used these days for other questions.

## Measure

1. Hunts and minutes as in the first plan, ten minutes with a pace or more. The change of pace with depth inside a whale is taken out.
2. Two hunts belong together if they share five minutes or more. The pace is that of the whole hunt. Four such hunts or more make a pair. This rule was chosen on the opened pairs and on the number of new hunts. It is weaker on the opened pairs than the first one.
3. The correlation of each pair, each weighing its hunts less one.
4. **Chance: strangers.** In place of one whale of the pair comes a whale of another day, with as many of its hunts in a row in their own order, 4,999 times. That keeps the slow drift.

## Vote

One. **It passes with a one-sided p of .05 or less against strangers.**

| | We write |
| --- | --- |
| passes | Found again on unused pairs: the pace of two tagged whales rises and falls together from hunt to hunt |
| fails | Not confirmed. A link as strong as 0.5 counts as unlikely only if fewer than 5% of made-up worlds with it read as low |

**Foretold:** it passes, with +0.3 to +0.5.

**What it can see** ([confirm-planted.txt](confirm-planted.txt), real companions replaced by strangers): a shared part of 0.5 is found in 94% of worlds, 0.4 in 66%, 0.3 in 32%, none in 4%. So if the truth is +0.35, as in the wider rule above, we miss it about half the time.

## Beside, no decision

Each day left out. Ten minutes shared and the pace of the shared part only, as in the first test. The hunt before or after in place of the shared one. The Mediterranean day needs a look of its own: sonar was tried on tagged whales that week (Pavan 2004), and both whales would have heard it.

## What it cannot show

The likely reason is the same layer of prey or the same bottom under both. A pass would be a shared situation. It would not show that one whale listens to the other.
