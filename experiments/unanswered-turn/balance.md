# T-1943 sensitivity plan, 2026-12-23

Closest is [#1943](../../theories/failed/unanswered-turn.md), sharing all
119a/b (2014-04-29), 078a/c (2015-03-19), 090a/b (2015-03-31) and
091a/b (2015-04-01, no eligible event) views, where a positive contrast
surviving within-episode matching and removal of any date would distinguish
a stable association from one driven by episode mix or a single day.

Exploratory arithmetic audit only. I saw the parent results including episode means,
searched LOG, SOURCES, open PRs and #1062. No reservation, training or new data.
Use every POST HOC 4 episode in [check-output](check-output.txt) at 4ba6d7d2
with both counts positive. No other selection or alignment. Inherit
[eligibility](plan.md) unchanged. B's own coda end plus 3 s is t. Contrast
no other annotated onset from B's start through t versus one or more,
including overlaps. B's absolute angle between mean directions over t to
t+2 and t+28 to t+30 should be larger without a reply.

For counts u,a average episode mean differences (unanswered minus answered)
within date weighted by u*a/(u+a), the information for an episode fixed
effect contrast. Compare date raw group means weighted separately by counts
and equal episode weights. Average dates equally and omit each date once.
Require all matched date and omission contrasts above +0.10 degrees
(worst rounding error). Enumerate all eight whole-date sign reversals
including original, count means at least observed under symmetric signs.
Descriptive only. No test of incremental skill beyond prior movement here.

## Result · prediction failed

Run `python -I experiments/unanswered-turn/balance.py` from the root.
Python 3.10+, standard library. The script verifies the LF-normalized input.
Plan eb39b236f. No method changes. Codex rechecked the three slopes separately
by expanding each cell to its count at the reported mean and regressing
heading on the episode-centered binary indicator (sum of cross-products
divided by sum of squares). Agreement to 0.001 degrees.

| Date | No onset / onset | Raw ° | Equal episodes ° | Matched ° | Matched mean excluding date ° |
| --- | --- | --- | --- | --- | --- |
| 2014-04-29 | 8 / 8 | +28.550 | +19.400 | +28.550 | −3.632 |
| 2015-03-19 | 9 / 14 | −7.010 | +6.400 | −2.141 | +11.713 |
| 2015-03-31 | 19 / 16 | −4.515 | −3.320 | −5.123 | +13.204 |

Equal dates give +7.095° matched. Four of eight sign patterns reach it.
The largest date by count is March 31, but April 29 controls the sign.
On March 19 equal weighting reverses the estimate because the +19.6°
episode has just one unanswered call against six answered, while the
−6.8° episode has eight of each. Neither rounding nor episode adjustment
rescues a common positive direction. Three dates give little precision.
Sign symmetry and independence across dates are unverified.

All nine episodes retained. Parent exclusions from 497 wearer codas were
102 dual labels, 70 lacking prior activity, 75 pitch, 63 shallow and
113 span failures (74 retained). See [original audit](check-output.txt)
for tag intervals. These are @aklto's summaries of [S19A](../../SOURCES.md#s19a-retagged-deployment)
(Assayag, Gero, Paradise and Diamant, DSWP) and [S06](../../SOURCES.md#s06-depth-and-posture)
(Jacobs et al., v2). No original recordings reprocessed. A non-wearer
label cannot identify a specific partner or establish hearing, direct
arrival, attachment, or complete coverage. Overlap can precede B's ending.
This does not re-estimate the parent's adjusted +2.12° or rule out a response.
Next test on fresh synchronized pairs with verified coverage and independently
assigned calls, evaluating held-out error against B's prior movement and shared
state and shifting calls within bouts as a control.

Audit owner @alexalexalex333000-ctrl with Codex · [#2083](https://github.com/DenisSergeevitch/whales2human/pull/2083)
