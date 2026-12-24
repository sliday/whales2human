# Plan: do tagged whales of one day hunt at one pace, and is it only the depth?

Written and committed on 23 December 2026 before any likeness between tags of one real day was computed. Everything below was tried on shuffled days only.

**Status: exploratory, by our own rule.** We ask that a test finds the expected effect in 80% of made-up worlds. This one finds a likeness of 0.5 in 64 to 81%, by how the common part is laid in ([planted.txt](planted.txt)). We run it all the same, because these are all the open tags there are, and call it a lead whatever it shows.

## Question

@abarsegov found that sperm whales heard on one bottom recorder click at a similar pace while they hunt (#1978, #1979, likeness about +0.5). @siriusfreak showed in the review of #1978 that the likeness belongs to the day and the place and not to the company. The recorders do not know how deep a whale is. Tags do, and two tags are surely two whales.

## Data

Click times and depths of S429C, only the 118 tags that its authors use. The 32 tags of whales exposed to sonar stay out (#1953). Left out as well: sw14_106a after 30,625 s (the tag had come off), sw02_254 before 15:20 local time (air guns).

## Measure

1. A hunt is a run of 200 clicks or more without a silence above 300 s. Its first five minutes are dropped.
2. For each minute, the middle gap between neighbouring clicks, of gaps from 0.3 to 2 s below 150 m, 15 gaps or more. In logarithms.
3. The pace of a whale is the mean over its hunts of ten such minutes or more. Two hunts or more are needed.
4. Whales are compared inside one place and one year, with three days or more. Each place and year is put on one scale by its own spread. This way of scaling was chosen on planted likeness, because a few whales of 2003 would have decided everything.
5. Likeness is the mean product of the paces of two whales of one day over the spread, all pairs counted alike, less its mean under chance. 1 is equal pace, 0 is as different as whales of other days there.
6. Chance: whales are dealt anew to the days of their place and year, 4,999 times.

95 tags, 20 days with two or more, 33 pairs.

## Votes, one-sided .05, in this order

1. **The pace as it is.**
2. **At equal depth,** only if the first passes. The change of pace with depth inside each whale is taken out, then what the middle depth of a whale tells about its pace.

| Vote 1 | Vote 2 | We write |
| --- | --- | --- |
| passes | passes | Tagged whales of one day hunt at a similar pace, and hunting depth alone does not explain it |
| passes | fails | They do, and depth may explain it |
| fails | not read | Not shown. A likeness of 0.5 counts as unlikely only if fewer than 5% of the worlds with it read as low |

**Foretold:** both pass, with +0.3 to +0.5.

Seen before the score: hunting depth itself is no more alike on one day than on others of the place and year, so depth cannot make a false pass here.

## Beside, no decision

One day left out at a time. Every day counted once. Two families on one day against one family on two days, Dominica 2015. Length of the body held, where it is known. And [same_hunt.py](same_hunt.py): from one hunt to the next, does the pace of two whales on one clock rise and fall together? 8 pairs, 46 hunts, a shared part of 0.5 is found in 74% ([planted-hunts.txt](planted-hunts.txt)).

## What it could not show

A likeness is a shared situation: the same prey, sea or family. It is no evidence that one whale listens to another.
