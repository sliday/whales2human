# T01 · A fast opening covered one of 87 departures

**We found a fast opening in the minute before 1 of 87 departures.**
We found fast openings in the minute after 16 departures. Even if we credit any voice, the
records fall short of the [target of half](../../experiments/departure-plan.md).

We can rule out coverage of most departures in these tables. We cannot
rule out unmarked calls. The researchers did not document continuous
annotation for each minute. We also cannot tell whether a particular
whale heard or used a call.

## Start with the dives

For [W02](../../discoveries/dive.md), researchers selected trips with
a call from the presumed wearer below 10 m. Here we started with the
[pressure traces](../../SOURCES.md#s06-depth-and-posture) on the same
12 tags. We counted departures even without a nearby call.

We marked the first sample deeper than 10 m after at least five seconds
in the top 10 m. We required the wearer to reach 30 m within a minute
and stay deeper than 20 m for ten seconds. We also required 100 m within five minutes.
A new five-second visit to the top 10 m ended the excursion.

Of 165 exits, we excluded six with incomplete pressure coverage. Another
70 missed the 30 m target. One failed the ten-second test and one missed
100 m. The [87 remaining exits](../../experiments/departure-events.csv)
count wearers on trips. Several tags can record a shared encounter.

We used fifth-click arrivals from [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
and [Assayag et al.](../../SOURCES.md#s22-retagged-dominica-codas).
Fast means under 500 ms from the first click to the fifth. We counted
an exit once per column, even with repeated calls or two annotations.
A call at the exit counts after it.

| Date | Exits | Fast before | Fast after | Slower before | Slower after |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 14 | 0 | 2 | 0 | 0 |
| 2014-04-24 | 6 | 0 | 0 | 0 | 1 |
| 2014-04-29 | 17 | 0 | 2 | 0 | 0 |
| 2015-03-02 | 9 | 1 | 5 | 2 | 4 |
| 2015-03-19 | 20 | 0 | 1 | 0 | 0 |
| 2015-03-26 | 7 | 0 | 2 | 0 | 0 |
| 2015-03-31 | 14 | 0 | 4 | 0 | 0 |
| **Total** | **87** | **1** | **16** | **2** | **5** |

No exit had fast marks on both sides. Six dates favored the later
minute and one tied. With equal weight per date, we found 1.59%
before and 20.54% after. We dropped each date in turn. The ranges
were 0–1.85% before and 14.70–23.96% after.

## Limits of the annotations

We kept possible echoes, wearer calls, disputed sources and calls during
motion in the upper bound. Rejecting any of them can only reduce coverage.
A role number applies to one deployment. We lack independent voice and
direct-path confirmation. We compare arrivals on one tag without a
travel-time correction.

- Each table alone gave 1 before and 16 after. Both use the same recordings.
- With other-voice labels we found 1 before and 8 after. For 7 of those
  8, the wearer descended at ≥0.9 m/s before at least one such call.
- Across both tempos, fifth clicks preceded 2 exits. First clicks
  occurred within a minute on either side of 19 exits. All 19 had
  a start after exit. Only 2 had one before.
- The previous minute, from 120 to 60 seconds before exit, covered
  the same single exit with a fast mark. Allowing two seconds of clock
  error at both ends or requiring gaps ≥2 ms left the count at one.
- The first tag per date gave 1/52 before and 12/52 after. Dropping
  the 100 m requirement gave 1/88 and 16/88.

We cross-checked the [exit flags](../../experiments/departure-events.csv)
after we saw the result. Of 87 exits, 68 lacked a marked start in either
minute. We found starts after but none before 17 exits. Those 17 account
for all 16 exits with fast marks afterward. Only two exits had starts
on both sides. We cannot tell whether the animals changed pace or
observers missed earlier calls.

## The one apparent success

On 2 March 2015, tag `sw061b` crossed 10 m at sample 173569.
[S01](../../SOURCES.md#s01-dominica-dialogues) rows 923, 924 and
926 reached click five 32.17, 29.61 and 26.03 seconds before that exit.
[S22](../../SOURCES.md#s22-retagged-dominica-codas) rows 911, 912
and 914 agree on the openings. Row 927 overlaps 926. Removing 926
would leave two earlier marks.

The prior speed stayed below the W02 threshold for all three openings.
The wearer left the top 5 m **57.2 seconds** before the 10 m exit.
Those three calls came too late to initiate that earlier crossing.
They preceded the later tilt in [F02, row 932](descent-command.md).

We checked the last five-second visit to the top 5 m for each dive
after we saw the result. Across 87 distinct visits we again found
one covered exit. Earlier rows **893, 894 and 903** preceded that
5 m exit by 28.63, 23.96 and 12.08 seconds. The tables differ on
call boundaries, but S22 row 884 preserves row 894. An earlier cue
or shared activity remains possible.

## Count the false alarms

In an exploratory check, we started from S01 calls with a role above 1.
Of 1,897 marks, 285 lacked a usable fifth click, 57 lacked pressure
coverage and 1,102 failed the five-second shallow requirement.

| Opening | Alerts | Hits within 60 s | False alarms | Distinct departures |
| --- | ---: | ---: | ---: | ---: |
| Fast | 92 | 3 | 89 | 1 |
| Slower | 361 | 21 | 340 | 2 |

All three fast hits and 20 slower hits preceded sample 173569.
Row 223 preceded sample 79720 on the same day. We cannot treat repeated
alerts as independent trials or infer that slower calls work better.

## Additional recordings

We kept these checks apart from the seven development dates.
The six dates from [F04](dive-state.md) supplied 43 qualifying departures
on five dates outside `sw133a`. We found 0 fast marks before and 7 after.
The sole exit on `sw115b` lacked history. The extra tags `sw114a` and
`sw103a` each had six exits with no fast mark in either window.

On `sw133a`, the tables differ by 7,446.3355 seconds across 52 starts.
The six exits gave 0 before with either clock. S01 gave 0 after and S22
gave 1 after. We cannot choose the correct clock from these tables.
We did not count those exits twice.

## Decision

Retire the majority forecast for these annotations. Keep
[T01](../current/dive-intention.md) open. The next test needs continuous
audio around departures on new dates, synchronized motion and independent
source assignments. Compare the wearer's prior movement and shared activity
with the same information plus the call.

[Plan](../../experiments/departure-plan.md) · [Replay and checks](../../experiments/README.md#departure-coverage) · [Caller control](../../discoveries/dive.md#hold-earlier-movement-fixed)
