# Plan: can whales that only answer each other produce the joint coda starts?

Written on 2026-12-23, before any scoring by this program. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov. **Exploratory: every date here has been used before, and part of the answer is already published (see "Seen before").**

## Question

A tagged sperm whale (the *wearer*) starts a coda about 2.5 times as often in the second after another whale starts one ([T-737](../../theories/current/wearer-join.md)). Others also start more often just *after* the wearer. [T-865](../../theories/current/lead-placebo.md) uses that second excess as a placebo, because the wearer cannot have heard those codas, and concludes that "most of the association does not need hearing". But the *others* can have heard the *wearer*. [T-902](../../theories/failed/arrival-order.md) names this rival, "reactions in both directions", and leaves it open. Nobody has scored it.

- **Answering alone.** Every whale has its own rhythm and sometimes answers a coda it hears, never faster than a shortest reaction time L. Nothing else links them.
- **Together.** Something else also brings the starts close: a shared moment, a cue other than the coda, or anticipation.

**What separates them:** starts closer together than L. An answer cannot fall there. A naive count is unfair, though: once two whales have answered each other, their own rhythms can bring them close again one cycle later, and two whales may both answer a third. So the comparison is a planted world where whales only answer, not zero.

**Closest result:** T-865 and T-902, on the same S19A encounters (all shared). They compare *before* with *after*. The new observation is the near-zero window against a planted answering-only world. [T-1032](../co-onset-limits.md) showed that overlap forces labels apart. The planted worlds obey the same rule: a voice cannot overlap itself.

## Seen before

From the published pages, on overlapping selections: starts within 0.2 s are 2.13 times (before) and 2.04 times (after) the expectation at equal own time in S19A (T-865); within 50 ms 40 against 17.1 (T-902, seven dates); in May 2018 7 against 6.88 and 7 against 6.18. So I expect the near window to be above 1 in S19A. I do not know what an answering-only world gives there, nor what T-865's model reports in it. Before this plan I looked only at row counts by tag and role.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table, SHA-256 `17b37605…`, and dates and original labels from [S01](../../SOURCES.md#s01-dominica-dialogues) (`DominicaCodas.csv` `53dd44fb…`, `sperm-whale-dialogues.csv` `1856c8bf…`).
- Wearer: `Focal` = 1. Other voices: `Focal` = 0, told apart by `Whale`. Tag sw133b has no focal labels and is out.
- Date of a tag: the most common S01 `Date` of its codas, joined by `codaNUM2018`, with `/` read as `-`.
- **One tag per date**, the one with most wearer rows (ties: alphabetical), so no encounter is counted twice.
- Start = `TsTo`. End = start plus the sum of the listed intervals. A row with more than 40 clicks or a missing interval ends at its last known click.
- **Screens.** An other-voice row is dropped if any of its clicks lies within 1 ms of a wearer click on that tag, or if it has the same number of clicks as a wearer coda, every interval within 10 ms, and starts within 2 s of it. Both aim at one coda listed twice.
- **Clusters:** in time order, a coda joins the cluster if it starts at most 30 s after the latest end so far (T-737). A cluster counts if it holds at least 2 wearer codas and 2 other-voice codas after the screens and spans at least 25 s from first start to latest end.

## Score

δ = other start − wearer start, on the wearer's tag, over all pairs in a cluster. Three windows: **near** |δ| < L, **before** −1 s < δ ≤ −L, **after** L ≤ δ < 1 s. L = 0.15 s.

Expected count: the mean over all shifts u of the other voices, uniform on [−10, −2] and [2, 10] s, wrapped round the cluster's span. It is computed exactly from the overlap of intervals, without random draws. R = observed / expected, summed over clusters.

