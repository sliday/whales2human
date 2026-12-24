# Plan · Does cross-form tempo agreement persist within a recording?

T-1882 follow-up · 2026-12-23 · @SeiOkami with OpenAI Codex

[T-1882](../../theories/current/file-tempo.md) found that different coda forms sometimes rank the same two Mediterranean files alike by median span. A constant recording-wide pace and repertoire mix could produce that result. A pace varying inside recordings predicts that two different forms change span in the same direction at nearby catalogue positions more often than with the same spans paired across positions. This is a retrospective test. The unit is four completed coda annotations, two per form. There is no assigned caller or recipient. The clock is file-local catalogue rank and the horizon is a block of 12 published annotations.

## Source and prior exposure

Use [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), with the Balearic and Hellenic recording teams. The [OSF release](https://doi.org/10.17605/OSF.IO/W39RM) is listed as CC BY-SA 4.0. Verify the analyzed CSV SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. All 112 calendar dates are reused, exploratory, with no reserved groups or fit. Retain both areas and all views of each date together. Repeated whales and overlapping views are unresolved. Distribute original code and aggregate summaries only.

[T-805](../../theories/current/file-split.md) measures whole-file type mix after matching click counts. [T-840](../../theories/current/type-flags.md) measures model-label agreement by confidence. [T-1709](../../theories/current/accent.md) tests cross-count accents at clan or family scale. [T-1459](../../theories/failed/session-trend.md) tests an overall day trend and warned of sorted annotation order. Here all four annotations come from one file. Measured spans supply the response, with type identities and their catalogue positions fixed. Inspected source structure and prior findings only. The structural ceiling is 199 contrasts in 119 blocks, 70 files and 47 dates before checking gaps or order guards.

## Eligibility and comparison

Read UTF-8 with optional BOM. Require globally unique integer `codanum`, valid date from `year,month,day`, nonempty `file`, area `BAL` or `HEL`, and integer `nclicks` to assign all rows. Stop on malformed structural keys. Group by (calendar date, area, file). Sort by increasing `codanum`, then split all rows from position 1 into disjoint 12-row blocks. Drop incomplete tails. Never close up positions after filtering.

Within each block use `codacontam=clean`, a nonempty `codatype` other than `NA`, 3–10 clicks, and finite strictly positive decimal `ICI1` through `ICI(nclicks-1)`. Span is their exact sum. Ignore unused ICI fields and the provided duration, dialect and confidence columns. For each unordered pair of distinct type labels at different click counts, with at least two eligible rows per (label, count), use the first and last eligible row of each. Let their positions be `a<b` and `c<d`. Require `|a-c|+|b-d| < |a-d|+|b-c|`. Score 1 when both span differences (later minus earlier) have the same nonzero sign, 0 for opposite signs, 0.5 for either exact tie. The crossed pairing gives the complementary score. The mean of the observed and crossed assignments is exactly 0.50, the exchangeability baseline conditional on the file, block, counts, type labels and positions.

## Inference and checks

Average pairs equally within block, blocks within file, files within area-date, areas within calendar date, then dates equally. Report both area estimates and pooled pairs as diagnostics, selection/exclusion counts, exact ties, and the date with most contrasts (earliest on ties). Drop each date once and report the full deletion range. Take 10,000 bootstrap samples of the sorted calendar dates with replacement, drawing as many dates as observed with Python `random.Random(1882).randrange`. Report sorted means at zero-based indices 249 and 9749.

Require 80 informative blocks and 20 dates. Support requires agreement ≥0.55, lower bootstrap endpoint >0.50, both areas >0.50, and every date deletion >0.50. Repeat after retaining only full blocks with consecutive IDs, after excluding files with observed adjacent count decreases < half their shuffled expectation `(N² − sum(count_frequency²)) / (2N)`, and with both restrictions. A guard with ≥30 blocks and ≥12 dates must exceed 0.50. Below a support floor report that comparison as inconclusive. Agreement ≤0.50 with adequate primary support fails the prediction. Other unmet conditions leave it unresolved.

Use Python 3.11+ standard library. Planned commands from the checkout:

```sh
python -I -X utf8 experiments/local-file-span/run.py <S782M.csv>
python -I -X utf8 experiments/local-file-span/check.py <S782M.csv>
```

Keep the full case output, including ties and opposite signs, private via `--cases` on the scorer. Independently reconstruct case choices, counts and weighted estimates. Catalogue numbering does not establish elapsed time, continuous coverage, direct arrivals or behavioral responses.
