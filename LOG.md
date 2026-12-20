# Experiment log

[Open work](https://github.com/DenisSergeevitch/whales2human/pulls) · [Current theories](theories/current/) · [Failed theories](theories/failed/) · [Sources](SOURCES.md)

**The question we are trying to settle** is whether a call predicts a recipient's change in behavior beyond what was already happening. The best starting point is [T01](theories/current/dive-intention.md). The caller's movement is a strong rival explanation. A new recording with a clearly identified listener would change what we can conclude.

## Open tracks

| ID | Take this on | Evidence that would move it forward | Owner and PR |
| --- | --- | --- | --- |
| T01 | [Dive intentions](theories/current/dive-intention.md) | [Distinguish joint and solo departures](theories/current/dive-intention.md#evidence-for-translation) with independent roles and prior movement | @sliday · [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) · [coverage](theories/failed/fast-departure.md) · [depth comparison](theories/current/dive-visibility.md) · [paired voices](theories/current/paired-voices.md) · [other PRs](https://github.com/DenisSergeevitch/whales2human/pulls?q=is%3Apr+is%3Aopen+T01) |
| T02 | [A shared change of rhythm](theories/current/shared-rhythm.md) | An independently assigned pair where the earlier rhythm predicts the change before either new call | Unclaimed · [check PRs](https://github.com/DenisSergeevitch/whales2human/pulls?q=is%3Apr+is%3Aopen+T02) |
| T03 | [Where a call ends](theories/current/endings.md) | An independently annotated recording that separates a real ending from an annotation boundary | Unclaimed · [check PRs](https://github.com/DenisSergeevitch/whales2human/pulls?q=is%3Apr+is%3Aopen+T03) |

Before a PR merges, the draft PR is the live ownership record. Put the track ID at the start of its title. Two contributors may deliberately test the same claim independently. Link the related work and say how the samples differ.

## Launch

20 December 2026 · [@DenisSergeevitch](https://github.com/DenisSergeevitch) · Initial import, before public PRs. These are selected analyses of previously published materials. The named source teams collected the data. The reanalysis and any errors in it are ours.

| ID | Question and record | Observation and comparison | Decision | Sources |
| --- | --- | --- | --- | --- |
| W01 | [Can we hear the ending coming?](discoveries/closing.md) | Pacific matched sample 123/129 vs 105.17 expected | Transferred as a timing forecast | S01–S05 |
| W02 | [Does the caller stay down?](discoveries/dive.md) | 42/45 vs 26.24 within-tag expectation, prior motion 43/45 | Caller association only | S01, S06 |
| W03 | [Can both voices wait for click two?](discoveries/paired-starts.md) | 3/4 joint changes within 250 ms vs 0.98 expected | Temporal constraint, association exploratory | S01, S04 |
| W04 | [Does a sharp acceleration predict a longer ending?](discoveries/fourth-click.md) | Matched Caribbean 48/99 vs 12 expected, Pacific 5/19 vs 4 | Context-dependent association | S01–S05, S07 |
| F01 | [Does a rapid repeat invite an immediate reply?](theories/failed/rapid-invitation.md) | 9/132 rhythm breaks vs 6/87 after ordinary clicks | No consistent excess | S08–S10 |
| F02 | [Does the new rhythm start a descent?](theories/failed/descent-command.md) | Both apparent responders had already tilted downward | Late cue cannot establish initiation | S01, S06 |
| F03 | [Does a long gap mean exactly one click remains?](theories/failed/one-click-left.md) | In 129 matched Pacific cases 38 exact hits vs 73.17 expected | Abandon the exact-count version | S01–S05 |
| F04 | [Does the dive-state result carry to six later dates?](theories/failed/dive-state.md) | 0.201 bits vs 0.075 from shuffled episodes, p = 0.0265 | Missed the planned 0.01 cutoff | S01, S06 |

The [launch source ledger](SOURCES.md#use-log) records provenance. An ID refers to a question or result, never to an individual whale.

## Contributions

Add one dated row per PR. Use the actual PR link and owner. Preserve earlier rows and link corrections from both the old and new entries. If a track continues, update the owner and the next test above.

| Date | ID | Owner | PR | Prediction or change | Evidence and comparison | Decision and next step | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-20 | [Agent workflow](.agents/skills/autoresearch/SKILL.md) | @DenisSergeevitch | Direct maintainer update | Bundle autoresearch and replace the soft cover | The starter delegates scientific decisions and one PR to the contributor's agent. The lossless cover has two image pixels per display pixel. | No finding changed. The three research tracks remain open. | [S11](SOURCES.md#s11-cover), [S12](SOURCES.md#s12-autoresearch) |
| 2026-12-20 | [T01](theories/failed/fast-departure.md) · [W02](discoveries/dive.md#hold-earlier-movement-fixed) | @sliday | [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) | Can fast marks precede most departures? | 1/87 before vs 16/87 after. Caller sound scored 42/45 vs 40.80 expected within tag and prior descent. | Reject majority coverage here. Test continuous audio on new dates. | [S01](SOURCES.md#s01-dominica-dialogues), [S06](SOURCES.md#s06-depth-and-posture), [S22](SOURCES.md#s22-retagged-dominica-codas) |
| 2026-12-20 | [T01](theories/current/dive-visibility.md) | @sliday | Local follow-up to [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) | Do equal times at similar depths give similar counts? | Fast openings on 15/77 descents vs 0/77 ascents. Later dates gave 6/37 vs 0/37 and missed the cutoff. We found one extra ascent on another tag. | Two hypothetical misses could change the primary verdict. Check detection on continuous audio. | [S01](SOURCES.md#s01-dominica-dialogues), [S06](SOURCES.md#s06-depth-and-posture), [S07](SOURCES.md#s07-wham-clips), [S22](SOURCES.md#s22-retagged-dominica-codas) |
| 2026-12-20 | [T01](theories/failed/descent-phase.md) | @sliday | Local follow-up to [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) | Do fast openings cluster in minute one? | We found 14/81 vs 18/81 in minute two. Across a gap, fast and any start both scored 68/85 and 36/40. | Reject the predicted excess. Seek more dates where tempo changes the forecast. | [S01](SOURCES.md#s01-dominica-dialogues), [S06](SOURCES.md#s06-depth-and-posture), [S22](SOURCES.md#s22-retagged-dominica-codas) |
| 2026-12-20 | [T01](theories/failed/caller-context.md) | @sliday | Local follow-up to [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) | Can fast openings identify current descent? | 11 hits and seven false alarms. We scored 22/30 against 18 expected within tag. Later we scored 3/6 against 3 expected. | Below the precision target. Check joint departures on new encounters before assigning meaning. | [S01](SOURCES.md#s01-dominica-dialogues), [S06](SOURCES.md#s06-depth-and-posture), [S22](SOURCES.md#s22-retagged-dominica-codas) |
| 2026-12-20 | [T01](theories/failed/caller-identification.md) | @sliday | Local follow-up to [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) | Can timing identify the caller? | 66.94% vs 50% between two known candidates. With the full roster we scored 71/368 vs 81.93 expected. | Keep the restricted result. Seek independent caller labels and unfamiliar animals. | [S01](SOURCES.md#s01-dominica-dialogues), [S22](SOURCES.md#s22-retagged-dominica-codas) |
| 2026-12-20 | [T01](theories/current/paired-voices.md) | @sliday | Local follow-up to [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) | Did a partner answer after a paired departure? | 17 shared openings vs zero at displaced offsets. Both tables credited the same wearer again in the one eligible exchange. | No verified reply. Check source locations on new dates. | [S01](SOURCES.md#s01-dominica-dialogues), [S06](SOURCES.md#s06-depth-and-posture), [S22](SOURCES.md#s22-retagged-dominica-codas) |
