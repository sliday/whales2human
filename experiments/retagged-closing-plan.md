# Plan · Does W01 reproduce in retagged Dominica annotations?

Owner: `@siriusfreak`. Frozen before reading any retagged ending outcome.

## Question and prior access

Apply W01 unchanged: after an eligible rapid opening, the first gap of at least 100 ms from click nine onward predicts at most two further annotated clicks. Compare with the original same-date controls matched on click number, elapsed time and starting pace.

This is a **cross-annotation reproduction on the same encounters**, not independent biological replication. The strongest alternative is that inherited coda boundaries or counting conventions produce the forecast in both tables. A second alternative is ordinary call length and pace already visible at prediction time.

Previously examined: the launch W01 result and `closing.py`, S03's already published 10/13 with no matched calls, PR #66's plan for a distinct focal-role crosswalk, and the retagged table's metadata. Before any suffix outcome, the frozen seven-date and duplicate filters gave **110 eligible calls, 39 without a forecast, 71 forecasts on five dates and 51 forecasts with at least one control**. One row lacked a required ICI column and ten duplicate views were excluded. No `remaining clicks`, hit, matched expectation or outcome fraction was computed.

## Source and frozen eligibility

- Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, *Exploring statistical relations between coda sequences of Dominica sperm whale pairs*, Bioacoustics (2026), DOI `10.1080/09524622.2026.2684665`.
- `dataset/dswp-2014-2016-retagged-maor-2025.csv` at commit `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, Apache-2.0 license in the source repository. Keep the source CSV outside this tree.
- Use only the seven S01 development dates and the original recorder/duplicate rules. Exclude the six F04 dates and every later deployment. Require at least nine clicks and all internal ICIs present and positive. Exclude and report rows whose `nClicks` requires an absent ICI field.
- Reuse `closing.opening` literally: first eight gaps at least 15 ms, first two at most 230 ms, pace median 30–60 ms with the original long-initial-gap branch and seven-place rounding. From gap eight onward, freeze at the first gap of at least 100 ms. No crossing means abstention.
- Outcome: `len(gaps) - k <= 2`, where `k` is the number of gaps through the trigger. Report all four remaining-click categories and every miss.
- Controls share date, have no 100 ms crossing through the same `k`, have elapsed time within 100 ms and pace within 10 ms. Rank by elapsed difference plus four times pace difference, take nearest three, and average their outcome fractions. A forecast without a peer remains in the raw score but abstains from matching.

## Decision and challenges

Support is adequate with at least **30 matched forecasts on four dates**. The primary matched result is observed hits **O**, expected **E**, difference `O-E`, and the fractional advantage `O/matched - E/matched`.

- **Reproduces:** `O-E >= 5`, fractional advantage at least **0.10**, more dates with positive than negative differences, and a positive difference after deleting each contributing date.
- **Fails:** `O-E <= 0` or fractional advantage at most zero with adequate support.
- Anything else, including inadequate support, is **inconclusive**. No threshold changes after scoring.

Publish per-date O/E, equal-date observed/expected fractions, leave-one-date-out effects, exact whole-date sign flips, and a 10,000-resample whole-date bootstrap with seed `20261220` as descriptive uncertainty. Publish every forecast's source row, date, recorder, trigger `k`, remaining clicks, outcome, ordered controls and exact expectation. Include raw and matched counts, no-forecast cases and abstentions.

## Reproduction and stopping rule

Python 3.11+ standard library; the script imports the existing W01 `opening` implementation rather than introducing a second rule.

```sh
python3.11 -I experiments/retagged_closing.py \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  --csv experiments/retagged-closing-cases.csv --details
```

A second implementation will independently reproduce every forecast, control set and exact expectation. Stop after the frozen score and date/control challenges. Do not try a different long-gap threshold, click allowance, pace branch or matching tolerance on these outcomes. A positive result addresses annotation reproducibility only; new encounters and blind boundary annotation remain necessary for biological confirmation.
