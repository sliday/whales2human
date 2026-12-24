# T-1801 · Does a quick ending keep the next call at five clicks?

**Inconclusive.** After two five-click calls, the first by B and the second
by A, we expected B to stick to five more often when A's last two gaps
were short relative to its first two. The counts went the other way.
B changed length after **15 of 158** compressed endings and **1 of 53**
others. The forecast learned that opposite direction in every fold.
It gained just **0.000399** in mean squared probability error, below
the planned 0.002. We cannot separate shape from duration in these local
comparisons.

2026-12-23 · @ormeilu with OpenAI Codex · [#1801](https://github.com/DenisSergeevitch/whales2human/pull/1801)
· [Plan](../../experiments/keep-five/plan.md) · [Replay](../../experiments/README.md#t-1801)
· [T02](shared-rhythm.md) · Exploratory, all dates previously used.

## Why keep both counts fixed?

Copying A's count and repeating B's own count both predict five.
[Opening mismatch](count-surprise.md) tested differences in pace.
[Heard type](../failed/wearer-heard-type.md) and
[cross-transition](../failed/cross-transition.md) forecast the reply
type. Here the cue is the order of intervals at a fixed count. The first
two gaps must take at least 1.5 times as long together as the last two.
B can keep five even if it uses an entirely different rhythm.

At 0.25 s after A's marked end, predict whether B's next mark within
10 s has a different count, conditional on that return being listed.
The baseline knows B's recent pace and shape, both durations, overlap,
relative timing, the past minute's calls and local voices, and B's depth
and depth change in the five seconds before A started. Add one flag for
compression. The plan was committed at `00841d2a3`, with clarifications
at `0eafe72b6` and the scorer at `ce41729ff`, all before scoring.

## What was observed

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
reannotated Dominica Sperm Whale Project recordings. We used one primary
tag per date with [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture)
pressure. Across 146 excerpts the 3,038 marks list 17,060 clicks.
Of 1,164 focal marks, 220 failed the five-click screen, 276 had no
qualifying other end, 182 had an ineligible first other call, 207 had
another B start by decision time and 12 had a competing other start.
Hiding later marks and unfinished calls' endings left all 267 decisions
and their inputs unchanged.

Of 198 forecasts after compression, 36 lacked a return and four had
disputed credits. Of 69 others, 13 lacked a return and three had
disputed credits. The seven conflicts were on 090a (3) and 091b (4).
No further mask removed a case. In the 50 scored excerpts, B made
five clicks 195 times, six 13 times, and seven, nine and 17 once each.
No call shortened. A missing mark cannot establish silence, especially
[near the surface](deaf-surface.md).

| Date · tag | Fold | Changed / compressed | Changed / other | History Brier | With shape |
|---|---|---:|---:|---:|---:|
| 2014-04-16 · 106a | a | — | — | — | — |
| 2014-04-24 · 114b | b | 1/12 | — | .078593 | .078659 |
| 2014-04-29 · 119a | c | 0/4 | — | .025645 | .028622 |
| 2015-03-02 · 061b | d | 7/55 | 0/7 | .098100 | .097809 |
| 2015-03-19 · 078a | c | 1/11 | 0/2 | .081255 | .081853 |
| 2015-03-26 · 085a | c | 3/47 | 0/11 | .060081 | .058837 |
| 2015-03-31 · 090a | c | 1/18 | 0/7 | .046596 | .046264 |
| 2015-04-01 · 091b | c | 0/2 | 1/13 | .069996 | .069795 |
| 2015-04-07 · 097a | c | — | 0/5 | .006244 | .004079 |
| 2015-04-10 · 100b | b | 2/4 | 0/6 | .190926 | .189612 |
| 2016-04-12 · 103a | e | — | 0/1 | .000533 | .000274 |
| 2016-04-24 · 115b | f | — | — | — | — |
| 2016-05-12 · 133a | b | 0/5 | 0/1 | .000500 | .000585 |
| All calls equally | | 15/158 | 1/53 | .075013 | .074517 |
| Four populated folds equally | | | | **.064506** | **.064107** |

The table shows dates held out together by shared focal IDs and adjacent
dates. Each scored fold weighs one quarter, including a single return
on 103a. Always predicting five scored .067512. On 091b, S19A lines
2705/2706/2708 (header 1), after an uncompressed A, B rose to six.
Adding shape lowered the forecast of a change from 4.69% to 3.77%.
Even on 100b lines 3078/3079/3080, after compression, it raised the
forecast only from 3.18% to 3.63% before a six.

## Can timing and setting account for it?

- The fitted slopes were +.113 to +.219 per training standard deviation.
  Deleting each fold and refitting gave gains of .000188 to .000497.
  Without the largest date (061b, 62/211) the gain was .000399.
  Moving pressure back 0.1 s gave .000399. Requiring no P/A overlap,
  a half-second lead and no A/X gap-vector match left 76 cases and
  gain .001216 with the original predictions.
- Rotating the flag within excerpt and A role gave gains at least
  this large in 77 of 499 draws (corrected tail .156). This shuffles
  the link to duration too. Only 90 cases could change flag.
- **Post hoc duration audit.** Of 57 excerpt/role combinations, only
  11 contained both shapes. In these, B changed after 5/70 compressed
  calls and 0/20 others. In **all 11**, even the shortest compressed call
  lasted longer overall than the longest other call. The gaps between
  the two duration ranges ran from 10.719 to 719.995 ms. Summing the
  intervals instead gives the same ordering. A model can adjust for log
  duration, but there is no direct comparison at equal duration inside
  any of these groups. A nonlinear effect of duration remains possible.
- Only three folds had both cues and a change. The planned five-fold
  support condition was impossible on this sample. Even three favorable
  independent fair signs would have probability .125. Shared training,
  [recurring social units](encounter-gap.md) and linked calls make this
  an illustration, not a significance test. The opposite sign is no new
  prediction and weak effects remain open.

Codex chose the test, wrote the programs and ran a separate calculation
backwards from B's returns. Decimal timestamp conversion and a BFGS
optimizer reproduced every scored triple and outcome. The largest
probability difference was below 0.00000004. Same analyst and recordings.

## What would decide it?

The recorder's focal flag and other local roles are provisional. A can
start during B's last call. A tag recording an arrival establishes neither
a direct path nor hearing. Echoes, attachment, clock alignment to pressure
and the intervals used to assign a call remain uncertain. No claim about
a named listener or cause follows.

Seek continuous, independently localized pairs with verified arrivals,
both rhythms **at overlapping durations for the same caller in the same
bout**, and enough changes in at least five separate groups. Keep the
original direction and compare within that common duration range.
