# Plan: do dwarf sperm whales take turns clicking, or does one whale look like two?

Written on 2026-12-23, before any alternation was counted by us. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov.

## Question

[Austin et al. (2026)](https://doi.org/10.1038/s41598-026-84413-2) report for *Kogia sima*, one of the closest relatives of the sperm whale, that "clicks alternated among individuals more often than expected by chance in 24" of 26 recordings. If so, one animal's click tells when another's comes. That is the question of this project, in a relative. Two earlier pages here ([T02 / #1313](../../theories/failed/burst-end-calibration.md), [#1346](../../theories/failed/prefix-opportunity-calibration.md)) use these tables to calibrate a method and do not test the finding.

"Individuals" are told apart by bearing alone: a click joins a track if it comes within 5 s and 30 degrees of the last one.

**Rival 1, failed bearings.** In every recording 35 to 52% of the clicks have a bearing of exactly +90 or −90 degrees, the two ends of the scale. We take these for clicks whose direction could not be worked out. If one whale's clicks fall now at its true bearing, now at an end of the scale, it becomes two or three "individuals" that alternate with each other.

**Rival 2, shared activity.** The chance level shifts each track around the *whole* recording. That also breaks up the times when both are heard at all. Two whales that click in the same minute and ignore each other would alternate more than such a chance level.

**What separates them from turn-taking:** without the failed bearings, and against shifts of a few seconds that keep the shared minutes, true turns stay.

## Seen before

The paper's results per recording (observed rate, p). Click counts, share of ±90 degrees and lengths of recordings. I first suspected that the shift window was far too long in five recordings. Those are the five that the authors had already left out of the count of 26. That suspicion is withdrawn.

## Data

[Released repository](https://github.com/austinmaia/kogia_click_timing/tree/2cfb8ddf1ad918893fdce27f6d3c4c0144a30a85) at `2cfb8ddf`, [S1313K](../../SOURCES.md#s1313k-kogia-burst-timing-calibration): click databases in `data/` (time, bearing) and `results/encounters_social_timing.csv` (length of each recording). No licence for the data, so link only. Three of the 26 databases are empty files in the release (T27, T45, T49). **23 recordings remain.** The authors' program was read as text and not run.

## Counts

- **Turns,** as the paper: clicks in time order. A run of two tracks grows while each click comes within 3 s of the last. Clicks of the same track in a row count once, the last one. A third track ends the run and begins a new one with the last entry. Runs of at least three entries count, by their number of entries. Tracks under five clicks are dropped.
- **Whole shift,** the paper's chance level: every track moved by its own random time around the length of the recording. 500 draws, p = share with at least as many turns.
- **Near shift:** every track moved by its own random time of 1 to 5 s, earlier or later, without wrapping. 500 draws.
- **Failed bearing:** within 0.01 degree of +90 or −90.
- **Clean clicks:** failed bearings removed first, then tracks made anew by the same rule.

**Gate:** all clicks with the whole shift must give the paper's observed rate for each recording within 1% and its verdict at .05. If not, stop and find the difference.

## Rules, over the 23 recordings

- **The published result rests on failed bearings** if, with clean clicks and the paper's own whole shift, fewer than half of the recordings keep p ≤ .05.
- **Turns beyond shared activity** if, with clean clicks and the near shift, at least half keep p ≤ .05. **Not shown** if fewer than a quarter do. In between: undecided.
- **Can the near shift see turns?** Planted pairs: one whale with intervals drawn from the clean tracks, a second that answers 80% of its clicks after 0.05 to 0.4 s, for 200 s. It must be found in at least 80% of 200 pairs, and two whales that ignore each other in at most 10%. If not, "not shown" becomes "undecided".

**Also reported:** the share of all turns that have a failed bearing on one side. And a third look at the labels: shuffle the bearings among the clicks inside blocks of 10 s, keep every click time, make tracks anew and count turns. If one source with random failures made the tracks, the real labels would give no more turns than the shuffled ones.

## What it cannot show

*Kogia* is not *Physeter*. A click with a failed bearing may still be a second whale, so removing it can remove true turns. Losing the result would mean that these data do not show turns, and not that the animals ignore each other. I have not heard the sound.
