# Do the last two minutes of neighbour information matter?

@ormeilu · 2026-12-23 Moscow · exploratory LISTEN test, before scoring

Closest is [T-1257](../../discoveries/shared-depth.md), also used by
[T-1692](../../theories/failed/depth-disagreement.md) on the same 2020
ADEON encounters below. If the latest positions inferred from ordinary
clicks help beyond a persistent local hunting layer, updating the neighbours
should beat keeping their earlier estimates **in the same recording for
the same focal track**, as well as using that track alone.

T-1257 compared to other recordings and T-1692 contrasted depth directions
against an older layer. Neither result distinguishes an update from simply
remembering the neighbours in this file. Even a useful update could reflect
prey moving, changing membership or correlated errors in range.

## Inputs and split

Use only @abarsegov's [forecast table](../adeon/vertical-forecasts.csv)
and [manifest](../adeon/test-files.csv), SHA-256 respectively
`2d6aa0483b8fa67cb589ca22d5749c257625aab62b6c707c395ddd7530caa003`
and `ded556189117beeab3ff98f26cf17642cf12a8e6b01e3721c34c1afbf33ffc1e`.
Check each recording by basename and UTC date against the listed file.
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020), ADEON team,
NOAA NCEI, [original archive](https://doi.org/10.25921/0ysj-0c90).
This checks derived numbers only. No raw tracks or audio read.

Already seen: the parent scores and examples, including T-1692's June 26
miss, methods, headers and the availability of keys at 120 and 180 s lag.
No refresh losses examined. No training or reserved test. Keep all views
of these spent 2020 dates together, including SAON and #1060 where they
overlap. BLE AMAR705 March 17, April 5 and 15, May 3, June 7, 8, 9, 12,
15, 21 and 26, July 3, 4 and 6. CHB AMAR706 August 8 and SAV AMAR679
August 17. Recording start UTC defines date. Group consecutive dates
again as a check for recurring animals. No partial dates, no joining
tracks across files. The 2018–19 development fits are inherited.
[#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522)'s
2017–18 table lacks the focal ID and time required to repeat this join.

## What is measured

B is a local track. A is the mean over other qualifying tracks at that
instant. Neither the number nor continuity of A's members is published.
The cue is relative depth and vertical speed from direct and reflected
clicks, not call content. Use the printed values on one 16 kHz lander
clock per file, zero added offset or drift. See the [parent screening
rules](../depth-disagreement/README.md#reading-the-clocks) and
[export](../adeon/depth_checks.py). Trains need at least 60 clicks,
median gap above 0.4 s and over 40% of gaps within 0.12 absolute log
ratio of the running seven-gap median. Separation needs 20 s overlap,
median angle at least 5° over 25 points and fixed-lag copy fraction
below 25% both ways. Rate fits need at least 12 paired clicks spanning
60% of the window, range at most 3.5 km and absolute speed below 2.5 m/s.
Tracks, separation and follow-up are screened retrospectively. Echo
smoothing and missed direct paths can affect the estimates. There is
no independent clock or observed arrival at B. Do not infer hearing,
identity, a response or silence.

## Frozen comparison

Use each unique (recording, whale, second t) row in the 629-row export
once. Grid starts at 120 s, steps by 60 s with at least 120 s left.
Require a row at exactly t−120 for that recording and B. This is the
shortest grid lag whose old follow-up ends by t. Never use its outcome.
Abstain on absent match or missing/nonfinite required measurements,
count missing current outcomes separately. Ignore earlier_depth_m.
No restriction by direction or size of the change.

At t, d = depth_m, v = last_rate, a = neighbours_depth_m and
w = neighbours_rate refer to [t−66,t−6) seconds. u = rate_before
covers [t−126,t−66). Use metres and m/s positive down. Forecast
y = next_rate over [t+6,t+120). The six seconds on each side reduce
cross-boundary smoothing. Use the [original coefficients](../adeon/vertical.py)
without refitting. With x = d/500 and z = min(d,300)/300,

- History H = 0.29 + 0.332v + 0.189u − 0.125x − 0.087z − 0.066x².
- N(a,w) = 0.215 + 0.323v + 0.187u − 0.035x − 0.069z − 0.083x²
  + 0.01w + 0.128(a−d)/500.
- Fresh F = N(a,w). Memory M = N(a0,w0) using **only** the two
  neighbour columns from t−120. Both use the same current B terms.
  Thus F−M has no B term. M breaks the contemporaneous link while
  retaining the local group context.

Run `python3 -I experiments/depth-refresh/score.py` from the root.
For each rival compute squared loss of rival minus squared loss of F.
Average over rows per UTC date, then equally over dates. Count wins,
ties and losses by exact printed-input arithmetic. List dates and all
misses by CSV line. Require 10 dates and 50 matched rows for a verdict.
Below that, inconclusive. Nonpositive mean saving against either rival
fails the prediction. Require both lower 95% limits and both savings
after dropping any one date to stay positive for a candidate, else
inconclusive. For each comparison draw 20,000 samples of as many dates
as observed with replacement, Python Random(1257).choices on sorted
dates, fresh seed per comparison, ordered means at ranks 500 and 19500
from one. This describes date sensitivity, not independent whales.

## Attempts to break the interpretation

- Compare projected memory N(a0+120w0,w0), no clipping, and report
  the depth-only update N(a,w0) against M. Reverse the update (2M−F)
  to test whether its direction helps. None can rescue the main test.
- Check rows with u(F−M) ≤ 0 and separately v(F−M) ≤ 0. Was B already
  moving with the update before the fresh minute or during it? Report
  up/down disagreements (opposite nonzero signs of F and M) and hits
  (strictly same sign as y). Forecast speed and reversal are different.
- Repeat with a 180 s lag for a full minute between old follow-up and t.
  Also check equal recording weights within dates, first matched t per
  recording and B, BLE only, pooled rows, and equal weights for maximal
  runs of consecutive UTC dates (average date scores within each run).
- Independently recount from CSV columns and verify the loss difference
  (F−M)(2y−F−M). Change future values and check that forecasts do not
  change for fixed parent rows. No substitution can audit how upstream
  track selection would change with the raw audio.