**Why 0.15 s.** No reaction time is known for sperm whales. The fastest of three trained bottlenose dolphins averaged 175 to 213 ms for tones ([S81D](../../SOURCES.md#s81d-dolphin-response-time)). A sperm whale is far larger, and an answer also needs the sound to travel, which only widens the gap on the *after* side. 0.05, 0.10 and 0.20 s are reported as well.

## Planted worlds

For each cluster and each voice in it (label with at least one row):

1. It is active from its first observed start to its last, each moved by its own uniform draw of ±5 s and kept inside the cluster. If the order flips, they are swapped. Its first coda starts at the beginning of its active time.
2. After each coda the next own start is one start-to-start gap later. Gaps are drawn from those of the same tag and role (wearer, or any other voice; within one voice and cluster, at most 60 s), times a common factor g. Coda lengths are drawn from the same tag and role. A gap shorter than the coda plus 0.05 s is set to that.
3. When a voice starts at t, every other active voice answers with probability p (p_w for the wearer, p_o for others) at t + L + x, x exponential with mean 0.3 s, redrawn until L + x < 1 s. The answer replaces its next own start. It is dropped if the voice is in a coda at that moment, or if its own start comes first. A voice holds one pending answer at a time, the earliest. An answer is itself a start that others can answer.
4. **Together world:** the same with no shortest time: x is the absolute value of a normal draw with SD 0.4 s, redrawn until below 1 s, and L = 0.

g, p_w and p_o are tuned for each world so that the mean number of codas and the mean R before and after match the observed ones (within 3% each over 200 worlds). If a world cannot reach them, that is reported as its failure.

1,000 answering-only worlds give the chance distribution of R near.

## Rules

**Is answering alone enough?**

- **Rejected** if R near is at or above the observed value in at most 2.5% of answering-only worlds, and in at most 5% both without sw061b (worlds retuned) and when 5% of planted codas lose their first click (start moved later by a first interval drawn from the same tag and role).
- **Enough** if that share is above 10% in the primary run.
- Otherwise **undecided**. Also undecided if the test is blind: fewer than 80% of 500 together worlds lie above the 97.5th percentile of the answering-only worlds.

**Is the coda not yet heard a placebo?** Run T-865's own model (its intervals, risk sets and fit, unchanged) on 100 worlds of each kind and on the same real clusters. It is **not a placebo** if the median hazard ratio for the not-yet-heard coda is at least 1.5 in answering-only worlds, where by construction nothing but answers links the whales. Report the ratio heard / not yet heard in both worlds, too.

**Reported whatever comes out:** by date; other L; 10% lost first clicks; uniform answer times; near pairs only where the original S01 labels also give the two codas to different voices; near pairs with no start by any voice in the 1.5 s before the earlier one.

## What it cannot show

A rejection says that something other than answers to codas, at least as fast as L, is needed. It does not say what: a shared moment, a glance, sonar clicks, anticipation, or marking habits of the annotators. "Enough" would not show that the whales do answer. No progress check moves either way.

## Notes added after scoring

- **2026-12-23, correction.** "Nobody has scored it" is too strong. We had missed that [T-1099](../../theories/failed/last-round.md) (test 3) already counted starts within 0.15 s on these dates, 62 against 40.8 expected, and read them as "faster than a reaction". It had no planted world of whales that answer, called its result undetermined without 2 March 2015, and named missed first clicks as untested. Those three are what this plan adds. The rules above are unchanged.
- **2026-12-23, details the text leaves out.** Gaps between two starts of one voice count only if above zero. For S01 labels, rows are joined by tag, `TsTo` to 1 ms and number of clicks. In the T-865 run each cluster is its own unit within its tag, no row is flagged as a duplicate, since one tag per date is used, and only the first and last click of a coda are passed on.
- **2026-12-23, correction after review.** `score.py` did not hold the shifted codas inside the cluster, so the expected counts were up to 1% (near) and 2.5% (before) too high. That was not the wrapped shift of this plan. @siriusfreak found it. Corrected and run again: 2.40 instead of 2.37, every verdict as before. The first outputs are kept as `output-before-review.txt` and `posthoc-before-review.txt`.
