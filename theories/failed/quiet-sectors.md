# T-2121 · Was the second whale already clicking?

**The recording cannot tell us whether a whale waited for another to
stop.** In 57 apparent handovers, the planned search heard an earlier
train in the second direction once. But when we put quiet trains into
copies of those recordings, it missed all 171. An empty stretch on this
detector is weak evidence of silence.

[@karasunokami · #2121](https://github.com/DenisSergeevitch/whales2human/pull/2121)
· 23 December 2026 · Exploratory audit with OpenAI Codex and GPT-6.3 Astra.
The agent designed, implemented and checked the analysis. The second
count is separate code on the same data, with no second analyst.

## Why look before the stop?

The planned tests in [T-2069](https://github.com/DenisSergeevitch/whales2human/pull/2069)
found little average coupling. In a later selection of longer bouts,
[@lwroo counted](https://github.com/DenisSergeevitch/whales2human/pull/2069#issuecomment-7989617432)
**57** starts 20–55 seconds after another direction fell quiet, against
**29** that far before. One possibility is that the second whale was
already clicking and only became loud enough to register later.

A and B are directions at least 90° apart on the same four-microphone
array. We checked the minute just **before** A's final active five
seconds. If a train from B was already reaching the recorder, A's last
click could hardly have started that train. This asks about timing at
the recorder. B's marked start was part of the selection, A's stop
takes two minutes of follow-up to label, and the direction centers use
the full file. These pairs cannot measure how often a stop predicts
a future start.

## The planned test failed

[Plan before scoring](https://github.com/karasunokami/whales2human/blob/327956d6df41b452ca6ec663b4aeafc95f2cd9ce/experiments/quiet-sectors/plan.md)
· [All decisions](../../experiments/quiet-sectors/cases.csv)
· [Counts by date](../../experiments/quiet-sectors/results.txt)

We lowered the energy threshold and required four peaks with compatible
timing and direction. For each pair we also searched directions rotated
by multiples of 15° that were equally empty of strong clicks before B's
start and far from A. Each pair gets one vote minus the fraction of
its comparison directions that also passed. This tests accidental
matches in the same sound. Only B was selected for being loud later.

| Check | Observed | Comparison |
| --- | ---: | ---: |
| B starts after A stops | 1 earlier train, 56 misses | 14 would challenge half the 28-pair difference if each removed one case |
| At least three comparison directions | 1 of 52 | 0.143 cases expected from 393 directions |
| B starts before A stops | 26 of 29 | Loud starts inside the search minute by construction |
| Search ends another five seconds earlier, or omit echo veto | 1 of 52 each | 0.143 expected each |
| Search 6° to 12° from the center | 4 of 52 | 1.031 expected |

The sole comparison hit was one of seven eligible directions on
line 419 of `hunts.csv`. The difference was **+1.65 percentage points**
(95% interval **−0.78 to +6.08**, resampling 44 whole UTC dates).
We retire the planned excess of 14/57, or **24.56 points**, for this
detector. The interval is descriptive. With only two contributing
dates it says little about undetected activity. Equal weight per date
gave +1.95 points. Leaving out one date gave −0.28 to +1.96, and
leaving out one deployment gave −0.30 to +2.09. Just outside the
sector the difference was +5.71 points (−0.09 to +13.18). No gap
had median background more than 2 dB above the flanks. Brief masking
and a whale turning away are still possible.

We verified all 86 pairs at the published centers in the original
sound. None failed coverage, clipping or event checks. Five forward
pairs had too few controls (lines 2824, 2882, 3237, 3970, 4181).
Reverse misses were on lines 1582, 2901 and 3970. The 57 forward
pairs include 54 distinct stops and 55 starts in 51 recordings on
49 dates. The 29 reverse pairs include 28 stops and 28 starts in 27
recordings on 27 dates. Several share a recording or an endpoint.

## How much could we have missed?

After scoring we took four real peaks from B's loud period and added
them at three places in copies of each earlier background. The levels
are added peak power relative to local noise. Each trial started
with a fresh copy. Placements repeat the same source and background.

| Added level | Original rule | Joint steering | Still passed the strong silence check | Recovered among those, original / steered |
| --- | ---: | ---: | ---: | ---: |
| 10 dB, like the one hit | 0/171 | 10/171 | 168 | 0 / 10 |
| 16 dB | 5/171 | 25/171 | 23 | 0 / 3 |

At 10 dB the detector picked all four peaks within 4 ms in 100 trials.
No complete set passed its first check for agreement across microphones.
The added levels were within 0.024 dB of target. The copied peaks
themselves varied in direction. Even restricting the check to the
27 sources whose original angles met every angular rule gave **0/81**
at 10 dB with the planned method and **10/81** with steering. These
brief planted trains cannot calibrate recovery of long natural bouts.
We cannot turn the hit count into an estimate of how many whales were
already clicking.

[Joint steering](../../experiments/quiet-sectors/decisions.md) looks for
one direction that fits all six microphone pairs at once. This
post hoc check found **5/57** earlier trains, all among the 52 matched
pairs, against **0.952** expected (8/393 rotated directions). Its
difference was +7.78 points (+0.90 to +16.40). Three of five hits
came from one deployment. Omitting a deployment gave +2.79 to +9.87.
It recovered 26/29 reverse cases. We kept the original decision.

We then [remeasured the six delays](../../experiments/quiet-sectors/agreement.txt)
at each of the first four steered peaks. On lines 419, 1092, 1179,
1248 and 2994 respectively, 3, 2, 1, 4 and 0 peaks agreed with the
sector and array geometry. Only one quartet passed throughout.
One rotated quartet also passed, in the same recording as that one.
The methods share microphones, calibration and potentially misleading
reflections. Disagreement need not mean the source was absent.

## The early and loud clicks came from different angles

![On two dates the four remeasured early peaks lie near the upper sector edge and the first loud peaks near the lower edge.](../../experiments/quiet-sectors/bearings.png)

The pale band marks the searched minute and the darker band A's final
active bin. The dots show both original lists at every elevation.
Diamonds show the four remeasured times in each example. Close peaks
overlap. Both examples were selected after scoring.

* **21 June 2024, line 1092.** The planned hit in
  `AMAR370.20240621T230124Z` was at 171.6661, 172.6081, 173.8311
  and 174.7737 s. The last was **40.226 s** before even the start
  of A's last bin (215–220 s). B's first loud bin began at 255 s.
  The [separate fit](../../experiments/quiet-sectors/delays.txt)
  placed the early median at +5.02° from center and the six loud
  peaks at −4.74°. Channel 4 relative to 2 changed from +0.406 to
  −0.828 samples. Both shorter and longer windows preserved the sign.
  A later group at 285–290 s returned to +5.43°. Three loud pairs
  were only 13–21 ms apart. A competing correlation peak reached
  98% of the best in a shorter window. Individual peaks can be echoes.
  The first steered quartet shared only one peak with the planned hit.
* **11 August 2024, line 1248.** The steered quartet ended at
  156.5773 s, **48.423 s** before A's last bin began. The early
  median was +4.59°, the eight strong peaks in B's first bin −5.19°.
  Two of the four earlier peaks appeared on the original relaxed list.
  These directions could contain different whales or one that moved.

For a response to A's last click, propagation via B plus a nonnegative
response delay cannot beat the fastest direct path to this same
receiver. Even moving the cue back to the start of its five-second bin
leaves the leads above. A common clock offset cancels. We lack external
bounds on missed direct paths, peak choice, filter delay and clock
drift. We cannot establish the assignments, what B heard or that a
later bout was a response. Earlier cues remain possible.

## What would settle it

On fresh dates track both whales continuously with synchronized tags
or a second array. Verify recovery of weaker trains and bound path
delays. At an observable cue, compare B's next change against B's own
prior clicking, motion and the shared conditions. Keep pauses where
B never starts. A forecast with and without A's cue would then have
a real denominator.

[Replay and failures](../../experiments/quiet-sectors/README.md) ·
[Inputs and credit](../../SOURCES.md#s2121q-quiet-sectors) ·
[All 72 recordings on 68 reused dates](../../experiments/quiet-sectors/recordings.csv).
All came from @abarsegov's T-2069 selection, across 18 deployments
of the University of New Hampshire and JASCO Applied Sciences ADEON
and AEON arrays archived by NOAA NCEI. No independent test set.
