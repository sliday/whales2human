# T02 · Does breaking a personal onset cycle carry information?

2026-12-22 · @Nafarion with OpenAI Codex · exploratory, before scoring.
[#1748](https://github.com/DenisSergeevitch/whales2human/pull/1748)
concerned pace inside a coda and [#1749](https://github.com/DenisSergeevitch/whales2human/pull/1749)
forecast the other role. [#1735](https://github.com/DenisSergeevitch/whales2human/pull/1735)
studies alternating gaps. Here the clock runs between consecutive starts
of the **same wearer**, even with intervening marks. Test its surprises,
transfer across dates and possible correction after a second role starts.
Local activity, type composition and annotation boundaries could explain all three.

## Common screens

Reuse all S19A views on [registered days](../../tools/encounters.csv)
dm106,114,119,061,078,085,090,091,097,100,103,115,133,134. Join S06
context by header-inclusive row and tag as [#1572](../../theories/current/caller-depth.md).
Restore sw061b00 by unique sw061b S01 REC characters 7–9 within .0001 s
of TsTo as [#1727](https://github.com/DenisSergeevitch/whales2human/pull/1727).
Order all Whale 1 marks per tag by TsTo then row. Require Focal starts
with 1, motion ok, dual_credit 0, depth present, four-digit IDN except
0000/9999, single alphabetic Unit, guy_coda_type present without NOISE,
3–41 clicks, first n−1 ICI positive. Sum those gaps for duration.
Never bridge a rejected wearer mark. Keep adjacent pairs within one
restored REC and ID with positive end-to-onset gap. Other labels do not
break runs. Use tag times as written. No limit on time gap. Per-day
means then equal dates. In fits exclude test date and calendar neighbors.
No new data, replication or inference of animal identity from role 2.

Screens from #1749. For this study impose an additional upper bound of
15 s inclusive on each wearer onset period used. These are all previously
examined dates, including other tags and overlaps. No reserved dates.
Depth is the S06 context median over five 10 Hz samples ending at onset.
Use all raw marks in the same restored REC and tag for coverage and role 2.

## 1 · Surprise

At the end of D in four consecutive qualifying wearer starts A B C D,
compare the log period CD with the average log period of AB, BC.
Predict more changes of guy_coda_type at the next qualifying adjacent
wearer E with larger absolute difference. Secondary binary outcomes:
no mark of any role starting in (end D, end D + 8 s] given a mark
strictly after that window in this block (no E requirement), and
absolute depth change D to E >=5 m (same eligibility as type).
No inference of silence. Type and depth conditional on an observed E.

Baseline in order: three log periods, D duration, click count, whether
type changed C to D, depth D, absolute C to D depth change divided by CD,
count of role 2 starts in (C onset, D end]. Signed surprise is already
linear here. Add absolute surprise alone. Predict positive coefficient.

## 2 · Personal interval

For every qualifying pair, group log period by start type, wearer IDN
and date. Use cells with at least three pairs. Predict cell median by
median of all other-ID cell medians of this type in training vs median
of same-ID cell medians of this type in training. Require both.
Compare absolute errors, equal cells within date. Need improvement on
at least three IDs and five dates. IDN may alias tag, unit and setting.

## 3 · Cycle correction

At D onset +2 s for type-eligible windows above with D duration <=2
and DE >2, forecast log DE. Same baseline as 1, also absolute surprise,
and count of role 2 starts in (D end, landmark]. Add two features:
indicator of any role 2 start in (D onset, landmark] and last such
start delay divided by exp(mean of three log periods), zero if absent.
Expect later relative starts to predict later returns. This is a conditional
forecast of the tag wearer given the anonymous second role, with no
proof of audibility, perception or a specific partner. No future E data
as predictors. Squared log error. Compare also to mean of three logs.

## Scoring

Leave one date out, removing +/-1 calendar day from training. For 1 and
3 use linear ridge on train centered, population SD scaled features (SD
below 1e-10 becomes 1), unpenalized intercept. Minimize sum of training
date mean squared errors plus .5 times squared slope norm. Clip binary
predictions to [0,1] for Brier loss. Also compare training date-balanced
mean. Control: cyclically move added feature vectors forward one eligible
row in each date (tag, time, row order) in both train and test. Diagnostic
only. Require >=5 test dates, lower date-mean loss than every comparator,
wins over baseline on a majority of dates, positive last slope on majority
of folds and gain surviving deletion of any single test date (fixed fits).
For 2 use same date win and deletion rules vs group only plus ID gate.
Show min/max deletion gains, individual errors and drop largest date.
Check 1 and 3 on nonoverlapping wearer windows greedily earliest first
within tag, fixed fits. Overlapping windows and reused animals preclude
independent event tests. No promotion without independent data.

2026-12-22 implementation detail before scores. The 15 s upper bound
supersedes the inherited unrestricted gap rule. Use raw Whale=2 marks.
For disjoint checks reserve A through E (A through D for gaps).
Count ID wins by mean paired cell error difference within ID.

2026-12-22 post-score sensitivity. After seeing the 12/22 cells from
5151 and two of four ID gains, delete each ID in turn from both reference
and evaluation and rebuild all eligible comparisons. Same scoring.
Also report equal-ID means of original cell gains. No new success rule.

2026-12-22 post-score diagnostic. The return comparator already counted
post-end starts. To isolate any second-role contribution since D began,
replace its last two count features (C start through D end and D end
through landmark, keeping surprise) by the count in (C start,D start].
Compare this base to adding presence alone and adding both original
cues on the same 630 rows. Same ridge, split and date score. Secondary only.
