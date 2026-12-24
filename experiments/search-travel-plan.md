# Do extra search clicks predict less vertical travel on another tag?

@venglov with OpenAI Codex · 23 December 2026 (Amsterdam) · exploratory

[Search time and pitch](../theories/current/search-pitch.md) and
[search and posture](../theories/current/search-posture.md) used the
same Norwegian deployments (199, 182, 186). A near-zero mean pitch can
hide opposite tilts. If sustained search on A marks a layer where B
stays level, extra regular clicking should also predict **less vertical
travel** on B after both animals' earlier movements and activity.
Shared dive phase and prey or B's prior motion alone could explain
apparent coordination. Check how often a small average tilt still
permits us to demonstrate appreciable vertical travel.

[Minute curvature](../theories/failed/bend-minute.md) tested a buzz
against signed departure from a line on 182 and 186. Steady descent
can give zero curvature and large travel. [#1774](https://github.com/DenisSergeevitch/whales2human/pull/1774)
tests click counts and retracing on other dates. [#1321](../theories/failed/depth-order.md)
tested social click order and five-second displacement in Dominica.
I read the above results, the Norwegian separation audit, field definitions,
[#216](../theories/failed/regular-time.md) and #549's design and code
before this plan. No new scores or raw minutes inspected.

## Records and clocks

Reconstruct from Isojunno and the field teams' [S148M](../SOURCES.md#s148m-norwegian-minute-records)
mtab (SHA-256 `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`).
Use all rows by Tag_ID in table order, verify 60 s spacing. Separate
wearers follow [S95T](../SOURCES.md#s95t-norway-deployment-clocks)
and [S101T](../SOURCES.md#s101t-paired-tag-times) as in #216.
Each arrow is A → B. Use only these seven records.

| Start | Tag prefix | Directions |
| --- | --- | --- |
| 2005-07-18 | sw05_199 | a→b, b→c, c→a |
| 2017-07-01 | sw17_182 | a→b, b→a |
| 2017-07-05 | sw17_186 | a→b, b→a |

As in [#549](search-pitch-plan.md), hold out one whole group at a
time for scoring, train on the other two. Keep all directions, related
views (including S101B, S23 and S299R where applicable), overnight
extensions and partial days in their start group. No other tables
enter the models. All three groups have been used. No reservation,
unseen sample or inference to new individuals.

Use Start_UTC in seconds rounded to nearest millisecond, no offset
or drift correction. The common 2005 offset cancels within the trio.
Assume minute summaries available at their end and first depth at its
boundary, no known filter delay. Rely on study wearer assignments
independent of timing. These aggregates cannot check raw paths,
competing sources, echoes, clipping, masking, attachment throughout,
clock error, range or reception. [#401](../theories/failed/norway-pair-separation.md)
warns some whales may be tens of kilometres apart. A buffer leaves
room for propagation but cannot guarantee ordering at B. Test a
forecast across tags, abstain on hearing or cause.

## One decision per B minute

Follow #549's screens in order. Complete means Session = Baseline
and finite depth_first d, depth_mean m, pitch_mean p, fl_rate s,
nBUZZ n, BUZZ_prop b and RC_prop r. Use archive values (r and b
on the observed 0–60 scale as in #216, zero marked time can coexist
with other sounds). Never impute missing marks.

1. At B row j starting at t, require Baseline and finite d. Require
   j−5 through j−1 complete. Require d[j] ≥100 m and r[j−1] >0.
2. On A take the unique row i starting in (t−150 s, t−90 s], so
   the whole minute ended 30 to <90 s earlier. Require i−5 through
   i complete, d[i] ≥100 m and r[i−1] >0. Otherwise abstain.
3. Issue before using B's new minute summaries. To score, require
   finite m[j], p[j] (for the pitch audit) and d[j+1] at t+60 s
   on B. No further session or activity gate. Report follow-up losses
   separately for r[i] ≥30 and <30. A later session can affect outcomes.
4. Predict L[j] = |m[j] − d[j]| + |d[j+1] − m[j]| in metres.
   A depth trace must reach or pass its mean, so this is a lower
   bound on distance along the vertical axis, assuming the samples
   describe a common depth trace. Undetected reversals can add travel.
   Check L ≥ |d[j+1] − d[j]|. Count strict excess >1e−8 m and
   L ≥10 m among |p[j]| ≤0.10 in archive units, descriptive only.

## Models and decision rule

For either tag at row k (j or i) use #216 and #549 history. Include
d[k], signed changes d[k] minus d[k−1], d[k−3] and d[k−5],
absolute one-step change, indicators d[k]>300 and >600,
p,s,n,b,r at k−1, mean r over the preceding three and five rows,
|p[k−1]| and mean |p| over the preceding five. Add L[k−1] and
mean L over the preceding five rows. All lag windows end at k−1.

* H uses B history. C adds A history, m,p,s,n,b in i and
  |m[i] − d[j]|. Also compare repeating B's L[j−1].
* Use training rows equally, centre predictors and divide by training
  population SD (replace zero by one). Minimise sum of squared errors
  plus 20 times summed squared slopes with free intercept. Fit H and C
  to L and C separately to A's r[i], clipping expected r to [0,60].
  Call observed r minus expected r the excess e.
* Compare raw C with F = raw C − 0.1 e, flooring both, and H, at
  zero for scoring. This fixes a modest 3 m adjustment for a 30 s
  surprise. Never fit the scale. Longer than expected means less travel.

Mean squared error (MSE) per group, then equal group average.
Savings = MSE(C) − MSE(F). As in #549 require ≥50 scored rows and
≥10 strictly positive and ≥10 strictly negative e per group, otherwise
inconclusive. With support retire this forecast if mean savings ≤0 or
fewer than two groups improve. A candidate needs ≥1% reduction,
lower error than H and repetition, positive savings after dropping
any one group's scores without refitting and on B minutes with
L[j−1] ≥ L[j−2], and rotation tail ≤.05. Otherwise inconclusive.

## Challenges and replay

Rotate e independently within each direction and B UTC clock hour
(floor milliseconds / 3600000, date retained), sorted by time.
Use NumPy default_rng(549), 1,999 draws with replacement, uniform
integer right shifts including zero, one length-1999 vector per
block in lexicographic (prefix+donor+recipient, hour) order.
Keep models and outcomes fixed. Tail = (1 + number of savings ≥
observed) / 2000. Adjacent minutes overlap. Treat shifts as a timing
control and deletion range as sensitivity, with no row-level inference.

Report reversed sign, A clock shifted −20 and +20 s, 60 to <120 s
buffer instead of 30 to <90, and reversed 2005 cycle a→c→b→a.
Change one thing at a time with original training models. Check
inputs by hiding later measurements. Report coverage, gains by
group and direction, every miss, and independent pair and score
reconstruction. Stop after these challenges. New tests need new data.

From the repository root with the pinned S148M file outside the tree,
run `python3 -IB experiments/search_travel.py FILE --cases` and
`python3 -IB experiments/search_travel_check.py FILE` with that
output on standard input. Each case must identify both R rows, L,
forecasts and paired loss change.
