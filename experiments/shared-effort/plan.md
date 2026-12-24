# Do strokes increase after a click train registered on two tags?

2026-12-24 · @alexalexalex333000-ctrl with Codex · exploratory T01.

[Closest #1372](../../theories/failed/sonar-clearance.md) found that
continuing vertical speed beat moving away on the same sw19_241a/b
encounter. A whale might increase effort without changing its vertical
course. If a double detection predicts that response, adding one stroke
to B's own forecast should help more after the train than before it or at
matched times with comparable depth, travel and recent effort.
[#106](../../theories/failed/partner-strokes.md) asked about Caribbean
codas and [#1505](../../theories/failed/stroke-spread.md) about feeding
buzzes including this pair. Shared dive phase, changing effort before the
cue, sonar and a third caller compete with the response explanation.

## One encounter and two measurements

Use the full 29–30 August 2019 Norwegian deployment, no training or
reserve. Both recorders, all excerpts and annotations including #1338,
#1372, #2061, #2582 and #2606 are the same group. Seen their timing,
depth and search results and #1372's 50 trains, 30 initial votes and
26 forecasts. Checked schemas, hashes and coverage, no stroke score.
Only [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt (SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2)
and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
Supplementary_data.Rdata (aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8).
No waveforms. The public lists contain detections on two tags. Detector
independence, direct propagation, reception by the animal and the
identity at each onset remain unconfirmed. Keep claims about the lists.

## Double detections and decision

Rebuild [#1338](../click-maker/click_maker.py) and
[#1372](../sonar_clearance.py) from scratch.

* Sort unique finite seconds per tag with finite depth, add 4230 s to b
  from [pressure](../../theories/current/pressure-time.md), a origin
  30765.4 s after 29 August UTC midnight. Compare starts in [a−3,a+3)
  with four consecutive a intervals >0.2 s, all four b gaps within
  strictly 2 ms of their counterparts. Count candidate matches after
  three agreements and how often the fourth holds before any chaining.
  Repeat with b offset ±60 and ±120 s as accidental-match controls.
* Take all five marks of each success. Sort unique (a time, b minus a)
  and append to the most recently created compatible group (a step ≤60 s,
  absolute delay change <20 ms from its last pair), else create a group.
  Keep ≥12 pairs. At the first mark on each tag take the absolute log
  ratio of the preceding gap to the median of the next three. Call A
  the one below 0.1 if the other B exceeds 0.2. Else abstain. No last
  edge or stroke data used. A is the provisional maker. Rhythm selection
  cannot establish it against third whales or duplicated detections.
* Decision k is B's first S160W minute start ≥10 s after the later 12th
  mark. Confirm first 12 and first vote still exist on prefix lists
  through k. Require four consecutive minute starts through k on B
  and through the latest A start ≤k, age <60 s, and four through the
  pretest index on B. Deduplicate by UTC minute, earliest decision
  then group creation order. Do not select by future outcomes.
  Use only finite depth and stroke fields as needed, flag missing
  outcomes, never infer silence. Baseline subset requires fitBool_baseline
  on A's four starts and B's four including the forecast minute.
* Report subset where the first mark reaches attributed A first on
  pressure time. Repeat with ±1 s common origins, and report order
  also across corrections adding [−1,+1] s and [−50,+50] ppm to b
  relative to midpoint of earliest and latest train first marks. Use
  all four corners. This is a stress range, no fitted timing or choice
  of best clock. If no stable sources, no identified-listener verdict.

## Stroke forecast and challenge

* Predict B's fluken in minute [k,k+60) from median of its previous
  three completed minutes. Compare with that median +1, the smallest
  whole-stroke increase. Positive gain = baseline absolute error minus
  adjusted absolute error. Show wins, ties, losses, raw changes, and
  same adjustment using the last count alone. Before control uses
  B's latest complete minute ending **strictly before** the earlier first
  mark, applying the identical forecast to that minute. Also swap roles
  and redo the selection on the new recipient grid.
* For each issue seek one control on same B within 60 minutes either
  side excluding ≤2 minutes of any retained issue in either direction.
  Require the same four-start histories on A and B, same baseline flag
  and same sign of B's depth change over preceding minute. Minimize
  absolute differences of B depth / 100 m, B preceding change / 20 m,
  A latest depth / 200 m and B previous three stroke median / 2,
  summed. Tie by smaller absolute time difference then earlier. Allow
  reuse, report unmatched and compare paired gains only. These are
  retrospective controls, no guarantee of absence of sound.
* Require ≥12 matched issues, both directions, ≥4 blocks (split at
  successive issue gaps >600 s). Else inconclusive. Retire if mean
  gain <0.1 stroke, or no better than either pretest or matched gain
  on these issues. Otherwise require positive gain using last count,
  above swapped gain, positive in each direction and baseline subset,
  positive with provisional A first, both origin shifts, and positive
  after dropping each block. A missing or failed guard is inconclusive.
  Even passing is exploratory. Report block omission range and no
  between-pair inference. Repeat cross-tag matching and verify scores
  independently. No rescue by tuning horizons.

Run `python -I experiments/shared-effort/run.py CLALL RDATA`.
Keep the source files private and publish only derived locators,
errors and aggregates. The next test needs continuous individual
movement, independent on-animal source labels and calibrated arrivals.

## Measurement check added before scoring on 24 December

[Wensveen et al.](https://doi.org/10.1016/j.marpolbul.2025.117742)
exclude Surface for their stroke analysis due to measurement reliability.
Keep the complete planned score. Also report paired results where neither
B nor its matched control has state Surface in the four minutes ending
with the target minute. Retrospective sensitivity only, no selection
by target state for the primary forecast. A history needs four consecutive
minute starts including issue. Read depth at issue, counts strictly
before issue. For the pretest, index the start of the minute being
predicted. Use the same rule for earlier controls.
