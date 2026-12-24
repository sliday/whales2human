# T01 · Were the search clicks available before the first downward tilt?

2026-12-23 · @ormeilu with OpenAI Codex · exploratory audit

Closest result [T-509](../../theories/current/shallow-search.md) used these
same five Dominica dates. A gain surviving clock repair, wear limits and one
decision before tilt per visit, beating displaced cues, would distinguish
a timely pace forecast from future information and repeated late warnings.
[T-531](../../theories/current/last-ascent.md) checked membership after
clock changes but did not refit. Specifically suspect future A clicks on
078c and future A pressure on 091a despite a nominal five-second guard,
and 091b decisions before attachment. A single future input defeats
availability on that row. This does not imply the error helped the model.

Already read the 68 and 66 results, influential 078c crossing, loss list,
attachment concerns, 70/66 revised membership and related work including
[F02](../../theories/failed/descent-command.md),
[F05](../../theories/failed/fast-listener.md),
[listener map](../../theories/current/listener-map.md) and
[#1724](https://github.com/DenisSergeevitch/whales2human/pull/1724).
Checked hashes, metadata, wear limits and code only locally. No new
recordings in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
with the needed verified arrivals and paired posture identified.
This checks a specific forecast, not another search for a listener effect.

## Reconstruct the original

Use [T-509 pins](../shallow-search/files.sha256) for
[S06](../../SOURCES.md#s06-depth-and-posture) v2 and
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
All dates spent, no partial dates. Keep simultaneous tags, both directions,
S01 and S19A reannotations together. No other input calls.
Following [the original scorer](../shallow-search/score.py), add the last
column to the second tag to get the first tag clock. Use seconds throughout.

| Date | first | second | offset |
|---|---|---|---:|
| 2014-04-29 | 119a | 119b | 1870.17 |
| 2015-03-02 | 061b | 061c | 3833.84 |
| 2015-03-19 | 078a | 078c | 2466.84 |
| 2015-03-31 | 090a | 090b | 1449.72 |
| 2015-04-01 | 091a | 091b | 2011.47 |

* A is the provisional maker from the search list, B the other recorder.
  From file zero take finite 10 Hz p and pitch (degrees), stop exclusively
  30 s before whole-second file length or earlier W02 limit (119a 33470,
  119b 31620, 061b 26830, 078a 35600, 090b 32485). Floor sample
  times. D, V, P mean trailing ten-sample median depth, difference
  from that median five seconds earlier divided by five, and trailing
  ten-sample mean pitch, all including the endpoint.
* Issue on B native pressure minutes starting at 600 s. Require A also
  inside record from 600 s. Require B raw depth ≤10 m throughout
  [−30,0], V <0.2 m/s and P ≥−5° at 0 and −25, A D ≥30 at −5,
  B through +190. Unique click seconds per tag rounded to ns. A cue
  uses (−25,−5], ≥8 adjacent gaps in [0.25,1.50] s, fast iff their
  median <0.50 s. Reject if any five consecutive A marks here match
  five consecutive B marks in (−60,0] within 2.5 s at start and
  2 ms per gap (inclusive). Missing marks do not imply silence.
* Outcome is first raw B sample ≥30 m in (0,180] followed by 100
  samples all >20 m. Count unique tag/tick crossings too.
* Distance is Euclidean on B D/3, V/.2, P/15 at issue, seconds since last
  raw depth >10 capped at 600 divided by 180, B mark count in (−60,0]/20,
  A D/200, V, P/30 at −5, A count in (−45,−25]/20, (median regular gap
  there −.5)/.15 or zero if none, and indicator of any such gap.
  Hold out each of the first four dates in turn, never train on April.
  Take up to five nearest per other training date, stable ties first tag
  as A first, then reverse, chronological within direction. With n total,
  p=(1+hits)/(2+n), q=(1+fast)/(2+n). Multiply p's odds by
  2^(fast−q). Report equal-date mean Brier saving (history minus updated)
  and April separately trained on all four. Reproduce .196688 → .194972
  and .222702 → .196896 within .000001 or investigate first.

## Challenge in fixed order

1. On the original decisions compare the last A mark used, A's last
   motion sample and B's issue on the corrected axis. Count strictly
   positive leads separately, including the actual number of late marks.
   Apply [T-531's seams](../ascent-steps.md) to native timestamps before
   comparing. Add 11.23 s from 16345.6 inclusive on 078c pressure and
   clicks, from 6432.4 inclusive on 091a pressure only. Also cross
   March 9, 13, 17 and 11.23 with April 11.23 and 11.268. These are
   scenarios, not a drift bound. Rebuild and refit the original comparisons
   on each corrected axis. Retain native B grid. Require uninterrupted
   coverage from −600 through +190 on B and −45 through 0 on A,
   excluding any intersection with the open interval between the last
   pressure sample before a skip and first after. Count changed fast flags
   on common keys and losses/gains of decisions.
2. On nominal repaired clocks impose [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings)
   on_whale_s inclusive to off_whale_s exclusive in native pressure time
   over the same required intervals. Report issue itself outside wear
   separately. Retrospective mask only, possible slip including 090b.
3. For the primary before-tilt check also drop either direction involving
   post-step 078c (unknown duration). Require B's P and V limits at
   **every** tenth from −25 through issue, catching intervening dips.
   Keep the first qualifying decision per B visit (same last >10 m tick
   since file start, or same absent tick). This concerns the first
   detectable tilt in this cue window, not any earlier bend or a
   microscopic turn. Repeat requiring a new P <−5° strictly after
   issue and no later than first qualifying crossing for a hit.
   Also repeat excluding 090b entirely, and separately block known
   repeated wearers 078/090 and 119/091 from training and 090 for
   adjacent April. Refit each time. Include a time-shallow-only distance
   control, and never-depart. Compare B's prior D change −45 to −25
   by pace. Print every primary decision with the two probabilities.
4. Shift flags within each A in chronological order, rotating right by
   independent uniform steps including zero, 999 draws (NumPy default_rng
   509, sorted A, draw 999 per tag), refit q. Count savings at least
   observed within 1e−14. Repeat on April holding training fixed.
   Report each development date and omit each with refit. Audit the
   original and primary counts and scores by an independent implementation.
   Change post-issue samples and marks in a synthetic prefix test.

Use [T-509's](../shallow-search/plan.md) support floor of 30 development
decisions, eight per pace, three mixed dates plus six distinct departures
on ≥2 dates. Less means inconclusive. With support, nonpositive primary
gain retires this update here. A candidate needs ≥.005, gain on ≥3 dates
and every deletion, better than both controls and 95% of rotations, and
positive April gain with both paces. Otherwise inconclusive. Even four
independent day signs give minimum one-sided probability 1/16. No
confirmatory test or reserved data. A five-second buffer permits 7500 m
at an assumed 1500 m/s on perfect clocks. No direct arrival, path, echo,
source identity or hearing is verified here. Abstain from any identified
listener claim even on a gain. Next need independently clocked tracks and
audio on B. No threshold tuning.

Replay with Python 3.12, NumPy 2.4.6 and SciPy 1.17.1, D outside checkout
holding the pinned files plus deployments.csv from S1639B.

```sh
python3 -I experiments/pace-before-tilt/audit.py "$D"
```

### Implementation notes · 2026-12-23 before scoring

Require A wear through issue, B through +190. Count wear at issue on
each tag's native pressure clock. For the post-step exclusion use the
078c pressure time at issue. Block 078/090, 119/091 and 090/091 together
in one sensitivity run. Reinitialize the rotation seed for April and
rotate only April there. For the original replay also retain windows
crossing seams, just as published. An A mark counted late need not
change the median. Count all late cue-window marks, then test the
median classification after removing them (insufficient gaps abstain).
