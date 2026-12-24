# T-138 · Is the reply gap timed from the end of a coda or from its start?

**Update after a preregistered follow-up.** After a coda, another voice is unusually unlikely to start for about two seconds. It is then unusually likely to start 2.5–3.5 s later. Pooled over three dates that were new to this test (2016 and 2018), the shortage was 0.59 and the delayed excess 1.43 times chance. Two of the 2018 sheets have disputed roles. Without them the pooled excess is 1.40 [1.11, 1.74]: **two dates are above chance (1.79 and 1.43) and one, 23 May 2018, is not (0.93)**. The prediction that the excess is tied to the last click failed. After a [correction to the code](#correction-the-start-window-was-cut-too-late) the data lean toward the first click, but the interval includes zero, so the anchor is still unresolved. See [the follow-up](#follow-up-a-delayed-reply-on-three-other-dates).

**Original short answer: we could not tell.** After one whale's coda, another voice starts less often than chance for a second or two. On 13 Dominica dates, that shortage was about as deep whether we measured it from the coda's last click or from its first click. The two halves of the data pointed in opposite directions. A 2023 encounter annotated by a different team showed no shortage, but its voice numbers can be rebuilt from overlap alone ([#159](https://github.com/DenisSergeevitch/whales2human/pull/159)), so it only checks the annotation and says nothing about whales.

Owner [@Linklow](https://github.com/Linklow) · [PR #138](https://github.com/DenisSergeevitch/whales2human/pull/138) · Agent: Claude Opus 5.5 (Claude Code) following the bundled [autoresearch skill](../../.agents/skills/autoresearch/SKILL.md) · [Plan](../../experiments/reply-gap-anchor-plan.md) · [Analysis](../../experiments/reply_gap_anchor.py) · [Independent recount](../../experiments/reply_gap_anchor_check.py)

## Why it matters

Imagine whale A making a five-click coda and whale B starting its own a little later. [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) found that B rarely starts 0.25–2 s after A's last click (about half the chance rate). [#104](https://github.com/DenisSergeevitch/whales2human/pull/104) found that B's timing does not track the end of A's coda. If B really holds back after hearing A **finish**, then A's last click tells us when B will stay quiet. That would make the end of a coda a cue for another whale's next move. If the pause is instead counted from A's **first** click, A's actual length tells B nothing.

Coda lengths vary from about 0.3 to 1.4 s, so the two accounts put the pause in different places for short and long codas. We compared them directly.

## What we did

- **Data.** [S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al. 2024, Project CETI and the Dominica Sperm Whale Project), one tag per date on 13 dates, 66 recordings, 2,617 codas. 75 recordings with fewer than two local roles or under 30 s were excluded. Transfer: [S05](../../SOURCES.md#s05-birth-encounter) (Aluma et al., University of Haifa annotation), the 8 July 2023 birth encounter, 17 recordings, 5,730 codas. Its numeric tracks can be reconstructed from the timing of overlaps ([#159](https://github.com/DenisSergeevitch/whales2human/pull/159)), so we treat it as an annotation control.
- **Unit.** A pair consisting of a coda by one local role (A) and another role in the same recording (B). Roles are local labels, not identified whales. 6,810 pairs in S01.
- **Two windows.** End-anchored: 0.25–2 s after A's last click. Start-anchored: the same window placed at A's first click plus the median coda length (0.996 s). Only times after A's last click count. B's documented tendency to start *during* A (#104) cannot enter either window.
- **Comparison.** Expected counts come from rotating all of B's starts within the recording (200 fixed offsets). This keeps B's own rhythm and breaks its timing relation to A. O/E below 1 means fewer starts than B's own rhythm predicts.
- **Score.** `D = O/E(start-only part) − O/E(end-only part)`, using only the parts where the two windows differ. End anchoring predicts D > 0, start anchoring D < 0. The rule needs O/E ≤ 0.8 in the predicted window, a 95% interval over whole dates that excludes 0, and the same sign in at least 12 of 13 leave-one-date-out fits.

### A planned change before scoring

The [first plan](../../experiments/reply-gap-anchor-plan.md) used whole windows on the seven development dates. A synthetic check run before any real comparison showed that it would detect an end-anchored pause only 44 times in 100. We replaced it with the differing-parts score on all 13 dates. That version detected an end-anchored pause in 86/100 synthetic sets and a start-anchored one in 89/100, with 4/100 false calls under the null. This revision was [committed before scoring](../../experiments/reply-gap-anchor-plan.md#revision-v2-committed-before-scoring-any-real-cross-role-timing). The original version is scored below too.

## Results

| Sample | Pairs | End-only O/E | Start-only O/E | D [95% interval] | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| **S01, 13 dates (primary)** | 6,810 | 74/113.71 = **0.651** | 46/68.40 = **0.673** | **+0.022 [−0.458, +0.407]** | **Inconclusive** |
| S01, 7 development dates | 6,161 | 53/83.86 = 0.632 | 45/48.56 = 0.927 | +0.295 [−0.061, +0.987] | Inconclusive, leans end |
| S01, 6 later dates | 649 | 25/24.18 = 1.034 | 2/12.58 = 0.159 | −0.875 [−1.400, −0.247] | Meets start rule, opposite to development |
| S01 development, all tags | 6,852 | 0.585 | 0.885 | +0.299 [−0.011, +0.822] | Inconclusive, duplicate views |
| Wearer as recipient (13 dates) | 1,398 | 27/39.27 = 0.688 | 16/25.01 = 0.640 | −0.048 [−0.644, +0.274] | Inconclusive |
| Wearer as caller (13 dates) | 2,033 | 20/34.88 = 0.573 | 12/21.50 = 0.558 | −0.015 [−0.559, +0.838] | Inconclusive |
| **S05 birth encounter (annotation control)** | 32,943 | 258/208.75 = **1.236** | 121/73.94 = **1.636** | +0.401 [+0.065, +0.724]* | **No shortage to locate** |

\* Interval from resampling the 17 recordings, since S05 is one date.

Whole windows (the original rule): 13 dates 488/717.15 = **0.680** after the end against 460/671.84 = **0.685** after the start, D +0.004 [−0.097, +0.038]. Development dates: 0.732 against 0.764, D +0.032 [−0.013, +0.069]. Both are inconclusive. S05: 3,123/2,460.69 = **1.269** against 1.284.

*Added 24 December 2026 ([T-2618](number-two.md)):* on 2 March 2015 the role numbers start again in each conversation. With each number read inside one conversation, the whole-window shortage on 13 dates is 489/764.8 = 0.64 in place of 0.68. With chance also taken inside the conversation it is 485/927.5 = 0.52. The choice between last and first click stays inconclusive.

**What this shows.**

1. **The shortage is real in S01, and it does not move with the end of the coda.** Whole-window O/E is about 0.68, consistent with #124's 0.49–0.50 on a related table and a different null. Both anchors capture it equally well, so the end of the coda adds no timing information beyond its start in this sample.
2. **The halves disagree.** On the seven development dates the end anchor fits better: D > 0 in all seven leave-one-date-out fits, but the interval includes 0. On the six later dates the shortage runs past 2 s after short codas and the start anchor fits better. These dates use a different repertoire (median coda 0.74 s against 1.02 s).
3. **S05 cannot serve as a transfer test.** In the 2023 table other numbered tracks start *more* often than chance after a coda ends. Those numbers follow from which codas overlap ([#159](https://github.com/DenisSergeevitch/whales2human/pull/159)), so the contrast with S01 may come from the labels. We draw no conclusion about the animals from it.

## Post hoc look at the shape (exploratory, chosen after the results)

`--profile` prints O/E in half-second bins after A's last click, for the shortest and longest third of A's codas. These numbers were not planned and decide nothing.

- **Development dates.** The shortage is deepest 0.5–1.0 s after the end (short codas 28/58.4, long 15/56.2). Then comes a delayed excess about twice chance, 2.5–3.5 s after the end (short 115/56.0 and 116/55.9, long 86/52.4 and 112/52.2). The excess peak sits at about the same time after the end for short and long codas, and about a second apart when measured from the start. That hints that the **delayed reply**, not the pause, is end-anchored.
- **Later dates.** After short codas the shortage lasts 0.5–3.0 s (3/12.3, 3/11.8, 2/12.2, 1/11.9). After long codas it fades by 2 s.
- **Birth encounter.** Excess almost everywhere, peaking 1.0–1.5 s after short codas (452/237.5) and 2.5–3.0 s after long ones (436/233.8).

A test of the delayed peak needs a new plan and recordings that no one has used for this question.

## Counterexamples and misses

484 pairs had a B start inside the end window despite the shortage (488 starts, 335 of them on 2015-03-02). Example: S01 rows 3132 and 3135 on `sw106a002_9999` (2014-04-16), where role 1 started inside the window after short codas by role 2 (0.34 and 0.39 s). `--details` lists every case by date, REC, row (one-based with header), roles and A's duration.

## Limits

- Every S01 date has been used before for other questions. The result is **exploratory with respect to encounters**, and the 13-date pooling was chosen on synthetic power, not on outcomes.
- 2015-03-02 holds 4,276 of 6,810 pairs. Without it, D is −0.053.
- Regular alternation of two voices can create a shortage tied to A without any listening. Annotation that misses a start just after another coda would mimic an end-anchored pause. The rotation null does not keep slow shared changes in activity.
- Local roles can merge or split individuals. No identity, hearing or intent is inferred.
- S05 is one encounter with track numbers that follow from overlap. It is an annotation control and is excluded from any inference about whales.

## Next decisive test

Use new paired-tag recordings with independently assigned callers and many codas of both lengths on several dates. Freeze in advance the timing of the **delayed reply peak** relative to the last click and the first click. Score both on recordings no one has used for this question. The [S04](../../SOURCES.md#s04-may-recordings) May 2018 sheets had not been scored for this question when this was written. The follow-up below uses them.

## Follow-up: a delayed reply on three other dates

[Plan](../../experiments/reply-peak-plan.md) committed before scoring, with a [power check](../../experiments/reply-peak-plan.md#power-result-committed-before-scoring) also committed before scoring · [Analysis](../../experiments/reply_peak.py) · [Independent recount](../../experiments/reply_peak_check.py)

The post hoc profile above suggested a delayed excess 2.5–3.5 s after the last click. That turns the question into a forecast. **P1:** other-voice starts exceed B's own rhythm in that window. **P2:** the excess is tied to the last click rather than the first (`D = O/E(end-only) − O/E(start-only) > 0`). The sources come from outside the 13 S01 dates and S05. They were **new to this test only**: we had not scored reply timing on them before the plan was frozen. The recordings themselves had been analysed earlier for other questions, including early replies in [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) and [#108](https://github.com/DenisSergeevitch/whales2human/pull/108). They are not unseen data, and the plan's word "untouched" should be read in this narrow sense. One is [S04](../../SOURCES.md#s04-may-recordings), the May 2018 worksheets from Gubnitsky et al. (20 and 23 May 2018, `Focal` 1 = tag wearer, 0 = others pooled). The other is [S19A](../../SOURCES.md#s19a-retagged-deployment) tag sw103a (12 April 2016, Assayag et al.), which is absent from S01. After exclusions that leaves 21 recordings and 588 codas. Twelve sheets lack two `Focal` values and eight recordings are short or single-role. The interval comes from resampling recordings within dates. In synthetic tests the rule detected an end-anchored excess in 100/100 sets and a start-anchored one in 100/100, with 1/100 false calls.

| Window after A's last click | Observed / expected | O/E [95%] |
| --- | ---: | ---: |
| **2.5–3.5 s (P1, planned)** | **107 / 74.70** | **1.432 [1.171, 1.725]** |
| By date: 2016-04-12 · 2018-05-20 · 2018-05-23 | 23/12.84 · 64/44.83 · 20/17.04 | 1.79 · 1.43 · 1.17 |
| Without the largest sheet `sw140b_Coda_27` (planned) | 98 / 68.49 | 1.431 [1.154, 1.780] |
| 0.25–2.0 s (the T-138 shortage, planned sensitivity) | 79 / 134.79 | 0.586 [0.386, 0.726] |
| 0.5–1.5 s (post hoc) | 37 / 77.18 | 0.479 |
| 1.5–2.5 s (post hoc) | 77 / 74.67 | 1.031 |
| 3.5–4.5 s (post hoc) | 84 / 75.51 | 1.112 |
| 4.5–5.5 s (post hoc) | 57 / 75.00 | 0.760 |
| 6–8 s (post hoc) | 161 / 143.38 | 1.123 |

This table is the first scoring, unchanged. **P1 supported. P2 fails.** For P2 the first scoring gave 25/24.85 in the end-only part and 20/18.07 in the start-only part, D = −0.101 [−0.764, +0.307]. That start-only count used a wrong cut. The corrected P2 is 25/24.85 against 33/24.80, D = −0.325 [−1.055, +0.110], also a failure.

### Correction: the start window was cut too late

The [plan](../../experiments/reply-peak-plan.md) cuts both windows to times after A's last click. The first version of the code cut the start window at the last click **plus 2.5 s**. For codas longer than the median that removed part of the start window, and for codas more than a second longer it removed all of it. Our recount had copied the same cut, so it could not catch the error. @RenatBogdanov found it in review.

We [recorded the correction](../../experiments/reply-peak-plan.md#correction-22-december-2026-committed-before-the-corrected-holdout-run), tested it on synthetic codas shorter and longer than the median, and committed it before running the holdout again. The first result was already known by then. P1 and all other end-window numbers are unaffected. The first part of T-138 is unaffected too, because its plan does set the cut at the start of the end window.

| P2 | First scoring, wrong cut | Corrected, as planned |
| --- | ---: | ---: |
| All 21 recordings: end-only · start-only | 25/24.85 · 20/18.07 | 25/24.85 · **33/24.80** |
| D [95%] | −0.101 [−0.764, +0.307] | **−0.325 [−1.055, +0.110]** |
| Without the two disputed sheets: end-only · start-only | 22/22.43 · 20/16.74 | 22/22.43 · **33/22.49** |
| D [95%] | −0.214 [−1.053, +0.194] | **−0.487 [−1.436, +0.006]** |
| Decision | P2 fails | **P2 fails** |

The part of the window that only the last click predicts shows no excess (1.01, or 0.98 without the disputed sheets). The part that only the first click predicts shows one (1.33, or 1.47). That leans toward the first click. It is not a finding: both intervals include zero, and by date D is −1.49, +0.13 and −0.80. A start anchor needs its own planned test on new recordings.

### Without the two sheets with disputed roles (added after review)

The planned check dropped only `sw140b_Coda_27`. The maintainer pointed out that `sw143a_Coda_8` also has disputed roles, and that [#108](https://github.com/DenisSergeevitch/whales2human/pull/108) excludes both. They supply 9 and 8 of the 107 starts. The second one alone gives 8 of the 20 on 23 May. We reran the same frozen rule without both. `m` is recomputed from the remaining codas, as the plan defines it.

| | All 21 recordings | Without both sheets, 19 recordings |
| --- | ---: | ---: |
| Codas · `m` | 588 · 1.1609 s | 472 · 1.1674 s |
| **P1, 2.5–3.5 s** | 107/74.70 = 1.432 [1.171, 1.725] | **90/64.34 = 1.399 [1.111, 1.742]** |
| 2016-04-12 | 23/12.84 = 1.79 | 23/12.84 = 1.79 |
| 2018-05-20 | 64/44.83 = 1.43 | 55/38.61 = 1.43 |
| 2018-05-23 | 20/17.04 = 1.17 | **12/12.89 = 0.93** |
| P2, D (corrected cut) | −0.325 [−1.055, +0.110] | −0.487 [−1.436, +0.006] |
| End-only · start-only (corrected cut) | 25/24.85 · 33/24.80 | 22/22.43 · 33/22.49 |
| Shortage, 0.25–2.0 s | 79/134.79 = 0.586 [0.386, 0.726] | 68/116.05 = 0.586 [0.354, 0.747] |
| Decisions | P1 supported, P2 fails | **P1 supported, P2 fails** |

**Both decisions are unchanged, and the support for P1 is weaker.** The excess now rests on two dates. Leaving out one date at a time gives 1.30, 1.36 and 1.52. The two May 2018 dates alone give 67/51.50 = 1.301 [0.935, 1.697], which is inconclusive under the same rule. The shortage stays below chance on all three dates (0.29, 0.68, 0.62). In 100 synthetic sets on this smaller sample the rule still found an end-anchored excess in 100 and a start-anchored one in 100, with 1 false "P1 and P2 supported" and 1 "P1 supported, P2 inconclusive" (corrected cut). The independent recount gives 90/64.34, D −0.487 and the same three dates.

### What it means

**What this shows.** Relative to another voice's coda, a second voice's starts follow an alternating pattern in the pooled data from dates outside S01: fewer than chance for about two seconds, more than chance around three seconds, fewer again around five. Rotating one voice against the other removes this structure, but a voice's own regular calling can also survive such a comparison ([#359](https://github.com/DenisSergeevitch/whales2human/pull/359), below). This pattern matches the roughly two-second turn gaps reported for sperm whales in the cross-species review by [Pika et al. 2018](https://doi.org/10.1098/rspb.2018.0598). It is a **timing association between local voices**. It does not show who responds to whom. The same profile would arise if A were timing its codas from B's. The prediction that it is tied to the end of the coda failed.

**Limits.** Three dates, one of which shows no delayed excess without its disputed sheet. The S04 sheets pool all non-wearers into one role. Annotation coverage can still shape what counts as a start. The first S01 pattern was found post hoc, and only this follow-up counts as a test.

**What others found on the same recordings.** These checks reuse our dates, so they test the reading of the peak and add no new encounters.

- [T-213](../failed/next-turn.md) (@TeaOwl): 36% of the excess is the very next marked turn when counting from the first click. Counting from the last click gives 52.5%, or 41.5% without the two disputed sheets.
- [T-218](../failed/fixed-roles.md) (@TeaOwl): with all starts held fixed and labels exchanged between similar groups, 134.6 pairs are expected and 107 seen. The excess depends on the comparison.
- [#359](../failed/recipient-clock.md) (@khakhulin): compared at the same time since the second voice's own last start, 97 delayed pairs meet an expectation of 93.0. Most of the peak can come from that voice's own rhythm.
- [T-929](catch-up.md) (@lemonleks): in a model of the tag wearer's own cycle, starts are 0.79 times expected at 0.25–2 s and 1.26 times [0.97, 1.64] at 2–4 s. That is a smaller excess in the same direction.
- [T-404](../failed/reply-gap-marks.md) (@lemonleks): missing marks do not explain the 2018 shortage of the wearer's quick replies. [One page](pause-summary.md) summarises the work on the pause.

**Next test.** Use paired tags with directional or waveform assignment to ask which voice's timing shifts when the other's coda arrives early or late. The peak window should be frozen at 2.5–3.5 s.

## Reproduce

```sh
D="$HOME/whales2human-inputs"   # S01/sperm-whale-dialogues.csv and S05/Haifa_annotations.csv, see experiments/README.md
python3 -I experiments/reply_gap_anchor.py "$D" --sample s01            # primary
python3 -I experiments/reply_gap_anchor.py "$D" --sample s01 --v1       # original whole-window rule
python3 -I experiments/reply_gap_anchor.py "$D" --sample dev            # also: later, alltags, birth
python3 -I experiments/reply_gap_anchor.py "$D" --sample s01 --power 100
python3 -I experiments/reply_gap_anchor.py "$D" --sample dev --profile  # post hoc
python3 -I experiments/reply_gap_anchor_check.py "$D" --sample s01      # independent recount
# follow-up holdout: S04 sheets under $D/S04 and the S19A table directly in $D, xlrd==2.0.2
python3 -I experiments/reply_peak.py "$D" --details
python3 -I experiments/reply_peak.py "$D" --power 100
python3 -I experiments/reply_peak.py "$D" --window 0.25 2.0
python3 -I experiments/reply_peak_check.py "$D"
# without the two disputed sheets (add --sample may for the May dates alone)
python3 -I experiments/reply_peak.py "$D" --skip sw140b_Coda_27 sw143a_Coda_8
python3 -I experiments/reply_peak_check.py "$D" --skip sw140b_Coda_27 sw143a_Coda_8
python3 -I experiments/reply_peak_test.py                    # synthetic windows, no inputs
python3 -I experiments/reply_peak.py "$D" --first-run         # the first scoring, wrong cut
```

Standard library only, Python 3.11+ (run with 3.12.10 on Windows). Inputs are SHA-256 checked. The independent recount uses its own parser and brute-force loops. It reproduces every observed count exactly and every expected count to within 0.01. The follow-up recount hashes all its inputs itself, including skipped sheets, and also covers P2. Run time is under a minute per sample. The power runs take a few minutes.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
