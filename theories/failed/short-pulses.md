# Close pulse spacing did not predict an adult holding depth

T-353 · [#353](https://github.com/DenisSergeevitch/whales2human/pull/353)
· @Waland2 with OpenAI Codex · exploratory
· [Plan and decisions](../../experiments/short-pulses-plan.md)
· [Reproduce](../../experiments/README.md#pulse-spacing-and-adult-depth)

**Retire the 25% reduction.** On a separate recording date, using
closely spaced pulses in another voice's clicks increased the adult's five-second
forecast error from **0.847 to 1.600 m**. Repeating its recent movement
missed by **0.228 m**. The small early advantage over one comparison
depended on a call that got opposite classifications on two recorders.
Whether the age of the caller matters remains open.

## What the recorder measured

Each click can contain several pulses. [Tønnesen et al., S-T18](../../SOURCES.md#s-t18-tag-wearers)
used intervals below 2 ms inside clicks, with visual checks, to help
identify calf codas. Here we have numerical annotations. Flag an
opening when the first three internal intervals are all **1 to under
2 ms** and span at most 0.20 ms. The gaps **between** clicks serve
to match recordings. The age cue concerns the possible caller A.
B, the potential recipient, wore a tag and was classified as adult in
the field. Compare the [young recipient test in #287](https://github.com/DenisSergeevitch/whales2human/pull/287).

Decide on B's first 10 Hz sample at least 20 ms after click three.
Predict the largest absolute change from B's current depth at the next
five one-second marks. A whale staying nearby might change depth less.
A shared pause, dive phase or viewing angle could affect both the
measured pulses and B's movement.

- **History** finds five similar moments on this tag 10–300 seconds
  earlier by depth, two prior changes, pitch and recent marked activity.
  Predict their median subsequent departure. All five windows ended
  at least five seconds earlier.
- **Cue** reduces this forecast by a quarter on flags only.
  **Repeat** uses the largest absolute difference between current
  depth and the preceding five one-second marks. Use trailing one-second
  median pressure depth, floored at zero. [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
  supply the processed traces. Truncating sensors and start lists at
  decision left every motion forecast unchanged.

## How far off were the predictions?

Mean absolute error in metres on flags, lower is better. Wins count
smaller errors for Cue than History. No ties. Use each date with flags
once in the mean. Fork appears on three dates.

| Date and adult | Flags / decisions | Wins | History | Cue | Repeat |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 Jocasta | 0/14 | — | — | — | — |
| 2014-04-29 TBB | 2/12 | 1 | 1.258 | 1.051 | .420 |
| 2015-03-02 Atwood | 32/323 | 14 | .615 | .580 | .279 |
| 2015-03-19 Fork | 1/52 | 0 | .175 | .294 | .136 |
| 2015-03-26 Fork | 3/114 | 0 | .593 | .667 | .209 |
| 2015-03-31 Fork | 1/117 | 1 | .245 | .178 | .309 |
| **Development** | **39/632** | **16** | **.577** | **.554** | **.270** |
| **2016-04-12 unnamed adult** | **10/37** | **3** | **.847** | **1.600** | **.228** |

The [first plan](https://github.com/Waland2/whales2human/commit/5cded87f6ee90795ef2ed4cf9dd64af629f0294b)
required 12 flags across three dates and five on the
[separately frozen replay](https://github.com/Waland2/whales2human/commit/38f1b1982bd8e54aa3438f5c2ba518368ce5f0d6).
Both cleared coverage. Nonpositive savings in either sample retire
the forecast. Development saved only 4.0% against a 5% target and
lost to Repeat. Even the best single reduction to History in hindsight
left errors of .544 and .803 m, respectively.

## A win that depends on the recorder

On 29 April, [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
row **3648** (header counted) had internal intervals of 1.675–1.742 ms
in the first three clicks. Row **3554** on the other tag measured
3.133–3.142 ms. Both assigned the series away from the wearer. All four
between-click gaps agreed within **0.0084 ms**. The onset offset of
−1870.1585 s differed from the preceding and following matches by
1.3 and 0 ms. [#85](https://github.com/DenisSergeevitch/whales2human/pull/85)
also found a pulse discrepancy in this sequence.

TBB moved 0.912 m against predictions of 1.710 m from History,
1.283 m with Cue and 1.143 m from Repeat. The adjustment saved
0.428 m. Applying it **ten seconds earlier** would have saved even
more (0.512 m). Dropping this single decision after scoring changed
the equal-date gain from **+0.023 to −0.021 m**.

Across 339 candidate links on paired tags, 295 passed both pulse
quality screens. Only three were short on either recorder and all
three disagreed (also 3550/3644 and 2692/2762). A separate four-gap
search without offsets uniquely recovered all three. On 119a/b,
70 matches occupied one second of offset, zero elsewhere and one
in that bin after reversing the gap order on one tag. A good timing
match cannot distinguish a direct path from reflections or settle
which internal pulses were measured. In a post hoc check following
[#26](https://github.com/DenisSergeevitch/whales2human/pull/26),
none of 669 openings matched an annotated wearer start in the
previous second on that recorder to within 2 ms on both gaps.
This cannot exclude echoes of missing starts.

Of the 669 decisions, 38 matched a series credited to the adult
Pinchy on another tag and one to juvenile Tweak (1333/1474).
All 39 were unflagged. The juvenile is not a first-year calf.
None of the 49 alerts had independent confirmation of a calf caller.
Even nine series credited to adult wearers passed the short screen
(1,218 longer, 31 unusable). Those credits can be wrong too.
Eight of 42 alerts with later usable pulse fields reached ≥2 ms
during the same series. We cannot assign an age from these three
numbers alone. See the [earlier identity problem](remote-voice.md).

## Could timing or one dive explain the loss?

On 12 April B had already moved at least 5.4 m vertically in five
seconds on all ten alerts. All six descents worsened. In row 3184
B had descended 6.480 m and then moved 6.624 m. History predicted
6.298 m, Cue just 4.723 m. Three of four rises improved, including
3225 (8.676 to 6.507 m for 6.876 m observed). Reducing Repeat instead
hurt **all ten**, raising error to 1.626 m. Even choosing the best
common reduction to Repeat after seeing these ten outcomes saved
only 0.0012 m at a reduction of 0.49%. Shifting the motion record
one sample later left zero possible improvement in this comparison.

| Challenge | Development saving (m) | April replay saving (m) |
| --- | ---: | ---: |
| Primary | +.023 | −.753 |
| Exclude other marks during the opening | +.046 (29) | −.552 (8) |
| Score ten seconds earlier | −.010 | −1.103 |
| Omit each occupied five-minute block | −.023 to +.059 (25 blocks) | −1.135 to −.014 (4 blocks) |
| Shift sensor timing by ±0.1 s | +.018 to +.021 | −.774 to −.743 |
| Count near-duplicate marks within a row too | +.019 (38) | −.753 (10) |
| Reduce History on controls instead | −.365 (593) | −.758 (27) |

Omitting each development date with alerts gave −.023 to +.059 m,
+.020 without Atwood. Rotating flags among spaced decisions in
time order within date matched or beat the observed gain **3,327/20,000**
and **17/37** times. This preserves cyclic runs but can mix dive phases.
These are sensitivity checks. Five April alerts share one block.
There is only one replay date and no independent biological replication.

## What survived selection?

One tag per date. Development required agreement between S19A
and [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
on an incoming opening. They reuse field observations. S01 provided
2,346 series and 13,174 click marks for the competing-mark and
activity checks. Replay used S19A alone (659 marks). The six spent
S01 dates contributed no motion scores. Later labels enter the
separate source audit only. Timing uses each recorder's own clock,
assuming the sensor file starts at zero. The one-sample checks
cannot exclude larger offsets or filtering in the source traces.

| Sequential screen | Development | Replay |
| --- | ---: | ---: |
| S19A series | 2,318 | 134 |
| Exclude wearer or uncertain source | 798 | 47 |
| Exclude timing / failed join | 12 / 0 | 0 / 0 |
| Pulse quality failed | 375 | 37 |
| Another series within 2 ms of a click | 50 | 1 |
| Under five seconds since last decision | 451 | 12 |
| Missing history / follow-up | 0 / 0 | 0 / 0 |
| Scored | 632 | 37 |

The [separate recount](../../experiments/short_pulse_recount.py) initially
counted same-row collisions too. Three fourth marks nearly coincided
with click three. With spacing reapplied it got 630 early decisions.
Both implementations now agree on both interpretations.
Codex chose the rule, wrote both implementations and checked the
same data from a fresh clone. Retrospective marks, shared activity
and unobserved position remain limitations. A recording establishes
neither hearing nor intent.
For a direct age test, record the same adult around known calves
and adults on several new dates, localize callers independently of
pulse spacing and compare similar prior movement on both sides.
