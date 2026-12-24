# T-2047 · Sensor edges cannot be compared with following-dive coverage here

**The frozen verdict remains inconclusive before scoring.** The untrimmed S06 profiles had zero edge cases and the nine suspected-release cutoffs gave one. A **2026-12-24 post hoc** replay suggested by [@sergey-nechaev with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/2047#issuecomment-8019157442) gives six pressure edges on five dates at T-1632's estimated detachment times. Attachment near the surface is uncertain, and acoustic coverage and annotation completeness at these edges are still unknown. The reviewer cited [#2403](https://github.com/DenisSergeevitch/whales2human/pull/2403) as an example of a different choice of attachment boundary. A new, prospectively specified plan with verified attachment and acoustic coverage is required before any latency evaluation.

2026-12-23 · corrected 2026-12-24 · @SeiOkami with OpenAI Codex · [#2047](https://github.com/DenisSergeevitch/whales2human/pull/2047) · [plan](../../experiments/surface-event-latency-plan.md) · [scorer](../../experiments/surface_event_latency.py) · [independent profile-count check](../../experiments/surface_event_latency_check.py)

## Why the frozen edge class was empty

[T-2019's result](https://github.com/DenisSergeevitch/whales2human/blob/9cb87af6e9e4a83e6da72c13f443cc5506b43dc4/theories/current/terminal-censoring.md) was committed at **08:47 UTC** on 23 December, before [the T-2047 plan at 09:10 UTC](https://github.com/SeiOkami/whales2human/commit/a19d00b6834ff57fb512db003a805924fb685af1). On these same files, T-2019 found that even the latest qualifying shallow return in each profile was at least **1,209.7 s** before the final sample. All earlier qualifying shallow runs had more follow-up. That already ruled out both the 900 s edge window and the under-120 s class on the untrimmed files. The four-way count describes the same pressure profiles under the frozen opportunity rule.

Each qualifying shallow run starts with 50 consecutive samples at or below 10 m after any earlier run of 50 samples deeper than 100 m. The filter replaces the first pressure sample with the second, applies a five-sample median, shifts two samples and masks the first four depths. For a complete following dive, a further five-second run deeper than 100 m must precede another five-second shallow run before the profile ends. The rule counted **58 of 199** shallow runs without another qualifying deep run between them and the previous qualifying shallow run. Multiple qualifying shallow runs can belong to the same dive cycle.

| Pressure coverage class | Untrimmed profiles, frozen | Nine suspected-release cutoffs, post hoc | T-1632 estimated detachment, post hoc |
| --- | ---: | ---: | ---: |
| Following complete dive observed | 173 | 164 | 159 |
| Edge-adjacent with at least 120 s follow-up | 0 | 1 | 6 |
| Less than 120 s follow-up | 0 | 0 | 0 |
| Over 15 min follow-up without a completed next dive | 26 | 25 | 18 |
| Total qualifying shallow runs | 199 | 190 | 183 |

## Post hoc suspected-release cutoff check

The [review](https://github.com/DenisSergeevitch/whales2human/pull/2047#pullrequestreview-6488420868) pointed to [the W02 reader](../../experiments/dive.py), which stops 30 s before each of nine suspected tag releases. Both replays apply those cutoffs to raw pressure before filtering and keep the original depth and time thresholds. Nine shallow runs classified as long tails in the untrimmed files disappear. Of nine runs that lose a previously complete following dive, eight become long tails and one becomes edge-adjacent. The edge case is `sw15_090b`, with **824.6 s** of follow-up after trimming and a complete following dive in the untrimmed profile. The independent check reproduces the counts and the reclassification.

The untrimmed long tails show how pressure-file length can diverge from the last recorded qualifying return. They cannot establish continued attachment or acoustic coverage after a suspected release. The one post hoc edge is based on an estimated attachment cutoff, with no independently verified acoustic boundary. It supplies neither the five edge cases nor the two dates with both classes required by the frozen plan. The latency verdict remains inconclusive. A sensitivity check on acoustic-to-pressure clock alignment would apply to a latency score after the pressure coverage gate. No latency score was computed.

## Post hoc estimated detachment check, 2026-12-24

Reused the same 21 pressure profiles and the [T-1632 deployment table](../../experiments/behaviour-labels/deployments.csv) by [@yesetsissenov](https://github.com/DenisSergeevitch/whales2human/pull/1632), SHA-256 `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`. For each full tag ID, retain raw pressure from sample zero through the sample just before `10 × off_whale_s`, capped at file length. Use the published cutoff as given, with no additional buffer, `on_whale_s` trim or clock shift. Then apply the same pressure filter, shallow-run rule and 120–900 s edge rule. Use only S19A tag and normalized date for grouping. The two pressure classifiers agree on every retained event start and class.

| Tag | Recording date | Pressure follow-up to cutoff (s) |
| --- | --- | ---: |
| `sw14_114a` | 2014-04-24 | 208.1 |
| `sw15_078c` | 2015-03-19 | 376.8 |
| `sw15_090a` | 2015-03-31 | 278.9 |
| `sw15_090b` | 2015-03-31 | 792.6 |
| `sw15_100a` | 2015-04-10 | 670.4 |
| `sw16_103a` | 2016-04-12 | 151.6 |

All five dates also have full-following-dive runs, so this post hoc pressure-only count meets the frozen numerical minimum of five events per class and two dates with both classes. The attachment cutoff determines eligibility. For example, moving it earlier by more than 31.6 s on `103a` or 88.1 s on `114a` would leave less than 120 s of pressure follow-up from those run starts. T-1632 uses a floating-posture estimate on five of these tags and a visual estimate on `100a`. Near the surface, a shallow pressure trace can occur with a still-attached tag or a floating tag, and a posture mark only estimates the transition. The reviewer cited 3,220 s for `115b` in #2403 versus 2,908 s in T-1632. Both cutoffs yield zero qualifying runs on `115b`, so that example illustrates disagreement about the timestamp without affecting these counts. The acoustic opportunity after these shallow runs remains unknown.

## Replay

Use the pinned S19A retag table and the 21 S06 profiles outside the checkout. Both programs verify the source hashes using [the manifest](../../experiments/surface-event-latency-inputs.sha256). Run without `--release-cutoffs` for the frozen coverage counts. The option adds the dated post hoc check.

~~~sh
python -I experiments/surface_event_latency.py --retag "$D/retag.csv" --tags "$D/S06" --details --release-cutoffs
python -I experiments/surface_event_latency_check.py --retag "$D/retag.csv" --tags "$D/S06" --release-cutoffs
python -B -I experiments/surface_event_detachment_coverage.py --retag "$D/retag.csv" --tags "$D/S06"
~~~

A later test needs documented acoustic boundaries paired with independently verified tag attachment and pressure profiles covering both complete following dives and genuine near-edge returns. S19A lists calls selectively, so absent listings cannot establish silence. The reused sensor profiles provide no independent biological replication. S19A standalone terms remain unclear. The replay shares only code, checksums and aggregate counts.
