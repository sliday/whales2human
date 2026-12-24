# Plan: when one hunting whale falls silent, does another one fall silent soon after?

Written on 2026-12-24 before any two real ends were compared. Owner @Anarh2404, with Claude Code (Claude Opus 5.6).
Seen by then: the published results of #2560, #2564 and #2567 on the pace of these whales, and [count.txt](count.txt), which uses real beginnings and dealt lengths only.

**Closest result and what is shared.** [T-1229](../../theories/current/companion-stop.md) and [#2477](https://github.com/DenisSergeevitch/whales2human/pull/2477) saw a hunt end sooner once a companion had finished, on tagged pairs. [#1398](https://github.com/DenisSergeevitch/whales2human/pull/1398) asked it of groups and found 3 clear stops where it needed 30. [#2069](https://github.com/DenisSergeevitch/whales2human/pull/2069) found no common stops within one minute, in files of 9 to 19 minutes off the US east coast, and says it does not show this for dives. None of those encounters is used here. All encounters here are shared with #2560, #2564 and #2567, which compared pace and never the ends.

**What tells the explanations apart.** If a whale goes by the silence of another one, or both leave by one signal or a spent patch, ends lie nearer to each other than the lengths of the hunts of that recording allow. If each whale hunts by its own clock, they do not. Ends that do lie together cannot tell silence from a patch, and a ship that hides both whales would look the same.

**Recordings.** [S1812G](../../SOURCES.md#s1812g-gulf-receivers), two vertical arrays in the Gulf of Mexico, Canyon 2018 and 2019 to 2020 and Slope 2019 to 2020, files of 3.8 hours. Not the sound but the tracks @abarsegov made of it: `whales-*.csv`, `pairs-*.csv` and `inputs.csv` of #2560 at eed6ecf1f ([checksums](inputs.sha256)). A track is steady clicking from one angle for 8 minutes or more, in steps of 30 s, closed after 6 minutes without clicks.

**Which tracks.** In this order a track goes if

1. it is the shorter of a pair with `repeats` above 0.2 or `twin` above 0.25 (a whale and its echo, limits of #2560; equal length: the one with the higher number),
2. it begins less than 60 s after its file begins,
3. it ends less than 600 s before its file ends. A file ends where the next one of that array and year begins, after 13,740 s at the latest,
4. another track of the file, not dropped in step 1, begins within 600 s after its end at a `sine` less than 0.05 from it. Then the whale may only have turned.

**Pairs.** Two such tracks of one file, `sine` 0.08 or more apart, heard at once for 300 s or more (earlier end minus later beginning).

**Score.** The share of pairs whose ends lie at most 300 s apart, less the same share when nobody minds anybody. For that the lengths of the hunts of a file are dealt anew over their beginnings, 4,000 times, and the pairs are formed again. Pairs and near pairs are summed over all files, the expected share is the ratio of the mean sums. 95% interval: calendar days (UTC, beginning of the file) drawn with replacement, 4,000 draws. p: share of deals that reach the observed share, one-sided.

**Decision**

| Verdict | If |
| --- | --- |
| They end together | p ≤ .05 and the interval above 0, both also without the day with most pairs |
| No common habit | not the first, and the upper end of the interval below 10 in 100 |
| Undecided | anything else |

**Would it be seen?** Planted followers stop within three minutes of a whale that falls silent. If 20% follow, the first condition is met in 96% of tries, if 10% in 65%, if 5% in 25%. If nobody follows, it is met in 2%, and the upper end is below 10 in 100 in 92%. With 20% followers that never happens. The test without the heaviest day is not in these numbers.

**We expect** no common habit.

**Without a vote:** ends within 2 and within 10 minutes, hunts begun under 3, 3 to 15 and over 15 minutes apart (the lead of T-1229 is the middle one), angles 0.2 apart or more, and resumed tracks left in.

**Known limits.** No whale was seen, and two tracks can be one whale twice only if the echo rule fails. The end of a track is the end of steady clicks from one angle, not a dive to the surface. Distance and direction are unknown, so close companions cannot be picked out. Groups stayed for days. No outcome here would show that a whale listens, and the progress bar will not move.

## Added after the score, before these checks were run

The planned score is +8.0 in 100 (-0.7 to +16.9), p .002: **undecided** by the rule above, and it stays so. The checks below are exploratory and change no verdict. They ask whether something other than whales leaving together makes the extra near ends ([`checks.py`](checks.py), [`noise.py`](noise.py)).

1. **One whale twice.** Pairs go if their intervals (`minutes-*.csv.gz`, at the same 30 s steps) differ by less than 1% in the middle. A second path of one whale would do that.
2. **Faint whales.** Only pairs in which both tracks have a `level` (`heard-*.csv`) at or above the middle of all kept tracks. Noise and distance take faint whales first, so their excess should vanish here if that is the cause.
3. **Another way to draw chance.** Real pairs only: ends 0 to 5 minutes apart against 5 to 10 minutes apart, and the same ratio in dealt hunts.
4. **Each day left out in turn.**
5. **Noise, from the sound.** For every end of a kept track that is in a pair: the middle of the envelope between 1.8 and 4.6 kHz at the 200 m hydrophone in the 30 s that begin 120 s before the end, and in the 30 s that begin 60 s after it. If a ship or dolphins hid both whales, the noise rises more at ends that have a near end (5 minutes) than at the others. We call it a rise at 3 dB or more. Difference of the shares with 95% over days.
6. **Hunts that fit the file** ([`fits.py`](fits.py)), added after checks 1 to 4 were seen and before this one was run. Every real end lies 600 s or more before the end of its file (step 3). A dealt end may lie later, even after the file, so chance may spread the ends too widely. Here only deals count in which every hunt ends in time. They are drawn by swapping the lengths of two hunts at random, 60 times the number of tracks, and refusing swaps that do not fit.

**Rules the text left open, found by a second program written from it.** In step 4 "after" is meant strictly: a track that begins in the same second as the other ends does not count. If it counts, 682 tracks and 243 pairs are left in place of 698 and 254, and the score is +7.6 (-2.3 to +16.9), p .004, undecided too. In step 1 every flagged pair loses its shorter track, also if the longer one goes in another pair. In step 4 tracks dropped in steps 2 and 3 still count as another track. Dealt ends may lie after the end of the file (see 6).
7. **Without the ends in rising noise** ([`quiet.py`](quiet.py)), added after check 5 was seen and before this one was run. Check 5 found the noise up by 3 dB or more at 10 of 136 ends with a near end and at 2 of 117 others. So the planned score is counted again without the tracks that end in such a rise, in real and dealt hunts alike.

## Added after review

8. **As many ends left out at random** ([`atrandom.py`](atrandom.py)). Asked for by @DenisSergeevitch in the [review of #2599](https://github.com/DenisSergeevitch/whales2human/pull/2599), who had already run it, so its answer was known when this was written. Ten of the 12 ends left out in check 7 have a near end, and leaving out such ends lowers the excess whatever the cause. So 10 random ends with a near end and 2 random others are left out, 1,000 times, and the planned score is counted each time. We also count how many separate moments (more than 5 minutes apart) and days the 12 ends come from. It changes no verdict.
9. **Even clicks only** ([`even.py`](even.py)). Done first by @solucas1 in a [comment on #2599](https://github.com/DenisSergeevitch/whales2human/pull/2599#issuecomment-8036723472), so its answer was known when this was written. Chance rhythms of dolphin clicks can pass for a whale. #2560 later measured how even the clicks of each track are (`steps-*.csv` at 7dd4861ca, [checksums](steps.sha256)). Tracks at 0.10 or above are taken out before any other rule. It changes no verdict.
