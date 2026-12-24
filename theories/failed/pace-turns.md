# T-1970 · After an intervening call, tempo drew closer in 80 of 161 comparisons

[#1970](https://github.com/DenisSergeevitch/whales2human/pull/1970) · [First plan commit](https://github.com/weals-theater/whales2human/blob/0e1ee85cf377b21ec720f023e976fef26051442b/experiments/pace-turns/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · [plan](../../experiments/pace-turns/plan.md) · [parent #1923](https://github.com/DenisSergeevitch/whales2human/pull/1923) · [recording comparison #1969](https://github.com/DenisSergeevitch/whales2human/pull/1969)

**Prediction retired.** Did the focal role's next coda of the same count move closer to an intervening outside coda than its previous one was? There were 80 moves closer, 81 away, no ties. Across 11 equally weighted dates the proportion closer was 50.13%. The change in distance was slightly worse than when we replaced the intervening coda with others from the same role and excerpt. In a [post-score simulation by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/1970#pullrequestreview-6475395610), the later focal log span was moved a fraction of the way toward the cue. It stayed fixed when the cue was rotated. Resampling dates under the full decision rule, estimated power was about 10%, 20% and 50% for hypothetical pulls of 10%, 20% and 30% of the log distance toward the cue. The bootstrap's upper endpoint corresponds to roughly a 16% pull under that injection, and power is under 25% for a 20% pull. The rotated control absorbs about two-thirds of the injected pull. These post-score estimates do not change the planned verdict.

## A comparison with time order

[The parent](https://github.com/DenisSergeevitch/whales2human/pull/1923) compared entire excerpts. We now fix one outside call A and take the nearest earlier and later focal onsets B of its click count within ten seconds each way in the same excerpt. No overlap among these three, no tied nearest times. Other calls may intervene. We compare completed triples, so the later return and its count are already known. This cannot forecast whether a call will occur.

Measure distance as the absolute natural log ratio of coda spans. At equal counts this also compares mean inter-click intervals. Subtract the later distance from the earlier one. A positive change means the tempo drew closer. For the comparison keep the two B calls and substitute every other eligible A from that same excerpt, count and ordered role pair. Average the resulting changes. Subtract that average from the real change for each triple, then average within date and across dates. This controls the observed endpoints and local cue distribution. The alternative cues may be in the future. This is a retrospective comparison against a shared local tempo.

Out of 1,945 candidate outside calls, 1,440 lacked a flank within the window, two had a tied onset and 319 failed the overlap rule. The remaining 184 triples across 14 dates averaged −0.00323 before requiring an alternative. Of 56 blocks, 23 had only one eligible cue. The 33 comparable blocks yielded 161 triples on 11 dates using 365 distinct calls and 1,831 clicks. The 2014–16 data alone give nine comparable dates, below the plan's ten-date threshold, with 77 moves closer and 69 away; by the plan they would leave the hypothesis open. May adds 15 triples on two dates, bringing the total above ten. The untimed historical catalogue in #1969 cannot enter this test.

| Date | Matched triples | Closer | Actual change | Rotated cue | Difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 | 5 | 3 | 0.01813 | 0.01768 | 0.00045 |
| 2014-04-29 | 2 | 2 | 0.01539 | 0.01539 | 0.00000 |
| 2015-03-02 | 68 | 40 | 0.00595 | 0.01210 | -0.00616 |
| 2015-03-19 | 16 | 11 | 0.05292 | 0.02803 | 0.02490 |
| 2015-03-26 | 21 | 7 | -0.03419 | -0.03222 | -0.00198 |
| 2015-03-31 | 9 | 4 | -0.06261 | 0.00846 | -0.07107 |
| 2015-04-01 | 18 | 6 | -0.01097 | -0.01274 | 0.00177 |
| 2015-04-07 | 4 | 3 | 0.00898 | 0.01075 | -0.00177 |
| 2015-04-10 | 3 | 1 | -0.01500 | 0.01719 | -0.03218 |
| 2018-05-20 | 9 | 1 | -0.12078 | -0.11792 | -0.00287 |
| 2018-05-23 | 6 | 2 | 0.00624 | 0.00439 | 0.00186 |

There were four positive date differences, six negative and one effectively zero. The equal-date difference was **−0.00791**, ranging from −0.01119 to −0.00160 when leaving out each date. Pooling triples gives −0.00488. Of the 2,048 ways of flipping each date's sign, 1,754 had a sum at least as large as observed (one-sided fraction 0.8564). The prediction required positive actual change and positive excess, stable on deletion, and a fraction ≤0.05. It failed with enough dates. This test provides no evidence for deliberate divergence.

## Other definitions fixed in the plan

| Direction or restriction | Days | Triples | Actual | Alternative | Difference | One-sided tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Outside to focal, 10 s | 11 | 161 | −0.01236 | −0.00444 | −0.00791 | 1754/2048 |
| Only 2014–16 | 9 | 146 | −0.00238 | +0.00718 | −0.00956 | 438/512 |
| Only May 2018 | 2 | 15 | −0.05727 | −0.05676 | −0.00051 | 3/4 |
| Focal to numbered outside role, 2014–16 | 10 | 161 | −0.00973 | +0.03229 | −0.04203 | 936/1024 |
| Outside to focal, 5 s | 11 | 96 | −0.03040 | −0.02957 | −0.00084 | 1376/2048 |
| All three share relative rhythm | 8 | 104 | −0.00262 | −0.00342 | +0.00079 | 88/256 |

The reverse comparison has the same number of triples by coincidence. It uses 382 distinct calls and requires an exact outside number within an excerpt. That number can be uncertain. May lacks the corresponding outside identifiers. In the relative rhythm comparison every gap must have the same long or short status in all three calls, with long defined as at least 1.5 times the median of the remaining gaps. Its small positive excess crosses zero under date deletion (−0.00022 to +0.00193).

## Reuse of calls and uncertainty

For example in sw090a004_29065, CSV rows 2180, 2183 and 2185 including the header as row one, the span went from 0.902 s to 1.146 s around a 0.546 s cue. The distance increased by 0.240 log units. Row 2184 uses the same endpoints. In sw114b001_3534 rows 3403–3405 the span instead dropped from 1.481 s to 1.415 s around a 1.346 s cue. That improvement also occurs with replacement cues.

Only 95 of 161 changes differed from their rotated means by more than 10⁻¹². When all cues fall on one side of both B spans, the cue cancels out of the log distance change. Repeated endpoints and similar cues limit resolution. A sensitivity added after scoring excludes every replacement sharing either focal endpoint and drops triples left without a replacement. The difference stays negative, −0.00916 across 143 triples and ten dates. Its leave-one-date-out range is −0.01448 to +0.00166 (sign-flip tail 737/1024), so this sensitivity is unstable.
Only 161 of the 1,945 candidate cues were scored (8%). The overlap rule removed 319 of the 505 cues that had both flanks. Of the 161 triples, 158 were five-click codas; the median B1-to-B2 onset spacing was 6.14 s. One S19A recording, sw061b00, supplies 55 triples, and 2015-03-02 supplies 68. Without sw061b00 the closer/away count is 51/55 and the excess remains negative (−0.0064). Fifty-six triples share endpoints with another triple (130 distinct B1–B2 pairs), so 80/81 are not independent trials. S04 contributes date count but almost no negative direction (−0.00051 across 15 triples on two dates); its binary focal flag and pooled outside role also make its rotation blocks different from S19A's individual outside labels.

Also added after scoring, the central 95% date bootstrap for the main difference is **−0.02333 to +0.00397**. Draw 11 date means with replacement 100,000 times using Python Random(1923).choices in sorted tag order and take sorted means 2,500 and 97,500 counting from one. Resampling assumes representative dates. The sign flips assume independent, symmetric date effects under the null. Both are approximate descriptions given repeated units, varying support and near-zero contrasts. A stronger design would measure when signals reach both independently localized animals and compare prior tempo trajectories in similar activity states.

**Shared-click sensitivity added after review of [#1923](https://github.com/DenisSergeevitch/whales2human/pull/1923).** Reconstruct the retained S19A and S04 marks by adding rounded gaps to the rounded first onset. Within the same excerpt and unit, flag a focal and outside pair if at least two focal clicks each have an outside mark within 10 ms inclusive. An outside mark can qualify twice. Remove both calls of all 38 pairs, 76 rows, before rebuilding the comparison. The main direction now has **77 moves closer and 77 away** on 11 dates. The mean change is −0.01335 versus −0.00455 for rotated cues, difference −0.00880, one-sided sign-flip fraction 1752/2048. The same verdict holds. The shared-click rebuild has 1,907 candidate cues, 176 triples and 55 blocks. The screen can discard genuine overlaps and cannot verify the remaining assignments. In the original sample before the block requirement, the 2014–16 records give 90 closer and 78 away on 12 dates (mean change +0.00621). After that requirement they give 77 closer and 69 away. May adds 3 closer and 12 away to make 80/81. These descriptive counts sit outside the planned verdict.

## Data, limits and replay

**Replay correction, 24 December 2026.** After [#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950) added an unrelated S24G entry, both programs stopped at the whole-manifest checksum. The [27 S04 workbook entries](../../experiments/inputs.sha256) are unchanged. Both programs now pin just those lines (sorted, one LF per line, SHA-256 `31d2cf60bea1a9126b5db85d24fadb79bc371c70f48be9350a849ca5fc216f8a`) and still verify every workbook. The original plan and scores stand.

[Assayag, Gero, Paradise and Diamant (2026), S19A](../../SOURCES.md#s19a-retagged-deployment), revision aab40e2, provides the DSWP retagged deployments. Use the original CSV as S19A/roles.csv. [Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), S04](../../SOURCES.md#s04-may-recordings) provides the CETI/DSWP May sheets. Use the 27 external S04 workbooks named by [the launch inventory](../../experiments/inputs.sha256). The plans give the SHA-256 checks and file selections. No separate data licence assumed. No inputs are distributed.

The 2014–16 table contributes 2,964 calls (15,227 clicks) from 3,933 rows after 853 other-view exclusions, 111 count or metadata exclusions and five bad gap vectors. On 12 May 2016 we use sw133a, as sw133b lacks the focal field values. This adds one available date to the 13-tag parent panel. Of 758 rows in the 27 May sheets, 447 are off panel and nine more fail the count or metadata check. The remaining 302 calls (1,599 clicks) come from 13 sheets on 20 and 23 May 2018. The analysis takes one tag per date, excludes disputed sheets and treats the focal flag as an annotation. It cannot settle attribution across tags, echoes, attachment, acoustic delays or whether a whale heard a call. The outside role can pool animals. Dates and animals can be dependent. The two follow-ups to #1923 reuse these recordings.

A separate program used rational timestamps, sorted onset searches, log differences, explicit cyclic shifts and subset sums. It reproduced all six sets of comparison counts, effects and sign-flip tails. Codex wrote and ran both calculations. From repository root with Python 3.11+, xlrd 2.0.2 and external input directory D, expect 184 initial triples and 161 with alternatives in the first block. Add `--cases` to the first command to inspect row numbers and spans in 10⁻⁷ s ticks.

```sh
python3 -I experiments/pace-turns/run.py "$D"
python3 -I experiments/pace-turns/check.py "$D"
```
