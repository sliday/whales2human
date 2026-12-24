# W01 pre-confirmation selection audit

**Result.** In the prefix-only risk set, none of 68 first warnings after click nine had a listed start by any other local role in the still-open gap, from the 100 ms deadline through the click that completed the gap. This zero count is uninformative at the available exposure: the 68 completed warning gaps total 1.5231424 s (median 15.1042 ms). The 141 other-role starts over the 680 s of ten-second windows imply about 0.315 starts in that 1.523 s under a uniform-rate reference (141/680 per second); zero is unsurprising. Warnings are retrospectively selected by completed gaps, so this is not a listener-available prospective test. It is a descriptive annotation audit, not a statement about what a whale heard or whether a response occurred.

@SeiOkami with OpenAI Codex · [#1915](https://github.com/DenisSergeevitch/whales2human/pull/1915).

Plan: [frozen T-463 follow-up plan](w01-preconfirmation-plan.md). Closest result: [T-463 / #463](../theories/failed/w01-listener-start.md) forecast the next listed recipient start from the click completing the gap; only 1 of its 34 scored trigger cases was at click nine. Related [#1534](https://github.com/DenisSergeevitch/whales2human/pull/1534) asked whether surprise or overdue marks in A predict the amount of subsequent clicking in B, a different outcome.

## Risk set and comparisons

Use S01 Sharma et al. [dialogue table](../SOURCES.md#s01-dominica-dialogues), SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. The seven dates are all explored and spent. Apply W01's opening rule to the first eight gaps. The gap ending at click nine is separated because the completed gap itself is needed to confirm that opening. Two screened rows crossed 100 ms there; neither was scanned again as a second warning. From the gap ending click ten onward, inspect in order until the first >=100 ms gap or the row's end. For a gap ending at click k, deadline d is the preceding click time +100 ms. Equality meets the threshold. A recipient start exactly at d is a tie; a start in (d, click k] is counted in the direct interval. The final unpaired gap is right-censored at the final annotated click, since the table does not establish recording coverage through another 100 ms.

| Panel | Prefix-eligible codas | Click-nine boundary triggers | First warnings at click 10+ | Warnings with >=1 other-role start listed by d+10 s | Other-role starts listed in (d, click k] |
| --- | ---: | ---: | ---: | ---: | ---: |
| Planned prefix-only rule, with same-day view de-duplication | 101 | 2 | 68 | 55 | 0 |
| Prefix-only, without retrospective duplicate screen | 110 | 2 | 69 | 55 | 0 |
| Exact T-463 whole-coda 15 ms minimum | 100 | 2 | 67 | 55 | 0 |

The full-coda minimum copied from T-463 excludes one otherwise eligible row because a gap after the first eight is below 15 ms. That row's short gap precedes its first warning. The planned prefix-only rule keeps it. No short gap after the warning was found in this difference. The same-day duplicate screen uses later views and is only an analysis-time de-duplication; it is not presented as information available to a whale.

Across five dates with warnings, warning count / warnings with any later other-role start / starts inside the open gap were: 2014-04-16, 7 / 4 / 0; 2015-03-02, 40 / 30 / 0; 2015-03-19, 3 / 3 / 0; 2015-03-26, 10 / 10 / 0; 2015-03-31, 8 / 8 / 0. The remaining two development dates had no warnings after click nine. These are overlapping, repeated within-date windows, not independent encounters. Across all 101 eligible codas, 31 ended without a completed warning after click nine. For 27 of those 31, the same REC contains a later coda mark at or after 100 ms following the terminal click. This supports that the REC annotation continues past the deadline in those cases; it does not establish continuous acoustic coverage or a listener response. The other four are right-censored with no later same-REC mark.

Under the T-463 recipient-history/active-call filter at d, 33 of 68 warnings had a selected-role start listed within ten seconds; all 33 were after the click completing the caller gap. Twenty-nine opportunities failed the recipient eligibility filter and six had no listed start within ten seconds. Missing starts remain unknown. Looking at all local roles instead, 55 of 68 warnings had at least one listed start by d+10 s; this is not evidence that a listener responded.

## Limits and replay

The source is a partial dialogue annotation, not continuous synchronized receiver coverage. It cannot establish that a missing start was absent, identify a biological listener, or show hearing, response or meaning. These are already-viewed S01 recordings, with local role assignments and cross-tag duplicates; no independent dates or biological replication are claimed. No source rows or timing records are redistributed.

From the repository root, stage the pinned file as `$D/S01/sperm-whale-dialogues.csv` and run:

```sh
python3 -I experiments/w01_preconfirmation.py "$D/S01/sperm-whale-dialogues.csv" --cases "$D/w01-preconfirmation-cases.json"
python3 -I experiments/w01_preconfirmation_check.py "$D/S01/sperm-whale-dialogues.csv" "$D/w01-preconfirmation-cases.json"
```

Both programs use only the standard library and verify the input SHA-256. The independent program does not import the scorer; it agrees on the prefix-only, no-de-duplication and full-coda-min panels, each gap class, deadlines, recipient filters, ties and start locators. A post-score diagnostic also counted terminal same-REC marks; it is coverage context, not an outcome test. No progress check or discovery changed.
