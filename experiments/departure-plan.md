# T01 · Can fast calls cover most departures in these records?

2026-12-20 · @sliday with Codex · Exploratory, before the sensor join.

I read [W02](../discoveries/dive.md), [F02](../theories/failed/descent-command.md)
and the open work, including [#2](https://github.com/DenisSergeevitch/whales2human/pull/2),
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14) and
[#75](https://github.com/DenisSergeevitch/whales2human/pull/75).
I know their results. I checked the input columns, labels and tag inventory.
I have not aligned the calls to the departure times for this test.

## Prediction and rival

Start from the depth record, including departures without a selected call.
At click five of another voice, predict that the wearer will leave the top
10 m in the next 60 s for a sustained dive. Require a first-to-fifth span
under 500 ms. A cue useful for most of these departures must cover at least
half of them. This is a practical target for this archive.

Shared activity could produce fast calls once a dive starts. Compare the
minute before departure with the minute after it on the same tag. Count
slower openings and the preceding minute as controls. We cannot infer
silence from missing marks or establish who heard a call.

## Freeze the denominator

- Primary sample: the 12 [W02 tags](inputs.sha256) on seven development
  dates. Use [Jacobs et al. v2](../SOURCES.md#s06-depth-and-posture).
  Take pressure and file seconds as in [dive.py](dive.py), including its
  release limits and trailing five-sample median.
- Mark runs of at least five seconds at or above the 10 m level (depth
  ≤10 m). Take the first sample deeper than 10 m after each such run.
  Stop the excursion at the next such run or the record end.
- Require 30 m within 60 s of that exit and depth >20 m for 10 s from
  the first 30 m crossing. Require 100 m within 300 s of exit in that
  excursion to separate dives from shallow dips. Require 120 s of prior
  and 300 s of subsequent pressure coverage. List omissions and misses.
- Count tag departures, group by date, and repeat with the alphabetically
  first primary tag per date. Multiple wearers can share an encounter.
  No training. Report dates separately, equal-date means and the range
  after each date deletion. Never treat calls as independent trials.

## Give the cue its best chance

Pool [Sharma et al.](../SOURCES.md#s01-dominica-dialogues) and the
[Assayag et al. table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93)
on the same tag. Use TsTo plus the first four positive intervals.
Count each exit once per condition regardless of overlapping marks.
List row numbers, labels and time offsets. Treat nonwearer labels as
candidates. Report both tables separately.

For the primary ceiling accept **any** fast mark, even wearer calls,
ambiguous roles, echoes and calls during motion. Do not select by later
clicks. Compare fifth arrivals in [−60, 0) s with [0, 60) s and
[−120, −60) s relative to exit. Also count any tempo and any annotated
first click. Check [−62, +2) s for clock error and [−120, 0) s for
earlier warnings. Report the subset with any first click within ±60 s
to assess sparse annotation. This subset uses future information.

Report nonwearer fast marks separately. Flag prior motion at the first
click using W02's speed (≥0.9 m/s from six to one second before it).
A slow speed cannot exclude an earlier tilt. The loose ceiling needs
no identity or motion assumptions. It bounds detection in these tables
under their timing convention, not calls in the ocean.

## Decision and check

Below half even with all roles, reject majority coverage for the archive.
Require at least ten qualifying exits across three dates for an overall
verdict. Otherwise report insufficient coverage. A higher fraction alone
cannot show improved prediction. Compare the directions of discordant
before/after pairs by date. Repeat on the same tags without the 100 m
requirement. Keep the extra tag sw114a, the six spent F04 dates and
sw103a separate where pressure and clocks permit. Never tune on them.

Run `python3 -I experiments/departure.py "$D" --details` with the two
tables and S06 files. Recount departures and windows with a second
implementation before reporting. Preserve deviations and source hashes.

## Before the join, after checking clocks

A second analyst found a constant 7,446.3355 s difference between the
52 sw133a starts in the two tables. Report the two clocks apart outside
the spent sample. Use the stored rate on the two 12.5 Hz tags, round
minimum durations up to whole samples and retain the five-sample median.
Use file end where W02 gives no release limit. Keep the extra tags
descriptive. Use S01 Whale >1 or S22 Focal = 0 for candidate other calls.
Check a minimum 2 ms gap as a sensitivity because the analyst found
microsecond gaps. Keep the original positive-gap rule primary.

A separate analyst examined the published W02 trips. Include the
exploratory control that holds both tag and earlier descent fixed.
Check how many of the 45 outcomes any binary rule on both flags can
predict and repeat with dates held out. This benchmarks the caller
association that motivated T01. It cannot test the recipient.

## Exploratory checks after the primary result

We counted 1/87 before versus 16/87 after. The second analyst found
that the sole wearer with a fast mark before exit left the top 5 m
57.2 s before the 10 m crossing. Other fast marks precede that earlier
boundary. Keep the 10 m result. For those same 87 exits, find the last
completed ≥5 s visit to the top 5 m. Count fast marks in the minute
before that visit ends. Report missing history and repeated boundaries.

Check the reverse denominator on primary tags. Use S01 to avoid duplicate
table entries. At the fifth click of each role >1 opening, require five
complete seconds of trailing shallow samples (≤10 m). Require 120 s
of usable history and 360 s of follow-up. Count a hit for an exit in
the next 60 s that meets the primary depth criteria. Compare fast and
slower alarms without spacing them. Report distinct exits and flag
shared outcomes. This diagnostic uses marks, not independent trials.
No tuning or new biological claim.
