# Plan: do the codas of a day tell what the group does that day, or the next?

Written on 2026-12-22 before the codas and the behaviour of any day were compared. Claude (Opus 5.6) through Claude Code, for @kateryna-che. **Exploratory.**

**Why.** Every listener test here takes the next move from a tag. Off the Galápagos people on a boat wrote down what the whales at the surface were doing, every five minutes, in the same weeks of 2023 in which the codas of S03 were recorded. Nobody here has put the two together. It also tests a rival that many pages name and none could look at: that the *situation* sets the form of the calls and the behaviour alike.

**Sources.** Codas: S03, Beguš, 687 codas on 23 dates. Behaviour: Eguiguren, Rendell, Zwamborn, Fernandez-McAuley and Whitehead, `summary_5min_behavioural_state.csv`, 1,256 rows on 28 dates, new to this repository. Hashes in the program. The team says CC BY-NC-SA 4.0. Linked only.

**Unit.** A day. S03 gives the date of a coda and no time, so a forecast for the next five minutes cannot be made. Callers are unknown. "Another whale" is the group at the surface.

**Cue.** Three means over a day's codas: clicks in a coda (log), unevenness of the gaps (spread over mean), share of the vowel *i* among codas called *a* or *i*.

**Outcome.** Share of the labelled five-minute rows whose state contains "Soc" (socialising).

**Two questions.** (1) *Same day:* does the form go with the state? (2) *Next day:* does the form tell tomorrow's state beyond today's? Today's state is taken out of both first. The second is the forecast.

**Comparison.** Groups differ in dialect and in habits. So days are compared only inside five blocks of near days, with the group changes known from the authors' drone table (16 to 17 February, 12 to 13 April). 5 and 13 April stand alone and drop out. For chance, the days' behaviour is dealt out again inside each block, 9,999 times. One p for a question: the largest of the three correlations against the largest by chance, two-sided.

**Rule.** Holm over the two questions: the smaller p at most .025, the larger at most .05.

| | Passes | Does not |
| --- | --- | --- |
| Same day | The form follows the situation. A lead, and a warning for listener tests that do not hold the situation fixed | No strong link. Weaker ones stay possible |
| Next day | A lead on a forecast | Undecided, the test is weak |

**Power** ([output](plan-output.txt), behaviour dealt at random). Same day, 21 days: a true correlation of .5 is found in 36%, .6 in 60%, .7 in 91%. Next day, 15 days: .6 in 40%, .7 in 68%. **Only a strong link can be seen.** Nothing planted is found in 4%.

**Seen before writing this.** Rows and codas a day, the counts of each state and each coda length over all days, the social share only as its spread inside blocks. No value of a form for any day, and no day's form beside its behaviour.

**Known limits.** S03 has 30 codas on most days whatever the whales did. It is a quota, chosen by rules we do not know, so **the number of codas a day means nothing here** and the known link of codas with socialising cannot serve as a positive control. The codas of a day may come from one hour of it. Two observers of the same day are not blind to each other's notes.

**Planned checks, no decision.** Resting counted with socialising. Rows weighted by the number of adults. Mixed states left out. Fluke-ups a row instead of the social share. Median instead of mean. Days with fewer than 20 codas left out. Each block left out. The day *before*, for the same forecast turned round. Odd and even codas of a day against each other, to see how well 30 codas fix a day's mean. A separate recount.
