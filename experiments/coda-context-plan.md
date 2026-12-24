# Plan: where does the information about the next coda come from?

Written on 22 December 2026 before any score was computed. Owner @crimeacs, with Claude (Opus 5.6, Claude Code). **Exploratory**: every date here has been scored in this repository before for other questions. We looked at the table's columns, the label frequencies and the number of codas per tag, not at transitions between codas.

## The claim we are examining

[Sharma et al. 2024 (WhaleLM)](https://doi.org/10.1101/2024.10.31.621071) predict the next coda in an exchange with a neural network. Contexts of six or fewer codas were up to 20.6% worse in perplexity than long ones, shuffling the context cost up to 22.7%, and "n-gram models perform nearly as well as recurrent models". They conclude that production depends on the preceding eight codas, "including not only codas produced by the vocalizing whale, but also those produced by conspecifics". The main text reports no comparison that removes the other whales' codas.

Our competing explanation: **a whale mostly repeats itself.** When two whales alternate, the caller's own last coda sits two or more steps back, so a longer shared context helps by reaching it. Then neither long-range order nor the partner is needed.

## Data and units

[S19A](../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. One tag per date, the one with most codas (14 dates). Drop codas with more than 10 clicks, as WhaleLM does, and rows without a positive duration, type, start or local role. Within `(Tag, REC)`, sort by start. An exchange breaks where consecutive starts are more than 30 s apart.

- **Token:** `guy_coda_type` joined with one of five duration bins, equal-frequency edges fitted on training dates.
- **Prediction time:** the start of the target coda. Its caller is given. Only codas that ended by then may enter.
- **Own** = the same local role. **Partner** = any other role in the exchange. Roles are annotations, not verified animals, and a partner's coda in the record is not proof that the caller heard it.
- **Sample A:** targets with at least one completed own coda and one completed coda by anyone in the exchange.
- **Sample B:** targets in A that also have a completed partner coda, and a partner coda that starts after the target ends in the same exchange. Used for every partner comparison.

## Forecasts

Each forecast is a weighted mixture of simple count-based experts. Weights are fitted by EM on training dates only, with each training date's experts counted without that date.

- `G`: smoothed token frequencies.
- Last coda by **anyone**: repeat it; and what follows it in training.
- **Own** last coda: repeat it; and what follows it in training.
- **Own** bag: frequencies among the caller's last eight codas, order ignored.
- **Own** second order: what follows the caller's last two codas in training.
- **Partner**: repeat the partner's last coda; what the other role produced after it in training; and frequencies among the partner's last eight.

Steps: `base` = G. `anyone` = G + last by anyone. `own1` = G + own last. `own8` = own1 + own bag. `own8+order` = own8 + own second order. `bag` = G + own bag alone. `own8+partner` = own8 + partner. `own8+future` = own8 + the same partner experts built from the partner codas that start **after** the target ends, which the caller cannot have heard.

## Score and decisions

Bits per coda on held-out dates, one date out at a time, dates weighted equally, dates with fewer than 10 targets reported but not averaged. Intervals: 10,000 resamples of dates.

1. **Partner (primary), sample B.** Partner information is supported only if `own8+partner` beats `own8` by at least 0.05 bits, the 95% interval excludes zero, at least 70% of dates improve, and it beats `own8+future` with an interval that excludes zero. Otherwise not supported.
2. **Own last coda, sample A.** Our explanation predicts `own1` beats `anyone`, with an interval that excludes zero.
3. **Memory, sample A.** Gain of `own8` over `own1`.
4. **Order beyond the last coda, sample A.** Gain of `own8+order` over `own8`.

**Sensitivity**, reported whatever it shows: type alone as token; tag wearer as caller (`Focal` = 1); without the largest date; targets that differ from the caller's last token.

**Planted signal:** in sample B, replace a random 5%, 10% and 20% of targets by the partner's last token and rerun the primary comparison, to state what size of copying this test could have seen.

An independent second implementation must agree on every main number within 0.001 bits.

## What this cannot show

A gain from partner codas could still be shared state. No gain does not mean whales do not listen: it limits what this annotation table can reveal about coda form, and says nothing about timing or movement. This is a different model, token and cleaned table from WhaleLM, so absolute perplexities are not comparable.
