# T-1704 follow-up · Sam and TBB on 1 April 2015

2026-12-22 · @Dmitlaw with OpenAI Codex · exploratory · before the new score

[The original comparison](plan.md) read the S19A file but excluded both
091 recordings from every score. [T-297](../../theories/current/pair-range.md)
and [T-747](../../theories/current/pair-voice.md) found 48 calls with opposite
credits on this pair and 43 whose pulse spacing favored the attributed
wearer. On these same recordings, does moving toward a **specific other
tagged whale** outperform an equal move toward the focal whale's own
earlier rhythm when both tags support every assignment?

I have seen the previous scores, these published checks, tag metadata and
the input audit. No new forecast or error for 091 inspected. Both recordings
are new to the scored series. This date is spent (F04), may continue
31 March and includes TBB from other dates. Keep all views, including
S01, S06 and S19A, with 31 March. No training, reservation, independent
encounter claim or change to the original panels. A variation in which
the analysis demands clearer attribution is a sensitivity test.

## Original comparison

Use only the 2015-04-01 S19A rows of sw091a (TBB, 5759) and sw091b
(Sam, 5726). Check focal IDN against the deployment and
[S-T18 Table 1](../../SOURCES.md#s-t18-tag-wearers). Report discrepancies
and omit mismatched credits from the paired score. Use each wearer as
B on its own tag. Give results separately, a first as the single-view
convention in the original plan. Never count the second view of a target
as a new forecast. Both directions form just one date.

Use the [original scorer](https://github.com/Dmitlaw/whales2human/blob/dd8c49623e85a84835e8f5580ebd8f53680c9e9f/experiments/coda-midpoint/score.py)
and every timing, grouping, tie, incompleteness, follow-up, collision and
double-credit rule in [the plan including its input notes](plan.md).
Specifically, at X's first mark in an exact tag and REC, Q then P are
the last two earlier B starts within 30 s, each with five marks strictly
before X. Take the last nonfocal A start strictly between P and X,
its fifth mark at least 100 ms before X. Use no other marks of X to
issue the forecasts. Score X's third position as a percentage of the
first-to-fifth span if five marks arrive within 2 s. Compare absolute
errors for P, (3P + Q)/4 and (3P + A)/4 on identical starts. Expect
A to save at least 0.25 points against **each**, or miss that target.
Retain all original screens, same-run shifts (1,999, seed 817) and the
best constant weight bound for each nonempty direction. One date cannot
meet the four-date floor even if it supplies 30 starts. No new verdict
about a listener is possible here.

## Paired check, fixed before scoring

This is a retrospective restriction after all original decisions. Never
filter the stream before choosing Q, P, A or X. Verify
[pinned files](../pair-range.sha256) for S01 dialogues, S19A and both
S06 091 pressure files. Use the same single-tag forecasts and targets.

1. Reconstruct [T-297](../pair_range.py) for 091 on S01. Pair equal counts
   of at least three, positive gaps and every gap differing by less than
   2 ms. Use the unique most frequent integer second of b minus a start
   (nearest even, at least five). Retain matches within 1.5 s inclusive.
   Remove multiply linked rows, both or neither Whale 1, then any other
   marked time within 2 ms on either tag (T-297 excludes exact shared
   times from its competitor search, so also check those explicitly).
   [S19A join](../pair_voice.py) by REC, start rounded to a millisecond
   and count, unique with all gaps agreeing to 0.1 ms inclusive. Require
   S01 Whale 1 iff S19A Focal 1 on each view. No duplicated row link.
2. Keep only quartets with all four linked and the credited IDN on
   the focal view of each. On both tags require all first-five times
   inside the interval from first to last depth over 20 m (p index
   divided by fs, zero origin), following [T-1487](../../theories/current/deaf-surface.md).
   Also exclude the first 5,865 s of 091b per
   [T-877](../../theories/current/depth-credit.md). These are attachment
   proxies. Check different recordings separately on their own clocks.
3. For each quartet compare each b−a onset lag with the median among
   other directed T-297 links outside all four, requiring at least five
   reference links. Require all four within 20 ms of this median and the
   Q, P, A, X start order and 100 ms A5 to X1 lead on both recorders.
   Twenty ms is one fifth of the lead, a clock consistency check. Report
   lag range by 120 s bout (break when consecutive directed starts on a
   are over 120 s apart), and mean absolute errors if every share is
   remeasured on the opposite recorder. No alignment fitted to the tested
   quartet enters the prediction. Report how many candidates would
   survive an extra 20 ms of lead on both clocks.
4. Check [T-747](../pair-voice-plan.md) pulse spacing. Use the median
   finite positive non-65535 values of IPI1 through IPIn (up to 40)
   per S19A series with at least three valid. Each signature is the
   median over S01 Whale 1 rows joined to S19A with no candidate on the
   other tag at any offset. Require ten such series per tag and a
   difference of at least 0.10 ms. For each of the four links the mean
   of the two IPI medians must lie strictly closer to the attributed
   signature. Report the stage before this filter too. A similar-sized
   third whale or an echo cannot be excluded. Pulse spacing and role
   labels may share information.
5. The strict comparison also requires P5 strictly before A1 on both
   recorders, as proposed after the first result. Report all losses at
   each stage, wins and misses, bout influence, individual locators and
   the same controls where possible. If no quartet survives, report
   the empty sample and preceding stages without relaxing the rule.
   Check the scored series independently by enumerating consecutive
   focal triples and recomputing the shares from the final two gaps.
   No physical arrival or causal claim follows from these tag clocks.

Run `python3 -I experiments/coda-midpoint/pair.py "$D"` with Python
3.12, xlrd 2.0.2 and SciPy 1.16.3. Use the four paths above under
`$D`, outside the checkout. The source recordings are represented by
their annotations and pressure traces. No raw tag audio is assumed.

## After scoring · dependence check, 22 December

The first run gave 11 and 12 screened starts. Three each survived in
the second bout. TBB saved 0.283 against own history on her tag but
0.236 when remeasured on Sam's. Sam lost 0.368 on her tag. Those
differences are small relative to several of the individual errors.
The following diagnostics are post hoc. Keep the forecast and gates
unchanged.

Count distinct physical series by the a-side row across directions.
Check whether the same series serve as both targets and cues. For
each direction remove one forecast at a time and report the full range
of savings against own history. Enumerate the three possible cyclic
positions of A within each single run to interpret the simulated
tails. Check that Q as well as P finished five before A on both
views. For the strict cases independently search the opposite S19A
stream for a unique onset within 20 ms of the other-link median and
all gaps within 2 ms. Recompute the errors directly there. This is a
check of the retained links, with no second search for cases.

## Source check after the dependence calculation

The six starts use ten distinct two-tag series. The earlier Gero
[workbook](../../SOURCES.md#s81a-april-annotations) lists 119 and
128 views by tag, as in S19A. As a provenance check compare all
091 rows by codaNUM2018, including both views of each of the ten.
Check tag, REC, credited focal role and IDN, count, and TsTo and
the first four available gaps on the scoring grid. Compare pulse
spacings through click five to 0.0001 ms. Report discrepancies and
check whether the strict series depend on them. This is a comparison
of related releases with no change to the forecast.
