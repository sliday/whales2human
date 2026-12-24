# Plan · Does a whale take up a change of tempo it could hear, or one it could not?

Written 23 December 2026 before any tempo was compared between two callers for this question. **Exploratory**: every date has been scored in this repository before, so nothing here can confirm a finding.

## Closest results, shared encounters and what would tell the explanations apart

- [T-1866](../../theories/current/tempo-agreement-scale.md) found tempo closer within 5 s than across an episode and says that answering is not separated from shared local state. [T-34](../../theories/failed/rubato-following.md) compared a heard coda with a later one and [T-177](../../theories/failed/rubato-overlap.md) overlapping pairs with nearby ones, on raw duration. Open #2068 and #2307 ask how long the closeness lasts and whether labels make it.
- All use the same Dominica encounters as this test. There is no new encounter.
- **What is different.** When two codas start almost together, the second caller begins before the first gap of the other coda is complete. No tempo has been produced yet, so none can have been heard. [W03](../../discoveries/paired-starts.md) used this on two dates. Here it is the control arm on all dates, and we look at the **news** in the other coda: its tempo beyond what both callers' previous codas foretell.
- **Observation that decides.** If a whale follows what it hears, news it heard in full is taken up more than news it could not have heard. If both whales express one shared state, codas made at the same moment agree at least as well.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment), release aab40e2, SHA-256 17b37605…069856. Fourteen dates (the digits of the tag). [S01](../../SOURCES.md#s01-dominica-dialogues), SHA-256 1856c8bf…5da2, checks table handling only: it lists the same recordings. Seen before writing: tag, date and label counts, start times, and the number of pairs in each arm. Not seen: any tempo of one caller next to that of another.

## Rules

1. **Codas.** Rows with a `Whale` label, 3 to 41 clicks and all listed gaps above 0. On one date, two rows with `Focal` = 1 on different tags, equal click count and every gap within 2 ms are a disputed credit. Both are dropped.
2. **Tempo.** `x` = ln of the mean gap. **Kind** is the click count and which gaps exceed 1.5 times the median gap (rule of T-1866). `z` = `x` minus the mean of its kind over all kept rows. Kinds with fewer than 10 rows are dropped as target, cue or history. History is the previous coda of a usable kind.
3. **Target B** is any coda with an earlier coda B0 of the same label in the same `REC` that ended before B started and began at most 60 s before B.
4. **Cue A** is the coda of any other label in that `REC` that started last at or before B's start. A0 is A's own previous coda, by rule 3 applied to A. Without A0 the target is left out.
5. **Arms**, by B's start: **deaf** if before A's second click. **Heard** if 0.5 to 5 s after A's last click. **Partly heard** if between these. Otherwise left out. The half second covers a path of 750 m.
6. **Copies.** A pair with equal click count and every gap within 5 ms is left out as a possible echo or double credit. If both codas of a pair match, within 2 ms per gap, both codas of a pair already kept on an alphabetically earlier tag of the date, the pair is counted once.
7. **Score.** In each arm, least squares `z_B = a + k z_A + p z_B0 + q z_A0`. `k` is the share of the news in A that shows in B. **D = k(heard) − k(deaf).**
8. **Uncertainty.** 4,999 resamples of the 14 dates, seed 20261223, percentile 95% interval. Each date left out in turn.

## Verdict

- **Following supported:** the interval of D lies above 0 and D > 0 with each date left out.
- **Hearing not needed:** the interval of k(deaf) lies above 0 and the upper end of D is below +0.15.
- **Inconclusive:** anything else, or fewer than 100 deaf pairs or 8 dates with 5 of them.

Nearness in time favours the deaf arm if a shared state fades within seconds. D is therefore a strict test of following, and a low D does not exclude weak following. Labels err in both directions: one whale split into two labels can only add agreement to the heard arm, a coda credited twice adds it to the deaf arm (rule 6).

## Planted worlds before the score

On the real timetable, tempos are replaced by drawn ones: a slow part of each caller, a part shared by the recording that fades with a 20 s time constant, and noise. Following is planted by moving B by a share of A's news in the heard arm. We report how often each verdict comes up for shares 0, .1, .2, .3 and .5, 200 worlds each. If following of .3 is supported in fewer than 80% of worlds, the page must say so next to any verdict.

## Listed checks, without a vote

Tempo of the first gap only. A and B of one kind. Pairs in which the tag wearer is A or B. Deaf pairs at least 20 ms apart. Copies at 10 ms. Heard pairs split at 2 s after A's end, to see if agreement fades. The partly heard arm. Dates weighted equally. S01. A second program written from this text.

## Result of the planted worlds, noted before the score

After the rules: 329 deaf pairs on 14 dates (9 dates with 5 or more), 486 partly heard, 948 heard.

| Planted share of the news taken up | Following supported | Hearing not needed | Inconclusive |
| ---: | ---: | ---: | ---: |
| 0 | 0 of 200 | 198 | 2 |
| .1 | 2 | 172 | 26 |
| .2 | 25 | 84 | 91 |
| .3 | 149 | 2 | 49 |
| .5 | 200 | 0 | 0 |

**Following of .3 is found in 74.5% of worlds, below the 80% asked for above.** The verdict "hearing not needed" also comes up in 84 of 200 worlds with a true share of .2, because the shared part fades between the two arms. It must be read as "not needed to explain the agreement" and never as "no following". The rules and limits stay as written.

## Notes of 24 December 2026, after review of #2332

Nothing above was changed. These notes put into words what was only in the code, and one limit that the plan missed.

**What "deaf" means.** Rule 5 is about the moment B starts. B then calls on, for a median of 0.82 s after A's second click, and in 326 of 329 pairs B's second click comes before A's last. The score uses both whole codas, so adjustment by either whale during the codas is not excluded. "News it could not have heard" above should read "news it had not heard when it started".

**Cues that start together (rule 4).** The plan did not say which cue to take. The program takes the later row of the table. One pair is affected (cue rows 955 and 956, target row 957, tag sw061b). With the earlier row there are 949 heard pairs, heard +0.096, difference −0.033 (−0.243 to +0.084), and +0.179 instead of +0.216 within 2 s. The verdict is the same.

**Bootstrap (rule 8).** Each draw takes as many dates as there are, with replacement, uses the same dates for both arms, and refits both regressions on the pooled pairs of those dates. A date drawn twice counts twice. The interval runs from the 2.5th to the 97.5th percentile. "Dates weighted equally" gives each pair the weight of 1 over the pairs of its date and arm.

**Planted worlds.** Every tempo `z` is replaced by the sum of three normal parts: one for each caller (sd .10, correlation exp(−t/120 s) between its codas), one shared by all in the recording (sd .08, exp(−t/20 s)) and noise (sd .05). In heard pairs B then gains share × (z_A − z_A0). Verdicts in these worlds use 499 draws of dates.

**Shuffle check.** The news of A is what is left of z_A after a least squares fit on z_B0 and z_A0 within the arm. It is shuffled among the pairs of one date and arm, 4,999 times. p is the share of shuffles, with the real one counted, that give a k at least as large.

**Forecast check.** For each date left out, two regressions are fitted on the other dates, with and without z_A, and used to forecast z_B on that date. The change is in the mean squared error over all pairs.

**Checks added in review**, all chosen after the score and without a vote, are in `review.py`: what each whale could still hear, the first gap by time to react, other ways to draw the kinds, near copies up to 20 ms, weight of the dates, and the other cue. "By shape" splits the kind "five clicks, no long gap" by whether the sum of the first two gaps is more than 1.1, 1.3 or 1.5 times that of the last two. "By label" uses the column `guy_coda_type`.
