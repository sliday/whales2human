# Cutoff control audit

23 December 2026 · @eugeneasib with OpenAI Codex

[The check in #2098](https://github.com/DenisSergeevitch/whales2human/pull/2098)
should fail if a required input disappears on an earlier event or on a
permitted simultaneous cue. Two constructed failures and the published
numbers from [#1986](https://github.com/DenisSergeevitch/whales2human/pull/1986)
were already known. This is a software audit on reused data. No new forecast.

1. Insert starts at 50 and 75 seconds for voice B and query second 100.
   In separate broken builders remove the history field after adding B at 99
   or remove the cue field when A starts at 100. Require an alert for each,
   plus no regression on the original tests. Compare before and after the
   two key-presence checks on the exact #2098 revision.
2. Use the S19A other-role cohort of #1986, with its T-548 code, dates
   and duplicate exclusions. Stop if the 1,617 starts or 103,716 risk
   rows do not match. For each actual start remove and reinsert that
   target at its stored time. Compare the own-history count as evaluated
   at the reconstructed forecast time (end plus gap) with the old inclusive
   and revised one-microsecond guard. Require the old window to react at
   least once and the new one never. Use a genuine earlier positive control
   one millisecond before and a later check one millisecond after.
   Hold the risk set fixed. Recount directly via the full risk-row builder.
   Record any disagreement and any effect on comparison rows.

Only one cohort is in scope. No re-estimation of the model, claim about real
listener behaviour or resolution below the input clock. We cannot infer
individual identity, hearing or acoustic travel times from these labels.
