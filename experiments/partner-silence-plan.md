# When one whale stops clicking, does the other soon stop too?

Owner unassigned, prepared locally with Claude Code (Claude Opus 5.6) · exploratory ·
2026-12-21 · frozen with [the scorer](partner_silence.py) before any ending at a cue was counted

## The question

A foraging sperm whale clicks almost without pause for about 40 minutes, then
falls silent and climbs to breathe. A companion can hear those clicks stop.
**Does whale A's silence tell us that whale B will soon end its own clicking,
beyond how long B has already been at it?**

- **Claim.** B ends within ten minutes of the cue more often than it does at the
  same point of its other clicking bouts.
- **Strongest rival, a shared cycle.** The two whales started together and
  bouts last about as long, so they end together without either listening. Then
  matching on B's own elapsed time removes most of the excess, and none is left
  when the two bouts began at least ten minutes apart.
- **Second rival, shared surroundings.** Prey, or sonar in some experiments off
  Norway, can stop both. This design cannot exclude that.

A pass would be a forecast of the next move of an identified whale. It would not
show that B heard A, or reacted.

## What was already known

Earlier work used this table for the next click, pace, pauses of seconds,
turns and vertical travel
([#429](https://github.com/DenisSergeevitch/whales2human/pull/429),
[#775](https://github.com/DenisSergeevitch/whales2human/pull/775) and others).
[#571](https://github.com/DenisSergeevitch/whales2human/pull/571) asked about the
last *buzz* minute on four 2019 pairs. We found no test of the end of a whole
clicking bout in the log or in the titles and descriptions of the 600 newest
PRs. Descriptions of PRs below #463 could not be searched. The recordings are reused, so this is
**exploratory**. We looked at clocks, bout lengths, depth gaps, numbers of
opportunities and endings at the *matched* moments. We did not look at endings at the cues.

## Who and when

- **Clicks.** [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), all
  clicks credited to each tag wearer. The list covers the whole record, so
  silence can be observed, unlike in the coda tables.
- **Bout.** Clicks with no silence of 180 s inside.
- **Cue.** A's bout lasted at least 10 min and A has now been silent for 180 s.
  Time zero is that moment, so the cue uses nothing later. A's last bout is
  left out because the tag may have come off.
- **Listener.** The other tag wearer has clicked within the last 60 s and its
  bout is at least 2 min old. If it already stopped, we abstain.
- **Outcome.** B's bout has its last click no later than 10 min after time zero.
  B's record must run another 180 s beyond that.
- **Matched moments.** The same elapsed time in every other bout of B, under
  the same conditions, with A's tag recording and no cue in the previous 10 min.
  At least two are needed.
- **Doubtful credit.** Skip a cue if both tags list the same run of clicks
  between ten minutes before A's last click and time zero.
- **Clocks.** From runs of identical click gaps on both tags for 2003, 119, 061,
  078c–d, 090, 091, 140, 241 and 215. Those also in #429 agree with it to .1 s.
  078a–c from #429. The 2003 offsets close as a triangle to .4 s. For 182, 186 and 259 we
  matched depths to minute tables in [S148M](../SOURCES.md#s148m-norwegian-minute-records)
  and [S160W](../SOURCES.md#s160w-norway-2019-paired-tags), with a median miss below 2 m
  and at least 15 m at any other offset. 2005 uses the
  [published origins](buzz_clock_check.py). Our depth match could not confirm 199a.
- **Left out.** sw19_248 (two tags on one whale), sw19_255 (one listed bout of 497
  min, no matched moment) and pairs without a reliable clock.

## Score and decision

For each cue take B's outcome minus its mean at the matched moments. Average
within a date, then over dates with at least three cues, equally. The unit is the
date. *p* is an exact one-sided sign flip of whole dates.

- **Holds on these dates** only if all are true: mean excess ≥ +.10 with
  *p* ≤ .025, *p* ≤ .05 without the date with most cues, excess above zero with
  *p* ≤ .05 when bouts began ≥ 10 min apart, and a lower Brier error than B's own
  history (elapsed time, depth, depth change over 3 min, fitted on other dates)
  on average and on at least two thirds of dates.
- **Fails** if the mean excess is ≤ 0, or if it misses *p* ≤ .025. The failure
  covers effects of the reference size below, not smaller ones.
- **Inconclusive** if the first condition holds and another does not.

Without a vote: A's cues slid round the shared record (161 shifts), the
shared-click screen removed, each date left out, and the Norwegian sonar
experiments (182, 186, 241) left out.

## What this can detect

110 cues on 10 dates have enough matched moments. B ended at 36.4% of matched
moments. We let one matched moment stand in for each cue and turned a share of
its quiet outcomes into endings. The first condition passed in 0.2% of 400 runs with
no effect, 14.8% at a share of 10%, 63.2% at 20% and **90.2% at 30%**. The last
is our reference size.
