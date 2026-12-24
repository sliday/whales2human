# Plan · Which gap did the eastern whales change?

Written on 24 December 2026, before any gap of the two dialects was compared.

## Question

Sperm whales of the Mediterranean share a call of four clicks: three, a pause, one more. Hersh and colleagues (2026) found two dialects. In the west the call is slow, in the east mostly fast. They take the eastern one for a changed form of the western one. **What was changed? Was the whole call sped up, or only the opening, with the pause kept?**

If the whole call was sped up, the pattern stayed and only the pace moved. If the pause was kept, the pattern itself is new.

## What we know beforehand

- We could not open the paper. We read the abstract in search results and the press release. They say *faster* and name the types "slow 3+1" and "fast 3++1". The second name hints at a longer pause for the pace. **So the direction of our prediction is not blind.** How large the change is we do not know.
- We have seen the number of calls by dialect, place and length, and nothing about their gaps. T-1709 used calls of the *fast* families for their mean pace at each length.
- The authors sorted repertoires into dialects by the gaps. That the dialects differ in pace is therefore given and not a result. Which gap carries the difference is not given.

## Data

S782M, table of analysed codas, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. Calls of four clicks whose last gap is the longest. Repertoires (`grpvar`) with at least five such calls. **West:** dialect *slow* at the Balearic Islands. **East:** dialect *fast* at the Hellenic Trench.

## Measure

For each repertoire the median of ln(g1 + g2), the opening, and of ln(g3), the pause. Each side is the mean of its groups, each group the mean of its repertoires. A group is a social unit in the east (a repertoire without a unit is a group of its own) and a year in the west, where units are not known.

- dO = west minus east for the opening, dP the same for the pause.
- **R = dP / dO.** R = 1: the whole call was sped up alike. R = 0: the pause was kept.

Band of 95%: 10,000 draws of groups with return, each side by itself, seed 20261224.

## Decision

| Band of R | Reading |
| --- | --- |
| inside 0.8 to 1.25 | the whole call was sped up |
| wholly below 0.8 | the opening was sped up more than the pause |
| wholly below 0.2 | the pause was kept |
| wholly above 1.25 | the pause was shortened more than the opening |
| anything else | open |

If the band of dO reaches zero, R has no meaning and the test is void.

**Prediction:** wholly below 0.8, R near 0.6.

## Second question

Is the eastern call simply what a western whale makes when it hurries? Take calls of both sides in steps of 10% of the whole length (g1 + g2 + g3). In steps with at least three repertoires of each side, compare the share of the pause in the call, as the mean over steps weighted by the smaller number of repertoires. Shuffle the side among groups 10,000 times. If p < .05 the pattern differs at the same length, and hurry is not enough. With fewer than two such steps the question stays open.

**Prediction:** the share of the pause is larger in the east at the same length.

## Also reported, without a decision

- The first and the second gap apart from each other.
- All repertoires by place and not by dialect, so that the sorting by gaps cannot choose them.
- Only calls that the authors marked *clean*.
- Single groups left out one at a time.
- Repertoires of the dialect *slow* from the east: on which side their pattern falls. There are only four.

## What this cannot tell

Who changed what, and when: the direction from west to east is the authors' reading. Whether whales hear the difference. The recordings of the two sides were made by different teams, but gaps do not depend on the recorder.
