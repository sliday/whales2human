# Plan: two kinds of click, or one sound that slides with depth?

Written and committed before any click between 5 and 30 m was scored. Exploratory, on reused recordings.

## Question

Where a tagged whale passes from the depth at which its coda clicks sound like `i` to the depth at which they sound like `a`, do the clicks jump between two sounds, or pass through sounds in between?

[Beguš et al. 2025](https://doi.org/10.1162/OPMI.a.252) report "two recurrent and discrete" patterns. A click is `i` if a peak finder returns two or more spectral peaks between 1 and 10 kHz, otherwise `a`. A count of peaks is discrete whatever the sound does. Most codas hold one class throughout, but depth hardly changes within a coda, so a slide would give the same. The paper does not look at the sound as a continuous quantity where the class changes.

**Closest results.** [T-345](../theories/current/ship-noise-vowel-audit.md), [T-1065](../theories/current/spectrum-depth.md) and [T-1572](../theories/current/caller-depth.md) show that the label follows depth. All use the two labels as given. T-182, T-215 and T-1395 use the same spectra for caller identity or forecasts. None asks whether sounds in between exist.

| Explanation | Predicts where the class changes |
| --- | --- |
| Two kinds | Clicks near one end sound or the other, few in the middle |
| A slide with depth | Clicks near the local average, many in the middle |
| A physical switch at a depth that varies by bout | Looks like two kinds. This test cannot tell it from a choice |
| Overlapping calls or noise blur the spectrum | Clicks in the middle that lie far from both end sounds |

## Seen before this plan

Counts by depth. Spectra of the two ends only, for the three tags below. Public label shares by depth, with which the limits of 5 and 30 m were chosen. The design comes from a separate agent (Claude Fable 5.2). It tuned the rule on made-up scores: its first form found two kinds in only 5 to 13% of made-up two-kinds tables, so the interval and the limits .4 and .6 were changed. That was before any click of the changing range was scored, by the agent or by us.

## Data

| Source | File | Use |
| --- | --- | --- |
| [S182C](../SOURCES.md#s182c-click-spectra) | `clickspec.csv` | One power spectrum per click, 257 columns 234.375 Hz apart |
| [S19A](../SOURCES.md#s19a-retagged-deployment) | `retag.csv` | Tag, start, length, gaps, `Focal` |
| [S58B](../SOURCES.md#s58b-spectral-labels) | `codamd.csv` | Length for the join, coda type, manual label |
| [S06](../SOURCES.md#s06-depth-and-posture) | `prh10.mat` | Depth `p`, 10 values a second |

1. Codas are S19A rows with `Focal` = 1, joined by `codaNUM2018` = `codanum`, lengths within 1 ms.
2. Codas credited to two wearers are left out: same day (three digits of the tag name), same click count, every gap within 2 ms on two tags.
3. A coda is left out if its number of spectra differs from `nClicks`.
4. Depth z of a coda and all its clicks is `p` at index floor(10 × `TsTo`).
5. A bout begins when a wearer coda (all of them, before rules 1 to 3) starts 10 s or more after the last click of the one before.
6. **Surface end** z < 5 m. **Deep end** z ≥ 30 m.
7. A tag takes part if each end has 30 clicks or more and the changing range 40 or more. With fewer than two tags left there is no answer.

| Tag | Whale, day | Deep: codas, clicks, bouts | Surface | Between |
| --- | --- | --- | --- | --- |
| sw061b | ATWOOD, 2 March 2015 | 212, 1,109, 30 | 74, 383, 12 | 85, 456, 18 |
| sw085a | FORK, 26 March 2015 | 22, 139, 6 | 32, 173, 4 | 142, 728, 26 |
| sw090a | PINCHY, 31 March 2015 | 34, 184, 7 | 14, 78, 5 | 85, 427, 12 |

Counts are before rule 3, which removes three end codas (5092, 5096, 7184). The tags have 51, 32 and 21 bouts. Three whales, three days, one clan. The question is asked inside each animal. The three can show what these whales do, not what sperm whales do.

## The one planned test

**Score.** x = ln power in the 38 columns from 1,000 up to but not including 10,000 Hz, minus the click's own mean over them. Per tag, a = mean x of deep-end clicks − mean x of surface-end clicks, and s = x·a / a·a. Then u = s rescaled so that surface-end clicks average 0 and deep-end clicks average 1.

**Changing range.** Logistic regression of [u > .5] on ln(1 + z/10), all clicks of the tag, ridge 1e-6. The range runs from the shallowest to the deepest click with a fitted chance from .2 to .8.

**In the middle** means .3 ≤ u ≤ .7. Per tag:

- M is the share of range clicks in the middle.
- **Two kinds** predict M2 = (1 − w)·PS + w·PD. PS and PD are the shares of the surface and deep end in the middle, w the share of range clicks with u > .5.
- **A slide** predicts M1. Order all codas of the tag by depth (ties by number). The local mean of a coda is the mean of the coda means of up to four codas on each side, without its own. The end residuals are surface clicks minus their mean and deep clicks minus theirs. M1 is the share of (local mean + residual) in the middle, averaged over residuals and range clicks.

**Index.** With tags weighted by their range clicks, D = mean of M − M2, G = mean of M1 − M2, **K = D / G**. K near 0 means two kinds, near 1 a slide.

**Interval.** Bouts drawn with replacement inside each tag, 20,000 draws, seed 20261222. The axis, the range and G stay fixed. Ends, u, PS, PD, w and M are recomputed. Draws with under 5 clicks in an end or range are skipped and counted. The interval is the 2.5 to 97.5 percentile of D, divided by G.

**Side of a tag.** None if M1 − M2 < .10. Otherwise two kinds if M is below the midpoint of M2 and M1, else slide.

| Outcome | Rule |
| --- | --- |
| **Two kinds** | upper end below .4, two or more tags on that side, none on the other |
| **Slide** | lower end above .6, two or more tags on that side, none on the other |
| **Undetermined** | anything else |

No constant changes after the first range click is scored.

## Controls, run before this commit

**Ends.** The ends lie 4.5, 7.4 and 4.8 pooled SDs apart (3 needed). Their shares in the middle are 2.6 and 6.9%, 0.6 and 0%, 0 and 6.7%.

**Made-up scores** on the real depths, bouts and click counts: u = m + bout term + coda term + click term, plus N(0, .3²) for 5% of codas. The SDs are the larger of the architect's guess (.15, .14, .08; for sw085a .08, .10, .045) and moment estimates at the ends. The curve is w = 1 / (1 + exp(−(ln(1 + z/10) − ln 2) / .18)). 400 tables per world, 300 draws each.

| World | Two kinds | Slide | Undetermined | Had to hold |
| --- | ---: | ---: | ---: | --- |
| Slide, m = w | 0% | 86.8% | 13.3% | slide ≥ 80%, two kinds ≤ 2.5%: met |
| Two kinds, one draw per coda, repeats the coda before with chance .6 | 87.7% | 0% | 12.2% | two kinds ≥ 80%, slide ≤ 2.5%: met |
| Half the codas slide | 0% | 0% | 100% | undetermined ≥ 90%: met |
| A quarter slide | 9.2% | 0% | 90.7% | none |
| Two kinds, one draw per click | 99.5% | 0% | 0.5% | none |
| Two kinds, chance kept within .08 and .95 | 87.3% | 0% | 12.8% | none |
| Step (slope .03) at a depth that varies by bout, N(0, .25²) | 17.2% | 0% | 82.8% | none |
| Step at one depth | 0% | 5.5% | 94.5% | none |

**Blends of real end clicks.** Each coda between the ends is replaced by clicks of one surface-end and one deep-end coda of the same tag, drawn at random: mixed as (1 − w)·x + w·x, or one of the two with chance w. 200 tables each. Mean K 1.16 (1.05 to 1.26) for the slide, at least .7 needed. Mean K 0.01 (−0.04 to 0.06) for two kinds, at most .3 needed. Both met. In 64 of the 200 slide tables sw085a had too few range clicks and left the test.

## Planned checks. None changes the verdict

1. The axis from the mean of the other two tags' a, ends from the own tag.
2. Middle .25 to .75 and .35 to .65. Ends at 3 and 40 m. Range from .1 to .9.
3. No axis: for each click the smaller distance (Euclidean, 38 columns) to the two end means. Share of range clicks beyond the 90th percentile of end clicks, and the same for the clicks in the middle.
4. Coda means in place of clicks. For codas with a mean in the middle, the spread of their clicks against that of end codas. Without first clicks.
5. Only `1+1+3`. Only codas with no other coda on the same tag in S19A that overlaps them.
6. Vertical speed under 0.2 m/s (depth 2.5 s after minus 2.5 s before, over 5 s). Depth 60 s earlier in place of depth.
7. Manual and automatic labels of the clicks in the middle against the end clicks.
8. Each tag left out. sw078a, whose deep end is one bout. Four more tags (sw100b, sw106a, sw103a, sw091b) under rule 7, if their depth files fit the download limit.
9. A second program: the primary test again, and by another method the likelihood of the range clicks under a mixture of the two ends (normal curves with the end means and SDs, one free weight per tag) against one normal curve at the local mean with the pooled end SD. Mean difference per click, bouts resampled.

## What this cannot show

"Two kinds" would mean that the labels mark something real in these three whales. It would not show a choice: a physical switch whose depth varies by bout passes in 17% of made-up tables. "Slide" would mean that two labels cut one continuous quantity. It would not prove that pressure is the cause. Neither says anything about meaning or a listener. A microphone on the caller's body may hear something else than a distant whale.
