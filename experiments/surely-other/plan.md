# Plan: is a "surely different whale" sometimes the same whale, read with another spacing?

Written 24 December 2026, before the scores below were looked at. Owner @solucas1, with Claude Code agents. This is an **audit on used recordings**, not a new observation.

**The finding.** [#2310](https://github.com/DenisSergeevitch/whales2human/pull/2310) and [#2311](https://github.com/DenisSergeevitch/whales2human/pull/2311) (@abarsegov, both open) know large males again by the spacing of the pulses in their clicks. At the entrance of the Gulf of Maine the pace of a *surely different* whale 12 to 90 minutes earlier foretells a whale's pace by itself: +0.30 (0.14 to 0.44) on three seasons. Beside the whale's own past it adds nothing, and #2310 says so. The +0.30 still carries a second statement: hours of like pace are not only one whale heard twice.

**The rival.** One whale may show one spacing from one side and another from another side. Then the same whale, back 40 minutes later, counts as "another whale", and its own steady pace (+0.68) makes the +0.30. #2310 and #2311 name this doubt and leave it open. The one check there splits a track into every other click, which is the same side twice.

**Closest result:** "Close bearings carry much of it" in #2311. **Shared encounters:** all, the tables are theirs. **What tells the two apart:** a whale that is misread cannot be heard beside itself.

**Second version, still before any score.** The [first version](https://github.com/solucas1/whales2human/blob/4f1c2b299/experiments/surely-other/plan.md) let a count within recordings decide. A review of the plan by a separate agent (Fable 5.2), which did not look at the outcome, showed that this count compares a whale with itself minutes later on the same side, so it cannot clear a whale that turned. It also showed that we converted shares of pairs to slopes wrongly, by a factor of about two. The count lost its vote, the conversion now comes from made-up worlds.

Tables of #2389 at `36414cc2`, by [`fetch.sh`](fetch.sh), checked by [`inputs.sha256`](inputs.sha256). Program [`other.py`](other.py), numpy only. No audio.

## Rules taken from `who.py` of #2310

- A track is a row of the pace table. Its spacing is clear if the best cepstrum peak between 4.3 and 9.0 ms has height 12 or more and is at least twice the next one there.
- Pairs: a later and an earlier track of different recordings, 0.2 to 1.5 hours apart. **One spacing:** best peaks less than 0.1 ms apart. **Two whales:** more than 0.3 ms apart, and neither shows a peak within 0.12 ms of the other's spacing that has height 4 or more and 0.15 or more of its own best. Else neither.
- Pace: log pace less the mean log pace of all tracks within 180 hours. The slope is least squares through 0, every foretold whale once, on the mean over its earlier whales.
- Entrance: `2022`, `2023`, `2024`. Inside the Gulf: the nine other names in `PACE`.

## The test: company

An earlier A and a later B, two whales by the tables. The pair is **anchored** if B's recording holds another track with A's spacing (clear, under 0.1 ms), or A's recording another track with B's. Then both were there and B is not A misread. Misreading can hide only in unanchored pairs, and those would be closer in bearing.

- Close: `bearing` less than 12 degrees apart. `s_a`, `s_u`: share close among anchored and unanchored pairs. `s_w` = 15.8%: the same for two whales 24 to 72 hours apart. `s_same` = 59.2%: one spacing, 0.2 to 1.5 hours apart. `c` = 0.37: share of one spacing among all pairs 24 to 72 hours apart, over that at 0.2 to 1.5 hours. `s_1 = (s_same - c*s_w)/(1-c)` = 84.3%: a true same whale.
- Share of unanchored pairs that may be the whale itself: at least `m_lo = (s_u-s_a)/(s_1-s_a)`, at most `m_hi = (s_u-s_w)/(s_1-s_w)`, cut to 0 to 1 (`m_lo` = 0 if `s_1 <= s_a`). "At least" supposes that other whales without an anchor keep as close as those with one. "At most" supposes that they are as scattered as strangers.
- **From shares to the finding.** `E_lo` and `E_hi` are the slopes that `m_lo` and `m_hi` make. The curve comes from made-up worlds: every nearby two-whale pair keeps its later whale, date and label, its earlier whale is swapped for a surely different one of 24 to 72 hours before or after (1,425 of 1,515 pairs can be swapped). In a share m of the unanchored pairs the earlier pace becomes the later whale's own pace plus the change seen in a real pair of one spacing and close bearing. 500 worlds for each of ten shares, straight lines between, and the slope at share 0 is taken off. The curve is held fixed.
- `b_a`, `b_u`: slopes on anchored and on unanchored earlier whales. `D = b_u - b_a`. Dealing the labels anew within dates 4,000 times gives its p, which has no vote.
- **Refuted, the +0.30 is mostly misreading:** lower 2.5% end of `E_lo` 0.15 or more, `D > 0` and `s_1 - s_a` 0.15 or more. **Survives:** upper 97.5% end of `E_hi` 0.075 or less and `b_a` 0.15 or more. Both also without the date with most anchored pairs. Else **undecided**. Dates are drawn 4,000 times, seed 0. The bracket `E_lo` to `E_hi` is reported in every case.
- No vote: whole weeks, 6 and 25 degrees, anchors at least 12 degrees from their partner, two whales 0.5 ms apart, 0.2 to 0.8 and 0.8 to 3 hours, test seasons alone, inside the Gulf, one pair for each whale (the nearest in time), only pairs where another clear track was in either recording. These report shares, not slopes.

## Beside it, without a vote: lost and found

A track ends and later in the same recording another begins on nearly the same bearing. For each clear track: the earlier clear tracks of its recording whose `end` is no later than its `start` and whose `bearing` is less than 6 degrees off; the one that ended last counts, then the nearest. `start` and `end` are the middles of one-minute windows, so silences under a minute may share clicks and are listed apart. We count how often the two are read as two whales. Beside it: the same at 6 to 25 degrees, where most are other whales, under 3 degrees, and tracks under 6 degrees apart from 1 to 3 days before. **This tells only whether the reading is steady over minutes on one side. It cannot bound what a turn does.** Of the 80 pairs some 11 to 23 are second whales, by the density of tracks at 6 to 25 degrees.

## Known before the score

Counts (1,515 pairs on 836 whales, 510 anchored on 79 dates), the numbers above, the published +0.30 (we get +0.302 again), and all published results of #2310 and #2311. Not seen: `s_a`, `s_u`, `b_a`, `b_u`, and the spacings of the lost and found.

[Made-up worlds](gates.txt), 2,000 each. "Refuted" comes in 100% if misreading makes all of the finding, 99% at three quarters, 35% at a half, 0% at a quarter, and 0% in the three kinds of worlds without misreading. "Survives" comes in 45% of worlds with a true finding, below the 80% we asked for.

**So the test can refute. It can seldom clear.** Two blind spots: if a third of the anchored companions also keep close, misreading is never found, and a true finding is never cleared if companions keep half as close as one whale. "Undecided" is then the answer, whatever is true, and only the bracket is news.

## Why not a finding on the main list

Side by side, shared course and shared depth were tested against wrong bearings, strangers, range and echoes ([#1256](https://github.com/DenisSergeevitch/whales2human/pull/1256), [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522), [#2370](https://github.com/DenisSergeevitch/whales2human/pull/2370)). What is left there needs another site. W03 has three events. The slow click needs more males.

## Note after the score

Two sentences above are too short. "Beside the whale's own past it adds nothing": #2310 says that no gain is seen and a share up to about 0.15 stays possible. "Then both were there": about a fifth of the anchors come by chance. The rules and the program are as they were at the score.

Found by @siriusfreak in the review: "at least" is not a lower bound. The tracker shows no two whales at the same time less than 3 degrees apart, so an anchored pair is seldom close by construction, and `m_lo` and `E_lo` come out too high.

Rules that stood only in the program: each season is one pace table and one station prefix (`PACE`). The mean pace within 180 hours takes all tracks of that recorder, the track itself too. All windows leave out their ends. The date of a pair is that of the later whale, and the comparison shares are drawn with the same dates. An anchor needs no least angle. `D` and `s_1 - s_a` in the verdict are point values.
