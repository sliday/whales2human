# Can another choice of tags settle the chorus test?

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory
[T01](../theories/current/dive-intention.md) coverage check of
[@gulldan's #474](https://github.com/DenisSergeevitch/whales2human/pull/474)
at `35b83999`. We read its plan, code and result, including 6/15
versus 19/70, 5/7 versus 16/35 shallow, the sw090b short follow-up,
five deep sw133b cases and the missing all-tags comparison. We know
[F04](../theories/failed/dive-state.md), [W02](../discoveries/dive.md)
and the [clock disagreement](../theories/failed/recipient-pace.md#may-12-clock-check).
We used these dates before and inspected tag, date and focal counts.
We have not scored the alternatives. No fitting or new holdout.

**Prediction.** No choice of one recording per date can meet both
coverage minima in #474: ≥20 all-`1+1+3` bouts overall and ≥5 dates
with both kinds of shallow bout. One feasible selection defeats this
prediction. The rival is that the shortfall is specific to the chosen
wearers. Missing files that could affect the answer or failure to
recover the primary counts make this check inconclusive. Keep the
original decision regardless of the result.

1. Use all 3,933 [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment)
   rows and [Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture)
   pressure and sampling rates. Check manifests. `sw114a` has one
   row, too few for any bout, and no local pressure file. Count every
   exclusion. Group by normalized date, never mix tags within a bout.
   The tagged whale supplies the outcome; any role can contribute
   calls. Count bouts with **all** focal flags explicitly zero as an
   attribution check. Missing or disputed labels cannot prove absence
   of the wearer, caller identity or hearing.
2. Use #474's start gaps ≤60 s, ≥3 codas and exact `guy_coda_type`
   labels. Empty types count against unanimity. At the latest end
   (`TsTo + Duration`), ask whether a new downward 20 m crossing
   occurs in (0,900] s and reaches 300 m before rising above 20 m.
   Use the trailing five-sample median, first sample replaced, same
   release cuts and file clock. Keep early observed successes. Drop
   incomplete negatives and invalid endpoints. Repeat the counts
   requiring the entire 900 s record. Shallow means <20 m at decision.
3. Recover the 14 primary tags (seven development, most rows per
   remaining day, alphabetical tie break). Show the requested pooled
   all-tag sensitivity as a count of **views**. Exhaust every choice
   of one of the 22 tags per date, including unproductive tags. Report
   both coverage counts jointly and the range of dive-rate differences
   (unanimous minus other) overall and shallow. Give per-tag counts,
   each primary date omission and the envelope without 2016-05-12.
   No selection for best effect, no promotion of alternative samples.
4. The surface cycle could repeatedly label the same descent. Identify
   each positive by tag and first qualifying crossing sample. Count
   unique crossings, groups shared across labels and distinct dates.
   Also bound non-overlapping 900 s windows among unanimous bouts
   by earliest finish first. Report concrete repeated outcomes if any.
   Cross-tag agreement cannot identify independent dives.
5. A final coda is only known retrospectively. As an annotation check,
   wait until the later of the last end and 60 s after the last start.
   Keep the original deadline and show how many positive cases would
   already have begun. After drafting this plan, before any scoring,
   we also read the [closure review](https://github.com/DenisSergeevitch/whales2human/pull/474#discussion_r4997910206)
   and comments on date clustering and prior state. As a sensitivity
   repeat the coverage check at closure with the full 900 s horizon
   restarted, reselecting eligibility and shallow status. Treat any
   start exactly 60 s later as part of the bout.
   This assumes timely labels and cannot show that
   the recording was silent. Check results by a second implementation.
   This audit tests the supply of observations, not the preprint's
   exchange definition or a listener response beyond prior movement.

Replay target: `python3 -I experiments/chorus_views.py "$S19A" "$D/S06"`
with NumPy and SciPy. Inputs stay external.
