# What does the tempo of `1+1+3` go with? Rules and outcomes

@AndreyBobrov with Claude Code (Claude Opus 5.6) · 23 December 2026 · exploratory. Each rule was written before its score and kept on our own computer, not public. Copied as written. Programs: [birth.py](birth.py), [activity.py](activity.py).

2026-12-23T05:25:18Z
## The birth of 8 July 2023: does the tempo of 1+1+3 change without diving, and does it turn fast when the group starts to dive? Rule written before durations were opened

One encounter, one hydrophone, no callers, no depth. An example, never a proof.
Known from the paper (Aluma et al. 2026): birth 11:12 to 11:45:45, longer 1+1+3 during the birth, shorter after it, 13:39 the first whale "made a fluke-up foraging dive". So part 1 below is partly known to be true. Not stated: anything about tempo around 13:39.
Clock: approximate starts of the 17 recordings read by others from Figure 6 (T-237), good to about a minute.
1+1+3: five clicks whose four gaps, as shares of the whole, are each within 0.06 of 0.335, 0.325, 0.175, 0.165 (the mean shape on our tags while level).
1. Two forms: two humps in ln duration beat one by 10 in BIC, with centres on either side of 1.05 s (between our fast 0.8-1.06 and slow 1.09-1.56).
2. PREDICTION: the share of fast codas (under 1.05 s) is higher in the 30 minutes from 13:30 on than in the 60 minutes before 13:30. If the recordings do not cover that, no verdict.
   Chance: the series of one-minute blocks is rotated against the clock, 4,999 times. One-sided p <= .05 = AS PREDICTED. Lower share with p >= .95 = AGAINST. Else UNDECIDED.
Note before the run: starts are known for recordings 277-283, 285 and 292 (T-237, #118). Between 285 and 292 only the order and the lengths of 286-291 are known, with 22 minutes of gaps to share. The gaps are drawn at random 300 times. Figure 6 is not opened, because it also shows tempo.
AS PREDICTED or AGAINST only if at least 90% of the draws say so. After 292 the recordings follow each other with a gap of 0 to 5 minutes.

### Outcome, 2026-12-23
PART 1: NO. 2,462 codas 1+1+3. The second hump is a handful of codas near 0.33 s, not a slow form. PART 2: UNDECIDED (92% of the draws), fast share +2 points after 13:30, 78 codas against 443.
Seen: fast codas (under 1.05 s) are 75 to 100% of every recording, for hours, with the group at the surface, except 57% in recording 278 (29 to 10 minutes before the birth was complete), 96% in the next one.
So the fast form does not mean a dive. Tempo changes without one, as the paper says. One encounter, no callers, 1.05 s is our line from other groups.


2026-12-23T05:29:36Z
## Does the tempo of 1+1+3 go with activity rather than direction? Rule written before tempo was set against activity

Exploratory, all dates spent. Known: 1+1+3 is short while sinking, long while rising, both forms occur while level. At the birth of 2023 it was fast for hours at the surface. Not known: tempo against activity.
Moments: every 1+1+3 of five clicks, any whale, while the tagged whale is level (under 0.2 m/s over 30 s), on the whale. One tag a day, the one with most such codas.
Activity of the tagged whale in the 30 s before the coda: mean change of posture, degrees a second, ln. Second measure, reported only: jerk, ln.
Unit: five-minute pieces with two or more such codas: mean ln duration, mean activity, mean ln (depth + 1).
MAIN: inside each tag, correlation of duration and activity over its pieces with depth taken out of both (straight line), tags with five or more pieces, averaged with weight (pieces - 3).
  Prediction: negative, faster codas when the whale turns more. Chance: activity and depth of the pieces rotated together against durations inside each tag, all rotations drawn 4,999 times. One-sided p <= .05 = AS PREDICTED, p >= .95 = AGAINST.
  Otherwise NOT SHOWN, and a link of the size that is found in 80% of worlds is named as excluded or not by the 95% range.
Reported: without depth taken out, own codas, codas of others, each encounter, and whether rising against sinking stays when activity is held.
GO only if at least 40 pieces from 5 tags, and a planted correlation of -.5 is found in 80% of worlds with false alarms at most 7%.

### Note before the run
40 pieces, power 94% for -.5, false alarms 4%, but from 4 tags and not 5. By the rule this is NO GO. It is run all the same, as a departure written down before any score: the owner of this PR asked for the check and had chosen to run a like near miss before.
So the reading speaks of four encounters only (061, 078, 085, 090+091), and AS PREDICTED would be a lead, never more.

### Outcome, 2026-12-23
NOT SHOWN. Correlation of duration with turning, depth out: -0.21, p .15 (rotations -0.33 to +0.42). A strong link (-.7) is unlikely, a medium one (-.5) is not excluded. Jerk 0.00.
Rising against sinking stays at +39% with turning, jerk and depth held. So activity as we measure it does not explain direction.
Seen afterwards: while level, codas are longer the deeper the whale hangs, +.62, +.88, +.62 and -.05 on the four tags.


2026-12-23T05:22:50Z
## Are codas shorter before a hunt than after it, off Hawaii? Rule written before any duration was looked at

Prediction from Dominica (#1895): codas are short on the way down. A tag is not needed: on our tags codas up to 10 minutes before the first hunting click of a deep dive were sinking or level, never rising (1,014 codas),
and codas up to 10 minutes after the last one rising or level, never sinking (478).
Data: @yesetsissenov's tables of the 2017 survey (#1539). Known to us: the data card, counts, one row of the coda table, and the 1,052 calls we used in #1672 for pauses. We have not looked at durations against hunting.
Known limits of the table: clicks go missing, long gaps cut a coda off, a part of the rows is false. These hit both sides of a hunt alike, unless noise differs, so noise is compared too.

Stage 1, counts only. Rows: likely 0.5 or more, no endfire flag in the numbered detections, as the card says. Unit: field encounter.
  Other clicks in a minute = clicks minus the clicks inside listed codas. Hunting minute: 60 or more. Quiet minute: under 20.
  Start of a hunt: at least 4 of the 5 minutes before are quiet or have under a third of the later level, and at least 4 of the 5 minutes from there are hunting. End: the mirror image. Minutes must be recorded, no gaps over one minute.
  BEFORE: codas in the 10 minutes before a start. AFTER: codas in the 10 minutes after an end. A coda in both, or during a hunt, is left out.
GO to durations only if at least 5 field encounters have three or more codas BEFORE and three or more AFTER, or at least 8 encounters have one of the two sides (between-encounter test, weaker, named so).

### Outcome for Hawaii, 2026-12-23
NO GO. Three or more codas on both sides of a hunt in 1 field encounter (5 needed), on one side in 2 (8 needed). 820 likely codas in 11 field encounters, 6 starts and 4 ends of hunts in all. No duration was compared.

### The same question for the Gulf of Mexico (T-1765, one recorder that never paused), written before its tables were opened
Rows: only the codas accepted by both blind judges. Other clicks a minute from its table of minutes. The same limits for start, end, BEFORE, AFTER and the same GO rule, with encounters as that page defines them.

### Outcome for the Gulf, 2026-12-23
NO GO. The table of minutes holds only the first 50 s of every hour, so starts and ends of hunts cannot be found without the sound. 101 calls were accepted by both judges in 17 encounters, three or more in 9, six or more in 4. Five with both sides cannot be had. The weaker way would need 8 of the 9 to lie at the edge of a hunt, and tens of gigabytes of sound to see it. Not worth it. No duration was compared.
