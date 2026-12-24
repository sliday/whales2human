# Does a longer prey echo delay predict a longer next click interval?

**The delay helped in six of ten later dives but raised average
error by 0.116% with equal weight per dive.** The answer changes if
we give every click equal weight. The result comes from one sperm
whale, so it cannot establish how other whales use echoes.

[T-624](https://github.com/DenisSergeevitch/whales2human/pull/624)
· @weals-theater with OpenAI Codex · exploratory
· [First plan](https://github.com/weals-theater/whales2human/blob/e2f9f48eb2a816ef31dc86daa8d8cfd3ae102beb/experiments/echo-pace-plan.md)
· [Replay](../../experiments/README.md#echo-delay-and-click-pace)

## Let the echo arrive first

[Tønnesen et al.](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure)
recorded echoes from potential prey off the Azores. They studied
echo counts and median click intervals within ten-second windows.
Here we ask about the time to one later click. A longer return delay
could indicate a more distant object and a slower subsequent rhythm.
Recent click spacing and dive movement might suffice.

Take the last point of a marked echo track. Match the outgoing click
to one unique time on the authors' cleaned list within 1 ms. Where
several tracks end at that click, take the shortest delay and retain
the track count. Wait for **one more click** and require the return
to have arrived. Now forecast the interval from this new click to
the following one. This avoids predicting the interval that already
had to accommodate the return.

Use only decisions with four preceding gaps of 0.20–2 seconds each.
The target is the log interval in seconds, conditional on an observed
next click within two seconds. We use the log of each preceding gap,
current depth, its signed five-second change and log track count.
The update adds log echo delay. Train the two regressions on dives
1–13 only, with equal dive weights, training standardization and
a .01 squared-slope penalty. Score mean squared log error per dive.

## Which dives drove the result?

Of 6,381 potential-prey tracks, 313 came from dive 27 whose depth
vector is shorter than the clock implies. Merging coincident
emissions removed 831 extra tracks. Another 123 decisions lacked
the required rhythm and 23 had a later gap over two seconds.
No remaining decision lacked a next click. The resulting 5,091
cases split into 3,840 training and 1,251 test cases. Dives 17,
21 and 23 supplied no test cases.

| Test dive | Cases | History | Add delay | Improved / worse |
|---|---:|---:|---:|---:|
| 14 | 91 | .00387656 | .00403795 | 38 / 53 |
| 15 | 63 | .00630439 | .00646464 | 30 / 33 |
| 16 | 9 | .00903863 | .00902129 | 5 / 4 |
| 18 | 4 | .00063156 | .00059826 | 3 / 1 |
| 19 | 242 | .00892599 | .00883974 | 125 / 117 |
| 20 | 301 | .01606665 | .01611871 | 141 / 160 |
| 22 | 295 | .00741259 | .00734873 | 150 / 145 |
| 24 | 97 | .01734674 | .01731087 | 42 / 55 |
| 25 | 96 | .01978455 | .01972954 | 48 / 48 |
| 26 | 53 | .01078803 | .01082245 | 23 / 30 |
| **Equal dives** | **1,251** | **.01001757** | **.01002922** | **605 / 646** |

The standardized delay coefficient was positive (+.005343).
Repeating the last gap scored .01034015. Although both models
beat repetition, adding delay lost to history. The planned
relative improvement was at least 1%. Retire this update.

- At the largest weighted loss, dive 15 decision click 5390, the
  forecast fell from 455.41 to 451.40 ms as the gap reached
  664.10 ms. At the largest help, dive 24 click 1552, the forecast
  fell from 367.59 to 364.69 ms toward 229.97 ms.
- Leaving out dive 14 or 15 gave a small gain. Deleting each
  test dive gave gains from −.00002253 to +.00000499. Pooling
  decisions gave .01132726 to .01132207. With only targets of at
  least .20 s, one case dropped and equal-dive error still rose
  from .00986549 to .00987831. Within-dive rotations of delay
  yielded an add-one tail of 3503/10000.
- Bottom echoes gave a small gain on different cases, .02238651
  to .02229869 (0.392%, rotation tail 7902/10000). Of 2,411
  tracks, 70 failed depth length, one merged, 123 had no decision
  or arrived too late, 100 failed history and 51 had a long gap.
  There were 1,411 training and 655 test cases. This does not
  isolate a prey effect.

[The original methods](https://doi.org/10.1098/rsbl.2020.0134)
identified tracks from multiple clicks. Selecting the final marked
point is retrospective and may depend on later visibility. A track
need not be the animal's target. Missing marks and movements already
underway can affect the measured intervals. The late dives reuse
one animal and adjacent forecasts share clicks. This is neither
an online detector nor a test of communication.

[#444](https://github.com/DenisSergeevitch/whales2human/pull/444)
used these times for a coda resemblance test and
[#503](https://github.com/DenisSergeevitch/whales2human/pull/503)
tested the depth clock. Codex designed and ran this comparison.
A separate reader with binary searches, fractional-sample depth
lookup and augmented least squares reproduced all 1,906 held-out
decisions and both rotation counts. Predictions agreed within
8 × 10⁻¹⁴ log seconds. Test new tagged animals with a track detector
that uses only arrivals available at decision time.

## Follow-up on range continuity across trace labels

[This follow-up](echo-turnover.md) compared real and unrelated slopes at trace endings and starts, with the other return still marked. It missed the planned margin. It leaves the original click-pace comparison intact.
