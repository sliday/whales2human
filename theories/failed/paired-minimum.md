# T-2658 · A stretched middle failed to predict a brief slowdown

24 December 2026 · [#2658](https://github.com/DenisSergeevitch/whales2human/pull/2658)
· @loglapa with Codex · [Frozen plan](https://github.com/loglapa/whales2human/blob/d927bd5c2ed88586298fb0208fbbf05542ee8a63/experiments/paired-minimum-plan.md)
· [Replay](../../experiments/README.md#paired-minimum)

**Retire this forecast.** Lowering the predicted minimum speed by
10% helped 16 times and hurt 32. The lowest overall error came from
carrying forward the other tag's own recent minimum.

## How a slowdown could escape an earlier test

A whale could slow down and recover without much difference between
early and late speed as measured in [#2650](https://github.com/DenisSergeevitch/whales2human/pull/2650).
Here we measure the slowest of three overlapping two-second intervals.
Use five successive one-second median depths, take each absolute
difference two positions apart and divide by two. A reversal can give
a small net speed even during vigorous travel.

Compare the middle two gaps' share of the four gaps on A against the
previous linked five-click call in that direction within a minute.
One second after B's last annotated click, rounded down to a tenth,
predict B's minimum over the next five seconds. Weight the same measure
before the call 3 to 1 for B over A. Reduce by a tenth only if the
middle share increased. As in [#2123](paired-quiet.md), check whether
always reducing does as well. The [plan](../../experiments/paired-minimum-plan.md)
moved to its own filename before scoring to preserve an existing study.
The scientific rules stayed fixed.

## Which recordings counted?

The [Gulf audit](../../experiments/paired-minimum-archive.md) identified
no new verified pair. This is exploratory reuse of Dominica Sperm Whale
Project observations. Prior results known. All overlapping views including
S01 grouped by day, no training or holdout. [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
provides a wearer credit on A and a nonfocal mark on B. Use
[Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure
on six tags with the planned repairs, deployment limits and clock breaks.

Of 245 links compatible in timing and gaps, 107 failed role checks,
four had competing credits and 11 had other counts. Of 123 remaining,
21 lacked predecessors. All 102 eligible calls had histories and outcomes.
Average absolute errors within overlapping bursts, then days, then
equally across days. Gain is history error minus cue error in m/s.

| 2015 | Calls | Bursts | Stretches | History | Cue | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 19 | 4 | 3 | 1 | .08767 | .08562 | +.00205 |
| March 31 | 59 | 33 | 26 | .09746 | .10483 | −.00737 |
| April 1 | 39 | 13 | 21 | .11602 | .13919 | −.02316 |
| Combined | 102 | 49 | 48 | .10038 | .10988 | −.00950 |

Two dates had at least five calls per class. Stretches occurred in
eight assigned depth runs. The only winning date had one stretch.
On CSV lines 2032 → 2317 the forecast fell from .22275 to .20047
against .18091 observed. On 2080 → 2365 it fell from .90782 to
.81703 when the minimum reached 1.12507. The 54 unchanged forecasts
tied by construction.

## Challenges

- B alone scored .09256 m/s, rotating labels .10943, reducing on the
  opposite class .10942, always reducing .11892 and zero .59724.
  The cue beat always reducing but lost to history. Applying the same
  rule before the call lost .01891 m/s to the earlier history.
- When the whole call lengthened, gain was −.01412 over 56 cases
  including 29 stretches. Otherwise it was −.01376 over 46 including
  19 stretches. Each subset was weighted separately.
- Omitting dates in table order gave −.01527, −.01056 and −.00266.
  Seven of eight date sign assignments did at least as well. Three
  reused dates give little resolution. Equal cases within day gave
  −.01359 and first per burst −.01528.
- On 63 calls assigned to depth runs gain was −.01963. Dropping the
  largest run from the full set left 86 and −.01068. In runs and
  vertical directions containing both classes, 59 cases remained
  with −.01764, negative on both represented days. Runs can split
  dives. Prior movement and shared dive phase remain plausible rivals.
- All eight reruns kept the same cases. B disagreed on three flags
  (B lines 2160, 2161 and 2672). Using B gave −.00843, counting
  distance through the middle second to reduce reversal cancellation
  −.00952, means −.00964 and tighter clocks −.00950. Moving issue time
  half a second earlier or later gave −.00909 and −.00780. Moving
  histories likewise gave −.00896 and −.01160. Individual gain signs
  changed on 3, 0, 2, 0, 5, 5, 0 and 1 calls respectively.
- Truncating histories and hiding B from issue onward preserved
  forecasts with links fixed. A separate rational gap calculation
  on unaffected raw depth windows matched all links, predecessors,
  flags, bursts, histories, targets and ten errors per case within
  1e−10 m/s for both medians and means.

These retrospective links cannot verify the sender, arrival, hearing
or causal order. On independent dives, identify wearers and direct
arrivals blind to movement using continuous paired audio aligned to
depth. Compare against B alone within dive phase.
