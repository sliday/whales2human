# T-2582 · Does a rapid train predict faster search clicks on the other tag?

**Retire the 2% shortening rule.** On each of the two planned dates the
same forecast helped more **30 seconds before** the apparent feeding
attempt. Two later Norwegian checks favored the forecast but neither
passed all the controls. We cannot tell whether the other whale heard it.

@alexalexalex333000-ctrl with Codex · [#2582](https://github.com/DenisSergeevitch/whales2human/pull/2582) · 24 December 2026
[First plan](https://github.com/alexalexalex333000-ctrl/whales2human/commit/b62bcbdf353cc22ec07b26b95d6388b5f8ef117c) · [Transfer plan](https://github.com/alexalexalex333000-ctrl/whales2human/commit/48dd312f86ddccde324b600bd968a618dcd430c0) · [Replay](../../experiments/README.md#search-intervals-after-a-rapid-train)
· [Every case](../../experiments/buzz-search/cases.csv) · [Scores](../../experiments/buzz-search/scores.csv)

## What would distinguish a response?

[#429 A2](thirty-checks.md) did not predict a pause after a companion's
buzz. [#2066](buzz-after-buzz.md) asked about another buzz and
[#2061](towards-buzz.md) about movement toward the caller's depth.
Here B could keep searching but shorten its ordinary click intervals.
A shared hunting phase could cause this even without reception.
The same adjustment should help less at a nearby earlier time if A's
sound adds specific information.

At one second after the start of ten consecutive gaps below 50 ms
on A, forecast B's median ordinary gap 3–13 s from that start.
Use B's last ten seconds before onset, either unchanged or multiplied
by 0.98. Both records must show recent activity at depth. Apply the
same comparison 30 s earlier without rapid A gaps nearby. Positive
gain means lower mean absolute error. Require at least 1 ms gain
and a positive difference against the earlier gain on **each** day.
The [full rules](../../experiments/buzz-search/plan.md) include all
thresholds and abstentions. The adjustment is a proposed forecast size.

## Two planned dates, then three separate tests

| Date and tag group | Paired / real scorable | Faster forecast wins | Prior → faster error, ms | Gain, ms | Earlier gain, ms | Difference, ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2018-05-20 Dominica 140 | 126 / 185 | 55 | 35.16 → 36.08 | −0.92 | +0.78 | −1.70 |
| 2019-08-29 Norway 241 | 112 / 230 | 57 | 42.97 → 42.67 | +0.30 | +2.01 | −1.71 |
| 2003-09-10 Mediterranean 253 | 56 / 100 | 23 | 85.16 → 86.81 | −1.65 | +1.74 | −3.39 |
| 2019-09-12 Norway 255 | 19 / 112 | 14 | 81.49 → 75.22 | +6.27 | +1.27 | +5.00 |
| 2019-09-16 Norway 259 | 35 / 86 | 21 | 67.66 → 65.13 | +2.52 | −0.18 | +2.70 |

No ties. All errors and wins here use the paired subset. On the first
two dates 10 and 20 further eligible forecasts lacked enough later gaps.
Of 415 scorable forecasts only 238 had a usable earlier comparison.
The earlier control is selected retrospectively. It cannot resolve shared
prey or differences in which searches continued. Leaving out either main
day gives −1.712 to −1.703 ms against control. With two groups this is a
sensitivity range only. Counts within days are correlated.

After the first result we [froze the transfer](../../experiments/buzz-search/transfer.md)
to the three additional dates in #2066. Its pooled check included 140
and 241. All five dates were already studied, no learning or fresh
replication here. The trio contributes 15, 23 and 18 comparisons on
ab, ac and bc. A single run can have two recipients. Count one date.

**Counterexamples and checks**

- On 140, A=a won 24/61 and A=b won 31/65. Run 107 on a increased
  error from 2.24 to 16.01 ms. On 241, A=a won 44/83 and A=b 13/29.
  Restricting to no subsequent rapid B gap still gave differences
  of −1.25 and −1.74 ms. With no prior acceleration the differences
  were −0.776 and +0.00048 ms (46 and 45 cases).
- A one-second increase in b's offset lost 7 matches and added 10 on
  140, reversing 8 common outcomes including a run 130. On 241 it lost
  19, added 7 and reversed 9 including a run 62. These perturbations
  test dependence on alignment. They are not estimated clock errors.
- On 255, b won 7/7 and c won 7/12. Run 9 on c raised error from
  4.66 to 22.81 ms. At +5 s the comparison fell to −1.85 ms,
  losing 5 matches and adding 11. On 259 removing prior accelerations
  left 10 matches and −0.22 ms against control. Real gain remained
  positive at all tested clock shifts on these two dates. The trio
  failed at its nominal clock. No transfer claim.
- **Descriptive check added after scoring.** Any shortening, however
  small, occurred in 64/126 and 61/112 real windows compared with
  74/126 and 67/112 earlier. This differs from winning a fixed-size
  forecast. Transfer counts were 24/56, 16/19 and 23/35 versus
  31/56, 12/19 and 19/35. Median B depth changes across the prior
  window were −1.62, −1.20, +0.80, +7.81 and +1.24 m in table order.
  Matching prior pace and screening for depth leaves movement uncontrolled.

## Why the third clock cannot confirm a response

Guerra et al. [S-PAIR-RECORDS](../../SOURCES.md#s-pair-records-deployment-inventories)
document two 2 March 2013 deployments at Kaikōura. These are the
[#1018](../current/paired-records.md) and [#1875](https://github.com/DenisSergeevitch/whales2human/pull/1875)
encounters. At their nominal start difference, 3/7 scorable cases
matched, all with A=061a. Gain +4.48 ms becomes −1.40 ms at +1 s
when one drops out. Across 121 clocks only 0–4 matched. Three clocks
had none. No pooling. In the full 061b list we found only seven rapid
runs before thinning, even though Table 1 lists four complete dives.
The authors examined recordings and used gaps below 220 ms, reporting
9–38 buzzes per dive (§3.2). Our stricter proxy and potentially
different coverage cannot reconstruct those annotations.

## What was measured

[Marques and the multi-site teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
supply click marks and depth, including Dominica Sperm Whale Project,
Mediterranean, New Zealand and 3S-2019-OPS efforts. A and B label
listing tags. The rapid runs are possible terminal buzzes. Individual
production, prey capture and arrival at B are unverified. Shared
detections, clock drift, other animals, changing prey and sonar exposure
remain possible. Norway includes experimental periods. [#2061](towards-buzz.md)
also reports kilometre-scale separation evidence for 255 and 259.
Missing detections cannot establish silence. The result only rules
against this forecast on these records.

[Archive checks](../../experiments/buzz-search/archives.md) yielded no
new verified two-animal recording for this question. The next useful
test needs separate caller labels, a verified incoming buzz on B,
B's own continuous clicks and depth, and synchronized clocks on further
dates. The smallest useful release is an event table with those times,
coverage and clock uncertainty.
