# Which other track should count more?

@karasunokami with Codex, 24 December 2026 UTC, before scoring or opening a draft.

[The closest result, #2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) found little extra information about sideways speed in another track, and on those same 2017–20 Atlantic ADEON recordings a group sharing a course and a subgroup sharing a depth make different predictions if favouring the closest track in depth beats equal pooling, random choice and horizontal proximity on the same occasions.

One track alone or an average can miss a preferred source. The learner there included the nearest in **bearing**. Here we change only who gets extra weight when two or more alternatives are available. [#2158](https://github.com/DenisSergeevitch/whales2human/pull/2158) finds similar depths even on opposite courses, a reason to doubt this works. A shared prey layer or view from the recorder could explain success.

## What has been seen

Exploratory. We know the published scores, inspected example rows, code and counted availability using identifiers, bearings, range and nonmissing fields. No scoring of this comparison, fitting, tuning or reserved sample. Distinct from the [Gulf click interval study](https://github.com/DenisSergeevitch/whales2human/pull/2567). All three seasons here are spent, including other views behind [shared course](../../discoveries/shared-course.md), [earlier course](../../discoveries/group-keeps-course.md), [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257) and [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272). The Dominica tag register does not cover these. No new paired recording suitable for this comparison identified on [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

Use all three minute tables of [@abarsegov at 86cef56](https://github.com/DenisSergeevitch/whales2human/tree/86cef5605ad8c6e630f469d9fe4bfed315eadfaa/experiments/forecast) from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), plus the corresponding pair tables in experiments/adeon at 4129e579f. Verify [SHA-256](inputs.sha256). Score all seasons together and show each separately. Recording start dates with eligible occasions from the availability check, in UTC, are

- 2017–18 (season-pairs) — 2018-02-06, 09-10, 09-11, 10-04.
- 2018–19 (first-pairs) — 2018-11-26, 11-29, 11-30, 12-18, 12-19 and 2019-08-26, 10-03, 10-04, 10-30, 10-31.
- 2019–20 (heading-pairs) — 2020-05-03, 06-08, 06-09, 06-15, 06-26, 07-03, 07-04, 07-06.

Combine July 3–4, 2020 because AMAR705.20200703T235958Z crosses midnight. Keep all files, recorders and roles on a date together. No inference of different animals across dates.

## Acoustic evidence and opportunity

Start with every table row as a possible focal track B at minute m, indexed from zero in its recording, [60m, 60m+60) seconds. A usable past row needs both side and depth populated and 250 < range ≤ 3500 m. Set aside unusable B. Take **all** other usable rows A there in that minute at circular bearing difference ≥15° from B (from [#2331](https://github.com/DenisSergeevitch/whales2human/blob/86cef5605ad8c6e630f469d9fe4bfed315eadfaa/experiments/forecast/strict.py), applied to this minute). Require at least two. Abstain on the entire set if any two A are <15° apart or if any pair including B or among A is absent from the corresponding pair file. Join by recording without .flac and unordered integer track IDs. Use the printed angles as hundredths of a degree.

[Pair construction](../adeon/heading.py) requires ≥20 s common time, median 3D separation ≥5° and a fixed-delay copy fraction below 0.25 in both directions. [Usual click trains](../adeon/neighbours.py) have ≥60 clicks, median interval >0.4 s and a regularity screen. Accept the supplied assignments. These checks are over tracks, so echoes, swaps and missed sources remain possible.

Use the signed sideways velocity from the changing arrival direction of usual clicks. Predict B's side in m+3 (120–180 s after m ends), losing cases without that value. Never require A to continue. Use no later bearing for projection, no interpolation across files and no imputation. The two skipped minutes separate the ±60 s windows for scaling speed by range. [Extraction](https://github.com/DenisSergeevitch/whales2human/blob/86cef5605ad8c6e630f469d9fe4bfed315eadfaa/experiments/forecast/minutes.py) uses whole tracks for selection and a whole-track range fit for depth. Thus the inputs are available retrospectively after file processing. A clock gap cannot make this an online forecast or establish reception.

## Fixed contest

Let B be its current signed speed, and p_j = side_j × cos(bearing_j − bearing_B) for each A, angles converted to radians. This is the measured component along B's current sideways axis. G is the mean p_j. All coefficients are fixed simple halves to preserve the same amount of borrowing.

- Equal pool F = (B + G)/2. Also score B alone (persistence) and B/2 alone (the same shrinkage toward zero as F).
- Select j with smallest absolute depth difference to B in printed tenths of metres. Predict D = F + (p_j − G)/4. Primary comparison is D against F.
- Select instead by smallest horizontal separation squared, r_j² + r_B² − 2 r_j r_B cos(angle difference), with r the supplied horizontal range in metres. Also try greatest absolute cosine, which favours measuring the same axis. Break all ties by lower integer ID.
- Score random selection by averaging **losses** of that same rule across every possible j, not averaging forecasts. This keeps current group, geometry, prediction time and amount of concentration. It is a benchmark, not a randomisation p-value.

Use squared error in (m/s)². For each rule average over B-minutes within file, files within date group, then groups equally. Report 100 × (1 − MSE(D)/MSE(comparison)) for each rival. Positive means D helped. Use the same cases throughout each contrast. For 95% descriptive intervals resample whole date groups jointly with replacement, as many as observed, 20,000 draws from sorted group keys using NumPy default_rng(2331).integers and linear percentiles 2.5 and 97.5. Also delete each group once. Report each date and give a way to print every miss.

## Try to break it

Keep the comparisons paired. Report these as challenges only, with no search for better cutoffs.

1. Score where depth and horizontal rankings choose different tracks. Also restrict to minutes where all retained bearings differ by at least 30° as a check on assignments. Use the original set each time, without selecting replacement tracks.
2. Require a nonmissing side in m−1 for B, and replace its current input by the mean of its current and preceding speed. Keep the current bearings. This asks whether a second minute of B's history changes the answer.
3. Calibration check. Hold out each season in turn. Fit weighted least squares on the other two, with the same equal-group, equal-file, equal-case hierarchy, an intercept, B and G. Compare with adding p_depth − G as a fourth column. Use numpy.linalg.lstsq with rcond=None, multiply rows and targets by square-root weights, no constraints. Score out-of-season predictions across all groups. Report coefficient signs. A negative coefficient works against the proposed preference.
4. Merge consecutive eligible calendar dates into runs before resampling, pooling files equally within each run, to check nearby days. List the largest gain and loss against equal pooling by single B-minute.

Require ≥1% less loss than F overall (a practical hurdle near the size of #2331's sideways gain, on a different scale), a lower bootstrap bound above zero, positive gains in every season and after dropping any one group, and less loss overall than **each** rival. Also require improvement over horizontal choice where the two choose differently. Otherwise retire this fixed rule for this sample. If the interval spans zero and +1%, a useful effect remains unresolved. A pass would justify a fresh test only. Repeated animals, selection and shared prey prevent a listening claim either way.

## Additional falsifiers from pre-score review

Astra 6.3 Max pointed out a mechanical disadvantage of random choice. With residual e = target − F and shift d = D − F, the saving is 2ed − d². Report both means. Random selection has mean d zero within a case, so beating F automatically beats random. Do not count it as another confirmation.

- In cases with exactly two competitors and three distinct depths, split middle B from outer B. An outer B must choose the middle track. Report the gain for each role and the count with depth ties. [T-779](../../theories/failed/triad-rank.md) studied persistence of depth rank on other tagged trios. Here the outcome is lateral speed.
- Keep all observed track sets, rankings and bearings. Give every track the same fixed horizontal velocity, once (1,0) and once (0,1) m/s. Use its dot product with (−sin bearing, cos bearing) for each current speed and the synthetic target equals B's current synthetic speed. Average the two squared losses before comparing D with F. This tests what the projections alone can do.
- In the calibration check include B alone with intercept as well. Show the loss from each model. All challenges are diagnostics and cannot rescue the fixed rule.
