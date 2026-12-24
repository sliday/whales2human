# Are named callers a narrower sample of the same coda type?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory

Within a fixed date, unit, click count and type, pairs with individual codes should be less dispersed in rhythm than anonymous pairs.

[The slow-ending screen](../../theories/current/slow-ending-caller.md) lost every eligible historical slow-ending cell after requiring named callers. [The anonymity study](../../theories/current/anonymous-rhythm.md) found more unclassified rhythms among anonymous marks, sensitive to one date. On overlapping historical Dominica dates, compare only **accepted examples of the same type**. A remaining excess in anonymous shape dispersion would go beyond a difference in rejection rates.

Use DominicaCodas.csv calendar years 2005 through 2012, parse day first with / or - and discard partial dates. Keep integer nClicks from 4 through 10 and finite positive first nClicks−1 ICIs. Drop all copies of any exact gap vector repeated that day before checking labels, following #1458. Strip surrounding whitespace. Require one ASCII letter as Unit and a nonempty CodaType without NOISE (case insensitive for this rejection only). IDN exactly 0 is anonymous. Exactly four ASCII digits starting with 1–9 is named. Exclude other codes. Group by calendar date, Unit, CodaType and nClicks. Do not interpret catalogue order as time.

Retrospectively divide each interval by that call's sum. For every cell with at least two calls of each status take the average total variation (half the absolute differences summed across positions) over all unordered pairs **within** each status. Include all pairs of named calls, even two attributed to the same code. Compute anonymous minus named dispersion. As a rival, on cells with at least two different named codes, compare anonymous with pairs of **different** named codes only. Restrict both sides of this control to those cells. Equal cells within calendar date, then equal dates, separately for each comparison.

Require five dates for both comparisons. With support fail if the main difference is below 0.005 (half a percentage point of the span) or the different-code control is nonpositive. Otherwise require positive differences in both comparisons after each single-date deletion for a candidate. Remaining outcomes unresolved. This does not identify anonymous callers or balance individuals and recording quality. It tests selection into a labelled subset at the completed-call level.

## Source, overlap and verification

[S01](../../SOURCES.md#s01-dominica-dialogues) · Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), Project CETI and Dominica Sperm Whale Project, revision 7228c8eed2cc27ddd23b74c51aeccec9d762389e. Article CC BY 4.0, no separate table licence identified. Use `S01/DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Verify bytes before parsing. No source rows distributed.

No other archive or later annotation enters. No training split. The headers, first source examples and related studies were seen before this plan. The recordings are reused. No new outcomes for this comparison were calculated. This is one of six exploratory questions on overlapping catalogues. Any candidate remains descriptive.

Both commands use an external data directory `D`. Recount the central paired comparison independently. Print losses and date results and give the range on deleting one date, without treating correlated calls as independent trials.

```sh
python3 -I experiments/named-spread/run.py "$D/S01/DominicaCodas.csv"
python3 -I experiments/named-spread/check.py "$D/S01/DominicaCodas.csv"
```
