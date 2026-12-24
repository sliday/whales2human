# Plan · Does a whole exchange tell what the tagged whale is doing?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · 23 December 2026

**This plan was not public before the score.** It was kept on our own computer with checksums. So treat the result as exploratory, not as preregistered. Below are the two notes as written, with "the user" changed to "the owner". Program names in them are those of our drafts: `exch.py`, `size2.py` and `run.py` are now [score.py](score.py), and the movement model is [states.py](states.py). `rule-exchange.md` is the first note.

## First note: is it worth it?

2026-12-23T04:36:07Z
### Can a whole exchange tell what the tagged whale is doing? Feasibility rule, written before exchanges were counted by situation

Exploratory. Known: F04 (kind of coda goes with dive state on these dates), our map (codas crowd at the start of a dive). Not known: anything about whole exchanges.
Open encounters only: 061, 078, 090+091, 103, 106, 115, 133+134 (sw16_133b left out, its wearer is never named). Held-out encounters stay closed, only their number of exchanges is counted.

Exchange: listed codas with less than 30 s between one start and the next, three codas or more.
Situation: what the tagged whale does for most of the exchange, in three robust classes from movement: going down (S6, descent), coming up (S5, ascent),
staying shallow (S0, S1, S2, S7). Rest and hunting have almost no codas.
Signs, 13: number of codas, codas a minute, median time between starts, share of starts inside another coda, mean duration, mean clicks, mean pace, spread of pace, shares of
1+1+3, 5R, 4R and long codas (7 clicks or more), number of kinds. The wearer's share of codas is left out of the main set: it may only show who is close to the microphone.
Signs are scaled inside each encounter. A linear rule with shrinkage is trained on the other encounters.
Score: for two exchanges of the same encounter in different situations, how often the rule ranks them right (0.5 = chance), averaged over the three pairs of classes, encounters weighted by exchanges.
Chance: the situations rotated against the exchanges inside each tag.

GO only if
  1. 60 or more exchanges from at least 5 encounters, each class with 15 or more from at least 3,
  2. a planted link that lets a perfect reader rank 80% of pairs right is found (p <= .05) in at least 80% of worlds, false alarms at most 7%,
  3. the same link in the held-out encounters, by their number of exchanges, is confirmed in at least 60%.
Worlds are made from real exchanges with the situations rotated. The real pairing of exchange and situation is not scored in this step.

#### Note after the first simulation (no real pairing scored)
The first worlds were too easy: a shift along random signs broke near-identities between signs (duration = clicks x pace), so a "perfect reader" was right in 98% at the smallest link. The link is now planted inside
the natural spread of the signs (their main components). Tags of one day hear the same exchanges, so the deciding count uses one tag a day, the one with most exchanges. The three conditions are unchanged.
One tag a day, 300 worlds: found 78%, confirmed 58%, both within error of the limits. Decided by one more run of 2,000 fresh worlds at the same link, written here before it ran. No further runs.

#### Outcome, 2026-12-23
NO GO by the rule. Condition 1 met with one tag a day: 64 exchanges, 7 encounters (going down 30 from 7, coming up 18 from 5, staying shallow 16 from 4). Condition 2 failed: found in 73.4% ± 1.9% (80% needed), false alarms 4.2%.
Condition 3 met: confirmed in 61.5% ± 2.1% (60% needed), held-out exchanges 14, 6, 6, 4. With all 91 exchanges, counting shared ones twice, 92% and 85%: too hopeful. A stronger link (perfect reader 86%) is found in 97% and confirmed in 85% (300 worlds).
The real pairing of exchanges and situations was not scored. Going on would be a departure from this rule and needs the owner's word.

## Second note: the plan of the run

2026-12-23T04:42:59Z
### Plan: does a whole exchange tell what the tagged whale is doing? Exploratory, run against our own power rule

The owner chose on 23 December 2026 to run it although a medium link is found in only 73% of made-up worlds (80% wanted). So "not found" excludes a strong link only (one found in 97%).
Exchange, situations, 13 signs, scaling, rule and score: rule-exchange.md and exch.py, unchanged. One tag a day, 64 exchanges, 7 open encounters.

MAIN: share of pairs from one encounter ranked right by a rule trained on the other encounters. p from 4,999 rotations of the situations inside each tag, one-sided.
  p <= .05: FOUND. Then the held-out encounters are opened once, with the rule from all open encounters and the movement model frozen now. p <= .05 there: CONFIRMED.
  Otherwise: NOT FOUND, they stay closed.
Planned beside it, never a verdict: the same without the two signs of size (an exchange may be long only because the situation lasts long), one sign at a time, each encounter left out.

Rivals to name if something is found: how long a situation lasts, faint codas lost at some depths, exchanges missing from the tables at the surface, one encounter, the time since tagging.
None of this shows that a listener understands anything. It asks if sound and situation go together at all.
All dates are spent: F04 saw a link of coda kind with dive state on the same dates.

## Added after the score

- "Its wearer is never named" was imprecise. The table names a whale for sw133b, but leaves `Focal` blank in all 157 rows, so no coda is credited to the wearer. The tag stays out. Pointed out by @siriusfreak in review.
- The programs were rewritten for this folder. The first ones scaled the signs while overwriting them, so that a side row came out as 90.6% instead of 89.8%. The two planned scores are the same in both, and in the recount.
- The first movement program chose at random when two labels filled 5 s each of a window. The table it made, [situations.csv](situations.csv), was frozen before the score and is the one used. The tie rule is now fixed, and [states-output.txt](states-output.txt) shows the score with 5 to 10 states.
- The first note reports 73.4% and 61.5% for a medium link. With the corrected scaling it is 72% and 57% ([power.txt](power.txt)), so the third condition was missed as well.
