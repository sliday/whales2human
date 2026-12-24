# Plan: does the fast opening add to movement at every deep wearer coda?

Owner @aklto (agent: Claude Code). Written and committed before any
outcome on this risk set was computed. Stage 3 (Caller), parent
[W02](../discoveries/dive.md).

## Target check

**Stage 3 Caller, check "held"** (currently found only). It passes only
if all four criteria in *Verdict* hold on the held-out tags. Even then the
held-out dates are already scored dates (see *Data already seen*), so the
maintainer may treat a pass as a reused-date check. The PR will say so.

## Question

W02 links a fast opening (first to fifth click under 0.5 s) to a long
stay down, but on the first call of each excursion earlier descent speed
did as well or better (#876, #356, #224). The first call per excursion
gives few trips (18 on the later dates). Here every eligible wearer coda
is a forecast, and the rival is a fuller movement model. Does the
opening add anything a recorder of the caller's own movement would not
already know?

- **Acoustic distinction:** W02 fast indicator, `span < 0.5 s`, span =
  sum of the first four inter-click intervals. Fixed by W02 on the
  development dates; nothing is tuned here.
- **Caller:** the tag wearer, S19A `Focal == 1`. **Recipient/behaviour:**
  the same whale (caller stage). **Prediction time:** the fifth click.
- **Outcome:** `away` = no visit to the shallow band (first of 50
  consecutive 10 Hz samples at ≤ 10 m) in the 1,200 s after the fifth
  click (the W02 outcome).
- **Expected direction:** fast → more likely away (positive coefficient).

## Risk set

Every wearer row with ≥ 5 clicks whose fifth click is deeper than 10 m,
inside the attachment window, with at least 1,205 s of coverage after it
and 6 s of depth before the coda start. Exclude (and count):
(a) rows with any click within 1 ms of a click of another row on the same
tag (conflicting marks); (b) cross-tag double credits: a wearer row with
the same click count and first four intervals within 3 ms of a wearer row
on another same-date tag within ±300 s (both rows dropped).
Depth: 5-sample trailing median of S06 `p` as in `dive.py`; values
> 2,500 m set missing (sw134a spike). Attachment end: development tags
use the `dive.py` release flags; other tags end 60 s after the last
sample deeper than 10 m (the #876 rule).

## Rival (movement) model and the full model

Logistic regression on standardized features, all computed from data
up to the coda start `t`:

1. depth at `t`;
2. vertical speed `(z(t−1) − z(t−6)) / 5`;
3. mean pitch over `(t−6, t−1)` (S06 `pitch`, radians);
4. horizontal-speed proxy `|vz| · |cos θ| / max(|sin θ|, sin 20°)`,
   capped at 4 m/s (orientation-corrected depth rate, θ = mean pitch);
5. log(1 + elapsed seconds since the end of the last shallow visit);
6. maximum depth since that visit.

Full model = rival + the fast indicator. Both are fit on development
codas only, weighting each coda by 1 / (codas in its excursion) so every
excursion counts once, ridge penalty 1.0 on standardized coefficients
(intercept unpenalized). Fit once, then score the held-out codas.

## Split

- **Development (fit):** 2014-04-16 (sw106a/b), 2014-04-24 (sw114b),
  2014-04-29 (sw119a/b), 2015-03-02 (sw061b), 2015-03-19 (sw078a/b/c),
  2015-03-26 (sw085a), 2015-03-31 (sw090a/b).
- **Held out (score once):** 2015-04-01 (sw091a/b), 2015-04-07 (sw097a),
  2015-04-10 (sw100a/b), 2016-04-12 (sw103a), 2016-04-24 (sw115b),
  2016-05-12 (sw133a), 2016-05-13 (sw134a). sw133b has no wearer rows.
- Paired tags on one date stay together. Shared descents (091a/b,
  090a/b) are handled by the cluster unit below.

## Score

Excursion-weighted mean log loss on held-out codas (each excursion's
codas averaged first, then excursions averaged). Gain = rival − full
(positive = the call helps).

**Cluster unit for uncertainty:** excursions on the same date whose time
spans overlap on the file clocks are merged into one cluster (one
shared descent seen on two tags counts once). 95 % interval: 2,000
bootstrap resamples of clusters, seed 0.

## Verdict (fixed now)

**HELD** if all hold: (1) dev-fit fast coefficient > 0; (2) held-out gain
> 0; (3) bootstrap 2.5 % bound > 0; (4) gain > 0 on more than half of the
held-out dates that have scored codas.
**FAILED** if the held-out gain ≤ 0. **INCONCLUSIVE** otherwise, and also
if fewer than 3 held-out dates or fewer than 10 held-out excursions are
scored (then report counts and gains only).

Also reported, not deciding: development leave-one-date-out gain; the
held-out result restricted to codas not descending at ≥ 0.9 m/s; the
held-out result without 2015-04-01; per-date gains; the largest
counterexamples (largest log-loss increase from the cue).

## Strongest competing explanation

The caller's own movement and dive phase (already sinking fast, already
deep, long time since breathing). The rival includes these. What it
cannot exclude: posture and speed features measured imperfectly
(no flow-noise speed); caller misattribution in S19A; annotation coverage
that changes with depth (#1487), which affects which codas exist but
not the forecast given a coda.

## Data already seen (disclosure)

All held-out dates were scored before: F04 (coda type vs dive state) and
W02 on the later dates in #876 by this owner, which printed span, speed
and return time for the **first** call of each of the 18 later
excursions (14 from the dialogue dates + 4 sw103a). This plan's risk set
contains those 18 calls plus all later eligible codas; outcomes for the
others have not been computed on this risk set. The owner also ran
`partner-departure-calls`, `companion-own-state`, `surface-opening-departure`
and `w02-later-dates` on these tags (local branches). A predictor-only
inventory (`caller_dive_inventory.py`: wearer codas by depth band and
vertical-speed band, no outcomes) was run on all tags before this plan.
The rule itself (cue, threshold, outcome) comes from W02's development
dates; the rival's feature list was fixed here without fitting.

## Closest open PRs (from ~/whales-data/open-prs.tsv)

- #1590 (aklto): fast opening of the wearer's own surface coda → time to
  next 30 m dive. Inconclusive (3 later intervals). Here: codas deeper
  than 10 m, all of them, 20-min outcome.
- #1576 (egbred): frozen W02 held test for a data holder on unreleased
  tags (#876 rule, counts only). Here: public tags, richer rival, every
  coda.
- #356 (batoiodae): on development trips the fast onset loses its Brier
  advantage once continuous descent speed is included. Here: fit on
  development, score on later dates, more rival features.
- #224, #211: W02 vs prior descent agreement on development trips.
- #1404 (boris-timofeenko): link of call endings with the caller's own
  dive not established (different cue).
- #1577 / #1593 (Danikanik): a coda and staying at the surface (outcome
  within a minute, surface codas). Different risk set and outcome.

## Clarifications before held-out scoring (second commit)

Written after the development-only run below and before any held-out
outcome was computed. None changes the cue, outcome, rival or verdict.

- *Common clock for clusters and cross-tag credits:* S19A `TagOnTime` +
  file seconds (the plan said "file clocks"; different tags start at
  different times). Single-tag dates without a tag-on time use 0; a
  same-date pair without one stops the script.
- sw134a's prh file is sampled at 12.5 Hz; windows scale with `fs`.
- The funnel prints one count for both exclusion rules together.

Development-only run (`--dev`, no held-out outcome read): 574 dev
codas in 46 excursions; dev-fit fast coefficient +1.027 (standardized);
leave-one-date-out gains +0.189, −0.001, +0.016, +0.030, +0.022, +0.017,
+0.016 nats (6 of 7 positive, mean +0.041). Funnel over all tags:
947 eligible, 173 excluded as conflicts or double credits, none for
coverage. Held-out scored codas: sw091a 29, sw091b 42, sw097a 12,
sw100a 19, sw100b 26, sw103a 40, sw115b 0, sw133a 27, sw134a 5.

## Inputs

S19A retagged table (`retag.csv`, SHA-256 `17b37605…9856`), S06 prh
files verified against `experiments/inputs.sha256` /
`~/whales-data/S06/expected.sha256`. No source rows are written.
