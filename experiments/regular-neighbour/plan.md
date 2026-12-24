# Does an even run predict another track settling into rhythm?

23 December 2026 · @AlexandrYZ with OpenAI Codex · frozen before scoring

[The closest result](../../theories/failed/california-rate-coupling.md)
and [#2086](https://github.com/DenisSergeevitch/whales2human/pull/2086)
share these California recordings, but if timing within a window matters
beyond the number of detections, A's even spacing should help forecast B's
next even run even against a control that preserves A's count.
[Similar pace](https://github.com/DenisSergeevitch/whales2human/pull/1979)
doesn't require regular spacing. A transition to steady searching could
be shared. The strongest rival is changing detectability of both trains
as noise or orientation changes. B may also be regular already.

## Independent survey split

Use @meowfield's published detections as fixed annotations, both panels
pooled within survey, at commit 4ba6d7d26. Check SHA-256 of
[files](../california-rate-coupling-files.tsv)
`51cac0dc1eca96630f1591bfdef06734afa3d212b8edb18cfad83a09ea093a9c`
and [pairs](../california-rate-coupling-pairs.jsonl)
`40291ddf2435fb0deb6cd982533eb6c6e04b085472b2b05023b17beb770ad8ad`.
The file ledger gives each stereo view, raw digest, rate, drift and UTC
date. Use [NOAA SWFSC / NCEI PASCAL](../../SOURCES.md#s285p-pascal-recordings)
2016 for fitting only and [CCES](../../SOURCES.md#s279a-california-current-audio)
2018 for a single transfer test. No date, drift within a survey, excerpt
or other view crosses years. Keep all 64 files, including the 48 without
pairs, in the inventory. No partial dates. By month and day, * marks
dates with pairs per metadata.

- Fit 2016 Aug 28, Sep 2, 3, 4, 9*, 10, 14, 25, 27*, 28.
- Test 2018 Aug 1*, 10, 18, 19, Sep 17, 28*, 29*, Oct 4*, 7, 19*,
  Nov 1, 2*, 8, 10*, 12*, 14, 20*.

Exploratory. Read the earlier rate results, pair inventory and schema,
no even-run outcomes. Both years are spent in the project, including
same-hour development in [#1429](../../theories/failed/california-rate-coupling.md)
on Sep 4 and Aug 1. No blind reservation or new individuals assumed.
Separate recordings from the Dominica and Norway runs #1589, #1596 and
#1746. Do not add other tables or infer independence between adjacent
dates on a drift.

## One forecast per B, file and time

Start at file second zero. Take every ordered pair in the JSONL without
new path screening. Track numbers are local. The parent uses vertical
stereo delays, separation and echo vetoes, but also full-file filtering,
duration and pair screens. Assignment is retrospective. These are
anonymous detections, with no claim of direct arrival, hearing or a known
listener. No inter-recorder offset. Use integer ticks of 10 microseconds
(round supplied seconds times 100000). All time windows are half open.

- Adapt [#1429's grid](../california-rate-coupling-plan.md).
  Use t = 12, 14, … through t ≤ dur_s − 13. Early and late are
  [t−12,t−6) and [t−6,t). Require at least two B marks across them and
  at least four A marks late so both cue classes can have an even run.
  Pick the most late A marks, ties to lowest numeric A ID.
  No future noise screen. Abstain otherwise.
- Following [the Martinique interval screen](../../theories/failed/martinique.md),
  an even run means any four consecutive marks entirely within the window
  whose three gaps are each 350–1300 ms inclusive and each within 20%
  of their median inclusive. Check every such quartet. Cue = even A late.
  At t predict any even B run in [t+1,t+7), leaving one second to reduce
  immediate overlap. All windows have file coverage. No such run scores
  zero even if B drops out. This measures only the detection record.
- Baseline = fraction positive among 50 nearest fit rows (all if fewer).
  Minimize sum of absolute differences in early and late A and B counts
  (four features), plus 4 per mismatch in B early, B late and A early
  even flags, plus absolute difference in noise slope in dB. Slope is
  late minus early median of the six one-second noise_db values in each
  window, averaged middle two. Use integer thousandths of dB and retain
  half steps. Break ties by file name, numeric B, t ascending.
- Add five percentage points when cued, capped at one, an effect worth
  one extra run per twenty cued forecasts. As offline control apply that
  same increase using the previous cue in time, wrapping separately
  within each test file, B and exact late A count (singletons unchanged).
  This holds the opportunity for a run and overall cue prevalence fixed.
  Also report scores on the same predictions with B late even excluded
  and with a three-second guard ([t+3,t+9) test outcome only).

## Decision and checks

Run `python3 -I experiments/regular-neighbour/score.py` from root.
Report positives / issued, exclusions, all three mean squared probability
errors (Brier) within UTC date then equally over test dates, and ranges
after dropping each test drift in turn. Inconclusive below 100 training
or 100 test forecasts, four scoring test dates, two test drifts,
20 cued tests or ten changed control flags. Otherwise retain only if
the cue lowers equal-date error by at least .001 vs history, beats the
control, beats both after each drift omission and improves on history
when B wasn't already regular (empty subset inconclusive). Else retire
the adjustment. Longer guard is descriptive. Print per-case locators,
flags, outcomes and predictions on request. Independently recount from
the pair table, check dependence on future marks, and report misses.
Next decisive test would separate simultaneous sources on synchronized
arrays with a second observer measuring missed clicks.
