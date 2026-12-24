# T-1896 · Does irregular click spacing predict vertical braking on another tag?

**Retire this forecast.** On both Delaware dates, cutting the next ten
seconds of predicted vertical travel by a fifth when spacing became more
irregular increased error. Of 99 such updates, 66 hurt and 33 helped.
Even the most favorable missing outcomes cannot reverse either loss
against the same forecast without the cut.

@loglapa with Codex · 23 December 2026 · [#1896](https://github.com/DenisSergeevitch/whales2human/pull/1896)
· [Frozen plan](https://github.com/loglapa/whales2human/blob/f368f6cd15ff4035c5845ccae5b0e051d2d9e97a/experiments/delaware-braking/plan.md)
· [Replay](../../experiments/README.md#delaware-braking)
· [Counts and all comparisons](../../experiments/delaware-braking/output.txt)

## What could be tested

In more concentrated search, a whale might make less vertical progress
without turning. [#1774](../current/vertical-retrace.md) tested retracing
on other dates. [#1598](coda-1598.md) used both these dates for click
rhythm. This exploratory test reuses known encounters, including all
views of each date, with no fitting or unseen replication.

Marques and the original Delaware field and annotation teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
lists pressure only at marks. Take the latest reading no more than two
seconds old on a ten-second grid. Both records must have four successive
readings, current depths at least 100 m and four or more marks in each
of the last two bins. A triggers when its longest minus shortest within-bin
gap grows. Predict B's absolute net depth change, using its last two
magnitudes weighted 1 to 3 (H), then mixing in 10% of A's latest magnitude
(S). Compare the triggered cut with unchanged S on identical windows.

| July 2003 | Grid ticks | Missing control / trigger | Scored control / trigger | H | S | Cut on A | Cut on B | Always cut | Previous / next A flag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 1175 | 6 / 3 | 21 / 21 | 1.049 | 0.982 | 1.177 | 1.151 | 1.235 | 1.123 / 1.044 |
| 25 | 2237 | 13 / 19 | 73 / 78 | 1.813 | 1.873 | 2.216 | 2.055 | 2.425 | 2.217 / 2.279 |
| Equal dates | | | | 1.431 | 1.428 | 1.697 | 1.603 | 1.830 | 1.670 / 1.662 |

Values are mean absolute errors in metres. Rotations wrap within scored
direction, sometimes across gaps. Dropping either date leaves 0.195 to
0.343 m excess error versus S. Adjacent histories overlap and both
directions share events. Two dates cannot estimate population precision.
At tick 958 on 206a (ten-second units from assumed origin), B moved
22.60 m against 19.21 predicted. The cut took it down to 15.37 m.

B was already gaining vertical pace on triggers. The latest ten-second
magnitude minus the preceding one averaged +0.033 and +0.423 m versus
−0.339 and −0.209 on controls. Restricting to nondecreasing pace leaves
17 and 79 windows and raises error over S by 0.247 and 0.507 m.
The first date then lacks ten controls. Shared dive phase, changes in
detectability and pressure sampling tied to B's marks remain plausible.
Rounding depths to metres still loses on both dates. This does not
resolve the lookup question in [#1892](https://github.com/DenisSergeevitch/whales2human/pull/1892).

## Coverage and clock limits

The [archive screen](../../experiments/delaware-braking/archives.md)
found no accessible paired raw audio with synchronized depth and
verified arrivals across multiple dives. The click lists overlap
for at most about 32 and 137 minutes at the assumed offsets, counting
gaps. Both dates are new to our series of experiments.

The [cruise report](../../SOURCES.md#s300c-which-tags-overlapped)
(Table 2 and §4.1, Palka and Johnson, NOAA and WHOI) describes 96 kHz
audio and 50 Hz sensors. These are archive specifications. We used
neither stream. The tag IDs are reused across dates. The last column
is a post-score coverage check splitting B at mark gaps over 300 s.
Gaps in detection can split a dive, so these runs cannot establish dive counts.

| July date | View | Device | Reported record and carry hours | Full dives | Unique marks / input rows | Scored per run |
| --- | --- | --- | ---: | ---: | ---: | --- |
| 16 | sw03_197a | 202 | 2.1 | 2 | 5637 / 5637 | 0, 29 |
| 16 | sw03_197b | 209 | 2.4 | 2 | 3710 / 3710 | 13, 0, 0 |
| 25 | sw03_206a | 202 | 3.8 | 4 | 15597 / 15597 | 0, 2, 20, 22, 32 |
| 25 | sw03_206c | 209 | 2.6 | 3 | 9287 / 9287 | 25, 20, 30 |

The cruise team reported that 197b detached during a breach. 206b recorded nothing. Deployment durations support
attachment only approximately. No individual identity assumed across dates.
First and last elapsed minute bins and sequential exclusions are in the
output. Of 3412 grid ticks, 3178 failed history screens. Missing follow-up
on 41 of 234 eligible ticks cannot establish silence or immobility.

**Post-score bound.** For any missing B outcome the greatest possible
absolute error saving is the distance between predictions, zero on controls
and 0.2 S on triggers. The nine and 32 missing ticks can save at most
2.231 and 28.718 m in total. Including them leaves at least 0.117 and
0.126 m excess mean error respectively. This bound says nothing about
ticks excluded before forecasting.

Table 2 starts differ by 4644 and 4423 seconds. Neither the elapsed-time
origin nor drift is independently calibrated. [#1627](broken-clocks.md)
did not establish common trains. Adding −1 s to the second clock flips
14 and 22 flags among retained decisions, including 197a tick 493 and
206a tick 664. Every ±1 and ±60 s run loses to S. At +60 s on the 16th
only nine controls remain. Replacing 12:01:41 by 12:10 as a stress test
of the [Ward discrepancy](../../SOURCES.md#s300c-which-tags-overlapped)
leaves only nine triggers and error 1.277 versus 1.038. No clock was
selected by performance.

No source, arrival or listener qualifies. Without waveforms and independent
pressure, copied clicks, echoes, competing peaks, clipping, masking, filter
delay and travel time cannot be bounded. Even the order of cue and movement
is uncertain. Test new pairs across confirmed dives with synchronized
continuous sensors, audited focal clicks and direct arrivals before drawing
any inference about recipients.

Codex designed and scored the test, checked nominal histories after deleting
all later marks and independently rebuilt the nominal comparison with
integer time buckets and decimal arithmetic. A separate replay also reproduced the seven mean errors for all 15 date and analysis combinations to six decimal places. No frozen score changed.
