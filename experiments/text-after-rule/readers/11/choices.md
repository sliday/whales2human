# Choices · packet 11 (acoustic surprise and the next recorded start)

Written before any count the plan asks for. Looked at so far: column names, tags, dates,
wearer names (IDN), REC labels, row counts per tag and role, click-count range, rows with zero gaps,
rows sharing a start time. **(!)** = I expect it to move a count or a score.

## Data

1. **Source file.** "S19A retagged data, one tag/date". The four CSVs in `data/S19A` are identical (same checksum); `retag.csv` is used. Tag "106a" = `sw106a` and so on.
2. **Rows with a zero gap** ("Report source row misses"). 14 rows have a zero or absent gap among the first nClicks-1. "Source row misses" is not defined: (a) rows with broken gaps, (b) rows of S19A not found in S01. I take (a) for the primary count. Clicks are rebuilt from the positive gaps in column order, at most nClicks-1 of them (their sum equals `Duration` in most of these rows). The start stays valid. No row is dropped as a whole.
3. **Roles.** "A is a local non-focal role, B the wearer": A = one `Whale` label with `Focal` = 0, B = `Focal` = 1.
4. **REC (!).** "Within REC only". The label is taken literally. `sw061b00` is a cut-off label that covers 838 rows of several recordings, so history and next starts run across all of them. Splitting it by S01 labels would be a second reading; the plan does not mention it.
5. **Same wearer.** Compared by `IDN` of the focal rows. FORK: 078a and 085a are omitted together. JOCASTA: 114b is omitted from training when 133a is scored. 103a is 'UNID' (9999), so it matches nobody.

## Who qualifies

6. **"Two opening gaps each 15-600 ms"**: first two gaps, both limits included. A needs >= 3 clicks (all rows have them).
7. **"another row's click within 2 ms of A's first three visible by click three"**: any click of any other row in the REC (either role), at a time <= A's third click, within 2 ms (included) of any of A's first three clicks.
8. **"earlier near-copies of both gaps within 2 ms starting within 1 s"**: any other row in the REC (any role) that starts before A by at most 1 s, both of its first two gaps within 2 ms of A's, and its third click no later than A's third click (otherwise not yet visible).
9. **"earlier clean triple" (!)**: an opening of the same `Whale` label in the same REC that passes 6-8, with its third click before A's first click. It needs no wearer condition. Second reading: only earlier openings that were themselves eligible forecasts. Not taken: "for this role" speaks about sound history alone. The same clean triples form the counts of the acoustic model ("earlier same-role openings in this REC").
10. **"B's preceding start within 10 s of A onset"**: last wearer start before A's onset, difference in (0, 10] s.
11. **"no B mark during A's opening" (!)**: mark = click (the plan says "third marked click"). No wearer click in [A onset, A third click], both ends included. So a wearer coda still running into A's opening also excludes. Second reading: no wearer coda START in the opening.
12. **"Take first eligible forecast per prior B start" (!)**: group = (REC, prior B start), over all non-wearer roles together. First = earliest third click. Eligible = 6-11, all known at click three. The outcome exclusions come after this selection and are never replaced.
13. **Outcome exclusions**, in this order: "no marked start in window" = no wearer start in (t3, t3+5]; "ties" = the target start is shared by two wearer rows, or a wearer start falls exactly on t3, or two eligible candidates of the group have the same t3 (the plan does not say what is tied); "too early a return" = wait <= 0.10 s; "disputed B". The next start is the first one after t3. If it is too early, the case goes; the start after it is not used.
14. **"disputed B" (!)**: "on another wearer tag same date" has two readings: (a) any row on another tag of that date, (b) a row that the other tag credits to ITS wearer (`Focal` = 1). I take (b): the same coda heard as non-focal on the other tag agrees with B's label and is no dispute, while two tags both claiming the coda is one. (a) would delete most codas on days with two tags. Same date = same `swYY_DDD` part of the tag (the Date column has two spellings). `sw133b` has no `Focal` values, so it can dispute nothing. Equal nClicks and all gaps within 2 ms. (a) is reported as a sensitivity.
15. **"history used" (!)**: every wearer row that enters a pace feature: the last start, the one before it (last interval), and those inside the recent-activity window.

