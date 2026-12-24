# Does the uneven opening forecast survive six later dates?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory transfer

[The original forecast](https://github.com/DenisSergeevitch/whales2human/pull/1887) cut date-balanced error by 6.06% and 8.98% on seven dates ending 31 March 2015. Freeze its rule. None of those dates can contribute here. The schemas, row counts by recorder, results of other questions and original scores were known. This plan precedes calculation of the later return scores. The project has already examined these dates for other questions. No blind test or independence of animals is assumed.

## Primary comparison

Use [S01](../../SOURCES.md#s01-dominica-dialogues) on every remaining date, with one tag per date chosen by most catalogue rows then alphabetical order. In 2015 take sw091b, sw097a and sw100b (April 1, 7 and 10). In 2016 take sw115b, sw133b and sw134a (April 24, May 12 and 13). Report all eight one-tag combinations substituting sw091a, sw100a and sw133a. Never combine two views of a date. Also show sensitivity dropping April 1, adjacent to the previous sample, and averaging within April 7–10 and May 12–13 before giving each of those groups and April 24 equal weight. These checks cannot promote an unsuccessful primary result.

Within exact REC sort all rows by TsTo in seconds. Require consecutive starts B0, B1, A with unique times, adjacent gaps in (0,10] s, identical positive integer Whale codes for the two Bs and a different positive code for A. A usable prefix has nClicks ≥ 3 and positive finite ICI1 and ICI2. Require all three prefixes. Click three of each B must be strictly before the following start. Issue at A click three only if no subsequent row has started by then. Allow overlapping triples. Use the first subsequent B even across intervening roles. Censor if absent within five seconds after issue (upper endpoint included), tied at its start with any row, or unusable. Never substitute or require the target to finish inside the window. Retain unlabelled rows as barriers.

For gaps x and y use u = |x−y|/(x+y). Predict target u with H = (uB0+uB1)/2, U = (3H+uA)/4 and R = (3H+uB1)/4. Take absolute errors on the same targets, average within date then across contributing dates equally. With fewer than 30 returns or four dates the result is unresolved. Otherwise U must reduce both positive errors by at least 5% and beat each on every single-date deletion. Failure retires this transfer claim. Report losses to each rival. For a secondary check keep each history and target fixed and average the **loss** over all circular shifts of the scored cues on the same date, including zero. Equivalently cross each target with every cue that day. Improvement from generic shrinkage alone would weaken the case for specific timing. No randomization p-value.

## Separate checks

* [S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a only (Tag, 12 April 2016). Same procedure and local Whale roles. Report separately and as a seven-date sensitivity with primary S01. Ignore pairing fields.
* [S04](../../SOURCES.md#s04-may-recordings), 20 and 23 May 2018. Follow the [screen in #33](https://github.com/DenisSergeevitch/whales2human/pull/33) on the 27 manifest workbooks. Omit sw140b cuts 7, 8, 28, 30, 31, 33, 36, 38 with blank roles and disputed sw140b 27 and sw143a 8. Add back just the two disputed sheets for sensitivity. Use Sheet1, column A count, B Focal, first three nonempty marks from E onward for start and gaps in decimal seconds. Keep all cuts separate. Use only Focal 1 as B and 0 as A because the outside role can pool whales. Report also both directions on screened cuts. This is a proxy, with possible overlap between views and only two dates. Never pool May with earlier years.

All roles are retrospective. Missing marks, echoes, shared forms, correlated encounters and unknown reception preclude causal or linguistic conclusions. Check date totals and comparator errors with a second implementation.

## Versions and replay

Sharma et al. (2024), Assayag et al. (2026), Gubnitsky et al. (2025), Dominica Sperm Whale Project and Project CETI. No source data copied into the repository. S01 revision 7228c8eed2cc27ddd23b74c51aeccec9d762389e, S19A aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93. Verify both CSV hashes in the source register and the S04 entries of [inputs.sha256](../inputs.sha256) (manifest SHA-256 `1ecde7c4472add1346e79068863b1a4c961bf191d8286b2cd1065d9872b94404`). No separate data licences identified. Link only. Use external D containing S01/sperm-whale-dialogues.csv, S19A/roles.csv and S04/*.xls. Python 3 with xlrd. From the repository root run

```sh
python3 -I experiments/later-returns/run.py "$D"
python3 -I experiments/later-returns/check.py "$D"
```
