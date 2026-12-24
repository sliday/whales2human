# [NEW] · A whale did not turn more when no reply came within 3 s of its own coda

22 December 2026 · @aklto with Claude Code (Claude Opus 5.5) · [#1943](https://github.com/DenisSergeevitch/whales2human/pull/1943) ·
[Plan](../../experiments/unanswered-turn/plan.md) (commit `e0a198377`, before any heading was computed) ·
[scorer](../../experiments/unanswered_turn.py) (commit `eb0c3e5ba`, before its first run) ·
[output](../../experiments/unanswered-turn/output.txt) · [separate recount and post hoc checks](../../experiments/unanswered-turn/check-output.txt) ·
[reply latency, post hoc](../../experiments/unanswered-turn/latency-output.txt) ·
[replay](../../experiments/README.md#no-reply-within-3-s-and-the-listeners-turn)

**Not supported, and underpowered.** Four tag pairs with a shared clock were searched. 74 of the
wearers' own codas in an ongoing exchange qualified, in 9 separate episodes, from three pairs and four
wearers (119a, 119b, 078a, 090a); the 091 pair gave none. After the 36 codas where no other voice
started a coda by 3 s after the coda ended, the wearer's heading changed over the next 30 s by +2.1° more
than after the 38 where one did, once its own movement, calling, the co-tagged whale and the time of day
were taken into account (95% interval −2.7 to +10.1°). None of the four planned criteria passed.
**Stage 4 (Listener), check "found", does not move.**

**The cue measured a reply later than 3 s, not an exchange that broke off.** Half of the 36 codas
called unanswered got a reply within 10 s of their end, 9 of them at 3–4 s. Only 16 had none for 30 s.
The 3-s line falls in the middle of the reply times ([below](#what-the-cue-measured)).

**Status: exploratory, failed.** All four dates searched had been used here for other listener questions.

## Question

When no other voice replies quickly to a whale's coda in a coda exchange, does the whale turn more, as if
searching for the others? [T-1317](unanswered.md) asked a vocal question with a different cue: does the
wearer stop calling when no other voice had started a coda in the 10 s before its coda ended? Here the cue
is a reply missing *after* the coda, and the outcome is movement.

- **Cue:** no non-wearer coda starts on the wearer's own tag between the start of its coda and 3 s
  after its end, though another voice had called in the 60 s before.
- **Prediction time:** 3 s after the end of the wearer's coda.
- **Outcome:** the wearer's absolute heading change over the next 30 s, from its own tag
  ([S06](../../SOURCES.md#s06-depth-and-posture)).
- **Rival:** the wearer's own turning in the last 30 s, depth, vertical speed, roll, pitch, body
  acceleration and calling; codas heard in the last minute; the co-tagged whale's depth, vertical speed,
  turning and calling and the depth gap; clock hour; date.
- **Placebo:** the same regression on the heading change in the 30 s before the coda began.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment) (coda times and wearer credits, Dominica Sperm Whale
Project, retagged by Assayag, Gero, Paradise and Diamant) and [S06](../../SOURCES.md#s06-depth-and-posture)
(10 Hz DTAG prh, Jacobs et al.) for 119a/b (2014-04-29), 078a/c (2015-03-19), 090a/b (2015-03-31) and
091a/b (2015-04-01). The scorer re-estimated each pair's clock offset from codas with identical intervals
on both tags; all four equal the published values to 1 ms.

Of 497 wearer codas: 102 were credited to both wearers (37 of 59 on 119a and 37 of 54 on 119b), 70 had
no other voice in the previous minute, 113 fell outside a tag or the other tag's annotated span, 63 had the
wearer shallower than 5 m (where tags miss most codas, #1487), and 75 had pitch steeper than 70° so
heading was undefined. 74 remained: 5 on 119a, 11 on 119b, 23 on 078a, 35 on 090a. **078c, 090b,
091a and 091b gave none** ([per-tag counts](../../experiments/unanswered-turn/check-output.txt)).

## Result

| | Effect (°) | 95% interval (episode bootstrap) |
| --- | ---: | ---: |
| Forward `F` | +2.12 | −2.72 to +10.13 |
| Placebo `P` (before the coda) | −2.82 | −23.81 to +4.08 |
| `D = F − P` | +4.93 | −4.62 to +29.34 |

- Within dates: +0.19° on 2015-03-19 and −0.51° on 2015-03-31; 2014-04-29 has too few moments for the
  rival model (16).
- Adding the cue raised the held-out error on every left-out date: 575.3 → 586.1 on 2014-04-29 and
  608.6 → 729.1 on 2015-03-19. On 2015-03-31 the error is huge for both models, because that date holds
  the only moments deeper than 20 m (to 108 m) and the rival extrapolates. That date dominates the pooled
  error, but criterion (c) failed on the other two dates as well.
- Planned sensitivities put `F` between −8.0° and +5.4°; no interval excludes zero on the right side.

## What the cue measured

Post hoc, after the independent review ([latency output](../../experiments/unanswered-turn/latency-output.txt)).
For each of the 74 moments: the time from the end of the wearer's coda to the first non-wearer coda on its
tag that began after the wearer's coda began.

| First reply | Answered | Unanswered |
| --- | ---: | ---: |
| began while the wearer's coda was sounding | 16 | |
| 0–2 s after its end | 6 | |
| 2–3 s | 16 | |
| 3–4 s | | 9 |
| 4–10 s | | 9 |
| 10–30 s | | 2 |
| none within 30 s | | 16 |

- **The line at 3 s cuts through the peak of reply times.** 25 of the 74 first replies came 2 to 4 s
  after the coda. That is why the unanswered count moves from 54 to 36 to 30 at windows of 2, 3 and 5 s in
  the planned sensitivities (52, 36 and 27 on these 74 moments).
  [#138](https://github.com/DenisSergeevitch/whales2human/pull/138) found the same on other recordings:
  other voices start more often than chance 2.5 to 3.5 s after a coda's last click (1.43 times chance,
  pooled). So "unanswered" here means "no reply yet after 3 s". It does not mean the exchange broke off at
  the wearer.
- **Overlapping answers are on the record.** [#1512](https://github.com/DenisSergeevitch/whales2human/pull/1512)
  found every call that overlapped the wearer's own listed on its table (30 of 30, in exchanges annotated on
  both tags). So the 16 answers that began during the wearer's coda are real calls on the list, and the plan
  counts them as answers.
- **A longer silence, described only.** These figures use what happened after the prediction time, so they
  are not a test and not a new rule. With "no reply within 10 s" in place of the cue, the frozen rival gives
  `F` +7.1° (−6.3 to +19.7, 18 codas). With "within 30 s" it gives +9.6° (−24.7 to +64.8, 16 codas). The
  raw difference comes from 2014-04-29, where the 6 codas with no reply for 30 s were followed by 40.2° of
  turning against 5.5° after the other 10. On 2015-03-31 it reverses: 6.2° after the 11 codas with no reply
  in 10 s against 18.1° after the rest. Leaving out one date moves `F` from +0.7° to +10.7° (10 s) and from
  −26.3° to +16.4° (30 s). One run of 6 codas cannot carry a pattern.

## Counterexamples and the one suggestive episode

Raw means, no rival (post hoc): in one 2014-04-29 episode the wearer turned 36.0° after 7 unanswered
codas and 4.4° after 7 answered ones. In the largest 2015-03-19 episode it was the opposite (5.4° vs
12.2°, 8 and 8), and on 2015-03-31 unanswered codas came with less turning (12.2° vs 16.8°). One
episode cannot carry a pattern.

## Checks

- **Separate recount** (pandas, no shared code) gives the same 497, 102, 70, 113, 63, 75 and 74, the
  same `F`, `P` and `D` and the same verdict; its bootstrap interval differs only by resampling noise
  (−2.70 to +9.84).
- **Replies credited to both wearers** (post hoc): if a reply credited to both wearers counted as an
  answer, no moment changes label.
- **Saved outputs come from runs.** The recount output is the raw output of a run, with only the command
  line on top. An earlier version had been edited by hand (repeated lines merged, a note about warnings a
  rerun does not print). The scorer output reproduces byte for byte.

## After the pre-publication review (post hoc)

An independent pre-publication review found design faults. None changes the verdict.

- **The cue leaked into the rival.** The frozen rival counted codas heard, the wearer's own codas and the
  partner's codas over the minute ending at the prediction time, so an answer was also counted in the
  covariate. Counting over the minute *before the coda started* instead gives the same `F` +2.12°
  (−2.82 to +9.90) and `D` +5.04 (−6.65 to +32.68).
- **The placebo did not use the same information.** Its covariates were measured after the coda.
  With every covariate measured before the coda starts, for both the forward outcome and the placebo,
  `F` is −4.82° (−9.19 to +1.73) and `D` +9.60 (−8.05 to +48.58).
- **Smaller rival** (own prior turn, depth, vertical speed, pre-coda own and heard counts, date):
  `F` +0.41° (−6.23 to +7.06).
- **(d) could not pass.** The scorer needs 21 moments to fit a date, which was not in the plan, so
  2014-04-29 (16 moments, the date with the largest raw difference) could not be counted, and 091 gave
  nothing. That left 2 countable dates against the 3 required.
- **Sensitivities recomputed** by the separate script, frozen and leak-free rivals: no interval lies
  above zero. The 5-s window leans the other way (−8.03°, −12.57 to +1.93). "Answers by the co-tagged
  whale only" leaves 4 answered moments and is degenerate: 120 of 500 resamples give no fit. In every
  other analysis no resample failed.
- **Within episodes** with both labels, unanswered minus answered is positive in 5 of 9 (median +0.7°).
- The separate recount was written after the primary result was seen and committed with it.

## Replaced after the independent review

- Title and headline. Replaced: "did not turn more when its own coda went unanswered" and "the 36 that no
  other voice answered within 3 s". The cue is a reply missing for 3 s, not a broken-off exchange.
- Replaced: "Criterion (c) is therefore uninformative, not evidence against the cue" and "only criteria (a)
  and (b) were informative". (c) failed on the two dates without extrapolation too.
- Replaced: "The same cue against a vocal outcome failed in T-1317". T-1317's cue is no other voice in the
  10 s before the wearer's coda ends. The frozen plan (lines 20–22) repeats that slip and stays unchanged.
- Replaced: "All three dates had been used"; four were searched. Replaced: "37 of 59 on each 119 tag";
  119b has 54 wearer codas.

## What this does not show

- That whales ignore an unanswered call. With 9 episodes the interval is about ±6°, against a typical
  30-s heading change of 15° (SD 13.5°). Only an average extra turn above about 10° lies outside the
  interval; smaller ones are not excluded.
- That the exchange broke off. Half of the codas called unanswered got a reply 3 to 10 s later.
- That no one answered. "Unanswered" means no coda listed on the wearer's tag; untagged or distant
  whales may have answered unheard.
- That the co-tagged whale was the partner in the exchange.

## What would settle it

Many more two-tag exchanges with the wearer under water: the depth, pitch and annotated-span rules left
74 of 497 codas. A cue about a broken-off exchange would need a longer silence, for example 10 or 30 s,
frozen in advance, with the prediction time at the end of that silence. Freeze such a rule and score it
on new paired deployments.

Related: [T-1317 unanswered](unanswered.md) (no voice in the 10 s before the coda ends, vocal outcome),
[T-1055 reply shortening](reply-shortening.md) (a reply between two codas of one caller and the length of
its next coda), [T-688 incoming rotation](incoming-rotation.md), #138 (delayed replies at 2.5–3.5 s),
#1512 (overlapping calls are listed), open #1493, #79, #1272, #1474, #208, and the turn forecasts on S19A
tags in #1537 (steady coda beat) and #60 (pulse spacing), whose cues are rhythm properties of a heard
coda, not a missing reply.

[Within-episode weighting audit](../../experiments/unanswered-turn/balance.md) finds a reversal when April 2014 is omitted.
