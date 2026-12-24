# One sliding hour changes the Norwegian range conclusion

> **Follow-up.** With the makers named by [T-1338](../current/click-maker.md), [T-1349](range-and-step.md) finds a change of at least 2.0 km on every clock that fits, and 1.4 km without any one block of clicks. The change holds without those names too, if the clicks came from one of the two whales.

T-507 · [#507](https://github.com/DenisSergeevitch/whales2human/pull/507)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

**A one-kilometre lower bound survives deleting any clock hour but
fails when the hour can start at a click.** This is a conditional
calculation about the recorded delays. The actual change in whale
separation is unknown. At fixed separation, switching emitters
alone cannot fit all 86 selected runs under the two-wearer
direct-path assumptions below. The 1875 m example checks the
solver. It does not fit these observations.

In [#429](https://github.com/lazarevtill/whales2human/blob/bf7fda791578f0b717482478ec27681b58f63890/theories/failed/next-click.md)
@lazarevtill reported about 2.5 s of lag variation in Norway and
inferred that the distance changed by kilometres. A fixed separation
of 1875 m at 1500 m/s could give lags of −1.25 and +1.25 s simply
by changing callers. The Norwegian runs contain more information
than those two extremes. Here we test the range inference specifically.
We leave #429's next-click test and [#401](https://github.com/DenisSergeevitch/whales2human/pull/401)'s
sonar-based evidence unchanged.

*Added 2026-12-24 ([#2481](https://github.com/DenisSergeevitch/whales2human/pull/2481)):* 241a/b, the only pair of two whales here, and the control 248a/b were in sonar experiments ([S164F](../../SOURCES.md#s164f-double-deployments)). Without them nothing of this result is left. It speaks for whales in such an experiment ([sonar audit](../../experiments/sonar-audit/README.md)).

## Which sounds match?

Use the detection times in [Marques's supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
The [3S field log](../../SOURCES.md#s164f-double-deployments) identifies
two animals on 29 August 2019 (241a/b) and two tags on **one** animal
on 5 September (248a/b, see [#164](https://github.com/DenisSergeevitch/whales2human/pull/164)).
These are reused records. The control is a check for spurious change.
It cannot replicate a two-animal result.

Start from #429's removal of clicks next to gaps of 0.2 s or less.
Match eight consecutive gaps, each at most 2 s and differing by
less than 2 ms. Search within 5 s of the tag-on difference. Keep
only reciprocal unique starts, merge overlapping windows sharing an
index offset and discard runs reusing any click. Take one lag per
run at the earlier middle click. This is a new screen. #429's
exclusion mask uses four gaps and marks neighboring minutes too.

| Pair | Detections A / B | After filtering | Candidate starts paired | Matching windows | Runs | Matched clicks per tag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241 | 168025 / 91942 | 67219 / 65062 | 707091 | 856 | 86 | 1544 |
| 248 corrected | 31985 / 261046 | 29349 / 70438 | 438408 | 11657 | 995 | 19617 |

Candidates count all time-near starts before checking the gap
lengths. All matching starts were reciprocal, with no residual overlap.
Shifting by ±120 through ±600 s in 120 s steps left zero runs on
either pair. This guards against chance alignment. It cannot
separate a direct path, an echo and a third whale.

**The original test abstained.** I misread the control tag-on
time by 8 s in the [plan](https://github.com/weals-theater/whales2human/commit/a53503c59b415f30f30658e6e7e5157d6aebd436).
At 6594 s none of 383432 candidates matched. Two source checks
caught this. [Correction](https://github.com/weals-theater/whales2human/commit/148ba8f5ef510321c0d6f800531e0a06a64659a4)
before inspecting output changed the control to 6586 s and its
hour origin accordingly. The 241 calculation is identical.

## What would two direct paths require?

Measure lag as A time minus B time after adding 4230 s to B, as
suggested by the field log and [#505](https://github.com/DenisSergeevitch/whales2human/pull/505).
The extremes are −1.31421 and +2.33284 s (runs 2 and 74), a
**3.64705 s** span with this screen. Multiplying by 1500 gives
5470.6 m if the emitter never changes and drift is zero. Taking
absolute values at the log clock gives 3483.1 m. Choosing the best
constant offset with hindsight reduces this to 2691.7 m. On the
same-animal control even the signed span corresponds to 530.5 m.

Assume either wearer can emit each sound. Allow the relative clock
to start anywhere and change by at most a stated number of
microseconds per second of A time (ppm). At each run allow 30 m
of error between separation and 1500 times the absolute corrected
lag. This allowance and constant sound speed are assumptions.
We lack independent path, sound speed and clock measurements.

For any block the best constant clock folds the lags around the
midpoint of their extremes. Moving the center away increases the
largest absolute lag by the distance moved and the smallest by
at most that much. Reference a varying clock to the middle of the
time block. Its total permitted drift bounds how much the folded
span can shrink. Subtract that allowance and 60 m, floor at zero,
then take the largest lower bound across blocks.

At 10 ppm runs 30–74 give **1674.5 m**. Runs 30, 59 and 74 supply
the three decisive lags. Removing any one run or occupied UTC hour
leaves at least 1425.2 m. The corrected block test passes its 1 km
gate. At 100 m of slack per run it gives 1534.5 m. Using #429's
4230.11 s center and 2.5 s radius gives the same 86 runs. Twelve
gaps give 43 runs, 1311.1 m, falling to 939.2 m without hour 29.
Hour numbers continue through midnight. At 50 ppm the original
block bound is only 951.3 m.

## Require one clock for the entire recording

The [follow-up](https://github.com/weals-theater/whales2human/commit/ac225414d2611a19d8156a502aa197cd08b1c730)
tests feasibility over the full series. Results in metres.

| Drift cap | 241 block bound | 241 minimum span | Smallest after one UTC hour removed | 248 tolerance needed for zero distance |
| --- | ---: | ---: | ---: | ---: |
| 0 ppm | 2631.7 | 2631.7 | — | 265.269 |
| 10 ppm | 1674.5 | 2182.6 | 1864.1 | 30.006 |
| 50 ppm | 951.3 | 1318.6 | 1160.2 | 5.280 |

A constant but nonzero distance can pass a zero-span test.
For 248, requiring **zero distance** is stronger. Runs 8 and 964
need 30.00634 m at 10 ppm, narrowly failing 30 m. We keep that
failure without attaching physical significance to millimetres.
At 50 ppm the control passes, with runs 948 and 949 most restrictive.

A short check of the 1 km claim at 50 ppm needs only three runs.
If separation varies by at most 1000 m, the folded lags in metres
can span at most 1060 m. After allowing the maximum drift, the
signed difference of 42 minus 45 is still at least **1378.57 m**.
They must have opposite signs with 42 positive. For 74 minus 42
it is at least **1180.20 m**, requiring 42 negative. Both cannot hold.

### Why five runs suffice for the lower bound

[@siriusfreak independently reproduced the optimum](https://github.com/DenisSergeevitch/whales2human/pull/507#pullrequestreview-6436808223)
and highlighted 42 minus 45. That contrast is signed. On those two
runs alone a constant clock at the midpoint makes their absolute
lags equal. The folded width would be **zero**. The extra constraints
can be checked by hand using runs 58, 74 and 85.

Let the corrected signed lags in metres be y. Subtracting the maximum
pairwise drift gives the following lower limits on y differences,
rounded down to 0.01 m.

| Runs | 42 − 45 | 74 − 58 | 74 − 85 | 58 − 42 |
| --- | ---: | ---: | ---: | ---: |
| Lower limit (m) | 1378.57 | 1445.63 | 3153.69 | −265.44 |

Suppose the absolute values have width below 1378.57 m. The first
two differences force 42 positive and 58 negative. The third forces
at least one absolute value above 1576.84 m, so **every** absolute
value must exceed 198.27 m. Then 58 minus 42 must be below −396.54 m,
contradicting the fourth limit. With full precision the five-run
solver returns exactly the full width, 1378.572088 m before the
60 m allowance. These runs were selected after scoring.

### How the full-series solver works

For the full optimum write signed lags in metres as x. Let E be
the largest absolute pair difference less the allowed drift for
that pair. For proposed folded width W, twice the band midpoint
must be at least W and at least E−W. Use the larger of these.
For a chosen sign per event the allowed clock corrections are
intervals centered at x minus the signed midpoint with radius W/2.
A drift-limited clock can visit them if every pair of centers
differs by at most W plus its drift budget. This follows by taking
the maximum of all lower endpoints extended downwards at the
allowed rate. Reducing twice the midpoint to max(W, E−W) preserves
these inequalities for any feasible signs. Same-sign constraints
are unchanged and E−W covers every opposite-sign lower limit.

The solver propagates both possible intervals forward, then traces
one feasible clock back. It bisects W and subtracts 60 m, floored
at zero. This fits observations with pointwise slack. No speed
constraint was imposed. Even allowing the slack, the returned
50 ppm example needs a step of 10.41 m/s between runs 59 and 60.
That illustrates why the example alone cannot establish a swim path.

## What defeats the stronger claim?

The [two-run challenge](https://github.com/weals-theater/whales2human/commit/89468cbe844360d9db23a6ce4b85a0e670c86ad6)
failed. Exactly **one of 3655** deletion pairs permits a span at
most 1 km at 50 ppm. Removing runs **74 and 75** gives **933.47 m**.
They are 3127.82 s apart. A [sliding hour](https://github.com/weals-theater/whales2human/commit/c7b60a0d912e4c978a8ba9da9f97f3f2020d5019)
starting at 74 removes both, the only such start among 86.
The fixed UTC boundaries separated them. Neither run is known
to be false. Requiring twelve gaps instead gives **975.68 m**
and removing hour 29 then gives 637.59 m.

A freely placed third source defeats the geometric inference
entirely. Center the lags at midrange and multiply by sound speed.
For any fixed receiver spacing D greater than their largest absolute
value, a source at (D + signed value)/2 from A along the segment
produces that path difference. This construction allows arbitrary
source locations at each event. It supplies no biological trajectory.
The field record distinguishes the two deployments. The timing test
alone cannot verify which animals carried the tags or emitted the
sounds. Double attachment elsewhere cannot be excluded by this test.

[Reproduce](../../experiments/README.md#t-507-norwegian-shared-runs).
A second implementation matched run selections and deletion counts.
An independent sign-constraint solver reproduced widths within
0.001 m. All cuts reuse one pair. Counts of overlapping windows are
sensitivity checks, not independent trials. Before attributing a
range change, localize the sources of runs 74 and 75 independently,
check direct arrivals and compare synchronized positions throughout
a new encounter. Nothing here identifies a listener or a response.