## Acoustic model

16. **Bins**: 8 bins; a gap exactly on an edge goes to the upper bin.
17. **Formulas**: marginal p(j) = (n_j + 1/2)/(N + 4); conditional p(j given i) = (n_ij + 4 p(j))/(n_i + 4); surprise = -log2 of it for the observed second bin. N counts all earlier clean triples of the role in the REC.
18. **"Compare acoustic log loss to marginal"**: over which rows and how averaged is not said. Taken: scored forecasts, date mean as for the primary gain. The row mean is reported too.

## Forecast models

19. **Target**: ln(wait), wait = next wearer start - A's third click, in (0.10, 5] s.
20. **B pace features (!)**. The plan names them without units, windows or transforms. Taken: ln(t3 - last start); ln(last start - the start before it in the REC); flag for a missing interval; ln(1 + number of wearer starts in the last 10 s before t3). 10 s is the only recency window the plan gives for the wearer. A missing interval is filled with the training mean of the known ones.
21. **A timing features (!)**: ln g1, ln g2, |ln(g2/g1)|, ln(g1+g2), "recent counts" = ln(1+starts of this role in the last 10 s) and ln(1+starts of any other non-wearer role in the last 10 s), "history depth" = ln(1+N).
22. **Acoustic features**: marginal surprise in bits, "first-bin support" = ln(1+n_i). Then conditional surprise in bits.
23. **Nesting**: pace, + A timing = raw, + marginal surprise and support = marginal, + conditional = full.
24. **Ridge**: z-scores with training mean and population sd, zero-variance features set to 0; SSR + 10 * sum of squared slopes, every slope penalised (also the flag), rows weigh equally in training. Forecasts clipped to [ln 0.10, ln 5].
25. **Training rows**: the scored rows of the other development dates.

## Checks

26. **Gain** = mean over dates of the per-date MSE of marginal minus full. ">=2 % MSE reduction" = gain / date-mean MSE of marginal.
27. **"negative full-training slope"**: slope of conditional surprise in the full model fitted on all seven development dates.
28. **Rotation (!)**: "over every nonzero shift" within REC and role. Taken over scored rows in time order in each (REC, role) group with n >= 2: shifts 1..n-1, squared error of each row averaged over its group's shifts, then date mean over movable rows. "Better than rotations" = the real full-model error on the same movable rows is lower than this average. Movable = in a group with >= 2 scored rows. Dates without a movable row drop out of this comparison. Development rows use the model of their own fold.
29. **"Refit without largest development date"**: the development date with most scored rows leaves training and scoring; development is folded again over the rest, the later panel is scored with the reduced training. The gain must stay positive in both panels.
30. **"positive on a majority of dates"**: more than half of the panel's dates with scored rows have a positive gain.
31. **Panels**: development (7 dates, held out one by one) and later (7 dates). ">= 3 dates" counts dates with a scored row.
32. **Verdict order**: per panel first support (30 rows, 3 dates, 10 movable). A supported panel with gain <= 0, or slope >= 0 with development supported, gives "fails". All checks passed in both panels gives support. Everything else "inconclusive".

## Not done

S01 recount, S01 role concordance, > 300 ms sensitivity beyond a short count, frozen-prefix and planted tests: side analyses.

## After the first count

No reading changed and no coding error found. The first run is the reported run.
I checked the three scored cases of sw119a against the source rows by hand.
Sensitivities run afterwards (in `result.json`, not for the verdict): a recent-activity window of 30 or 60 s instead of 10 s turns the full-training slope negative (-0.033, -0.034). The gain stays nonpositive in both panels, so the verdict stays.
