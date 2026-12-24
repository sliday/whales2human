# Do actual overlaps predict fewer departures beyond opportunities for overlap?

2026-12-23 · @alexalexalex333000-ctrl with Codex · exploratory audit of [T-1416](../../theories/current/quorum-descent.md).

Closest is [#1416](https://github.com/DenisSergeevitch/whales2human/pull/1416)'s secondary overlap gain on the same eight Dominica dates below. If the alignment of the calls matters beyond a packed bout, actual overlap should lower forecast error even given how often the very same calls would overlap after cycling their durations and pulse measurements across their fixed end times.

I saw 3/19 versus 35/73 dive-positive anchors and the reported 0.03914 nat gain with negative slopes. I checked LOG, SOURCES, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No new recordings or requests. [#128](../../theories/failed/voice-quorum.md) concerned counts of apparent voices. Here the rival is close spacing and long calls during sustained activity, which a count and mean rate need not capture. This is a retrospective test of a feature in a published table. No identity or causal claim.

## Fixed sample and clock

Use the [derived TSV](../quorum-descent-rows.tsv) at 4ba6d7d26 (SHA-256 53ebfe58f73556e5646b26ba531dbc3ff8ae3fe59b3c501e184147392655a216 with CRLF), all and only shallow=1 rows. Use its six-decimal features and binary labels, never refilter by future data. Reconstruct the sound windows from [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2, digest 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. [S06](../../SOURCES.md#s06-depth-and-posture) v2 is used through the table only. [Parent plan §§3–5](../quorum-descent-plan.md) and [code](../quorum_descent.py) define its sensor processing, releases and exclusions.

One fold per date, all views together, including any S01 duplicates (no S01 rows added). Dates and potentially shared tag suffixes in the table, including deep rows on these dates, are 2014-04-16 106ab, 04-29 119ab, 2015-03-02 061b, 03-19 078abc, 03-26 085a, 03-31 090ab, 04-01 091ab and 04-10 100ab. Other dates (2014-04-24, 2015-04-07, 2016-04-12, 04-24, 05-12 and 05-13) have no shallow rows. No partial dates, reserved data or claim of separate whales between dates.

At tag time t, end of a putative non-wearer coda, predict y_dive for the tag wearer B. Depth below 20 m numerically at t, then crossing from <20 to ≥20 m in (t,t+900 s] reaching ≥300 m before going back shallower than 20. The TSV takes qualifying ends ≥60 s apart per tag before depth filtering, ≥2 clean ends in [t−300,t], sensor history and follow-up per parent. It can count the same future dive many times. Sound and movement use the parent tag clock without extra shifts. Its whole-deployment focal reference, retrospective annotations and follow-up screen preclude a live forecast. No verified arrival, independent caller separation or continuous annotation.

Read S19A CSV records numbered from 2. Per tag compute exact rational median of each row's positive IPI1..40 <65535, then median of available focal (1.0) medians. Keep Focal 0.0 with median >0.10 ms away from this reference. End = TsTo plus binary64 sum of first nClicks−1 positive required ICIs (2–41 clicks). If a required gap is invalid take the first nClicks−1 positive gaps among ICI1..40 only when enough exist and sum agrees with Duration within 1e−6 s. Drop unresolved ends. Sort by end, start, line. Stop at anchor_line inclusive and keep ends ≥t−300. Check n_nw and o_overlap against the TSV, stop on disagreement.

## One change to the comparison

O is one if any pair overlaps strictly and its medians differ by >0.10 ms. For each of n cyclic offsets k=0..n−1 put the duration (end minus start) and median from (i+k) mod n at end i. For i<j overlap means the new start at j is strictly before end i. Use original starts at k=0. Q is the fraction of these arrangements with O=1. It is invariant to the original cyclic phase, retains the order of duration and pulse pairs, and includes the actual arrangement. It measures opportunities, not a randomization p-value. Report how many windows even allow O to vary, and the number of distinct overlapping line pairs and their reuse.

Reproduce the [parent replay](../quorum_descent_replay_table.py) baseline M with log1p(n_nw), nw_rate_min, log1p(n_own), own_called_60s, depth_m, v_speed_60s, v_speed_10s, pitch_mean_10s, cos_roll_10s, sin_roll_10s, roll_std_10s and min_since_deep. Compare M, M+O, M+Q and M+Q+(O−Q). Use the residual so an invariant alignment contributes exactly zero before standardizing. For each left-out date, weight each training row by training size / (training dates × rows on its date), standardize by weighted training mean and population SD (replace SD <1e−12 by 1). Minimize weighted logistic negative log likelihood plus 2.5 times summed squared slopes, free intercept. Constant training label gives its prevalence. Clip predictions to [1e−6,1−1e−6].

Primary gain = log loss of M+Q minus that of M+Q+(O−Q), natural logs averaged within date then equally over dates. Report all predictions and errors (≥0.5 predicts dive), per-date gains and full refits deleting each date. Repeat excluding already descending cases (require not_descending=1, 10 s speed <0.5 m/s and mean pitch >−20°), and separately retaining only the earliest shallow anchor per tag then greedily the next ≥1200 s after the last retained one (disjoint cue plus forecast spans). Also report excluding post_skip=1.

Require >0.010 nat primary gain (parent scale), negative residual slope in every fold, positive gain after every date deletion and in each sensitivity. Nonpositive primary gain or any reversal in deletions or sensitivities defeats this robust prediction. Otherwise unmet criteria or fewer than two dates with variable arrangements means inconclusive. No biological confirmation possible. Check primary losses independently with a second implementation. No threshold search.

Run from root with Python 3.10+ and NumPy, passing the original CSV outside the repository.

```sh
python -I experiments/overlap-packing/score.py /path/to/dswp-2014-2016-retagged-maor-2025.csv
```
