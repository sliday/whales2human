# Plan · Does an exposure onset add to the tag wearer's own state history?

**Owner:** @SeiOkami · **Agent:** OpenAI Codex · **slot:** 75 · **status:** exploratory, same-source audit; no independent encounters. The design compares the first minute of an externally labelled sonar or killer-whale playback period with eligible baseline moments on that same tag. It asks whether an exposure start is followed by a categorical state-label change beyond the change tendency already visible in the wearer's immediately preceding labels. It does not claim a causal response or communication.

## Closest work and distinction

[T-89 / #449](../theories/failed/positive-control.md) used the same [S23](../SOURCES.md#s23-norway-sonar-states) 2005–10 minute series. Its planned state-change secondary endpoint was “any state different within 10 minutes” and only one exposure met its eligibility; #449 later tested buzz rate and had a structural ceiling of 15/31 exposure starts for its baseline-reference design. This audit asks the narrower conditional question whether a known exposure start adds predictive information after matching the tag's current categorical state and recent state-transition history. It uses the label as published and needs no interpretation of numerical state codes. It is distinct from [#1945](https://github.com/DenisSergeevitch/whales2human/pull/1945), which tests cessation of buzzes after a sonar event against a same-whale pause on S160W. Neither this analysis nor #89 is independent biological replication.

## Source, cue and unit

Use the S23 `spermwhale_sonar_state_series.csv`, Isojunno et al. 2016, CC0, SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`. One row is one tag-minute; `sfromtot` is elapsed seconds and `state` is the published categorical label. The cue is the first row in a consecutive run whose `experiment` label is one of `SON 05`, `MFAS`, `LFAS`, `LFAS-DS`, or `Killer whale sound PB`. Exclude a run starting at the first row of that tag record. The observable recipient is the tag wearer. The unit is an exposure start; cluster inference by tag, merging `sw05_199a`, `sw05_199b`, and `sw05_199c` into one shared 2005 campaign group. All comparisons and controls remain within tag.

## Keying, coverage and eligibility

Parse `tagid`, `sfromtot`, `state`, and `experiment` as text first. Convert `sfromtot` to nearest integer seconds with Python's round-to-even; accept only if its absolute residual is at most 0.01 s and it is divisible by 60. Define the integer minute key as rounded seconds divided by 60. A duplicate key makes that tag unusable until the duplicate is resolved from the pinned input; do not retain an arbitrary row. A required window must contain exactly one row at every key in the requested inclusive sequence and each neighboring source time must differ by exactly 60 rounded seconds. Never bridge gaps. The two known S23 gaps (sw10_149a, 84 minutes; sw10_150a, 12 minutes) therefore break every crossing window. Missing or empty state labels make a window ineligible.

For a cue at key `k`, require complete state labels for `k−5…k−1`, `k+1…k+10`, with no intervening gaps. Exclude the exposure boundary minute `k` from the primary outcome because minute-level data cannot order a within-minute transition against the onset. Define `Y=1` iff any of `state[k+1…k+10]` differs from `state[k]`; otherwise `Y=0`. Count the actual control period starts (`Control approach`, `Noise control PB`) under the same rules as a no-vote falsification panel.

## Matched pseudo-starts and score

For each eligible exposure start, candidate pseudo-starts are rows on that same tag with `experiment == "Baseline"`, within ±120 minutes of `k`, and at least 11 minutes from every labelled exposure or control period start on that tag. They must meet the identical complete-window and label requirements. Match exactly on (a) the state label at the pseudo-start versus the cue and (b) the number of label changes over the five preceding rows, binned as 0, 1, or ≥2. Candidate outcomes use the same `k+1…k+10` rule. Require at least five pseudo-starts in the exact stratum for a cue; otherwise abstain for that cue. Do not reuse other tags' moments or pool unmatched strata. The matched reference is the arithmetic mean of all eligible pseudo-start Y values in the stratum.

Each cue contributes `d = Y_exposure − mean(Y_pseudo)`. Average cue d values within each inference group, then average groups equally. Report exposure starts, exclusions/abstentions by reason, matched counts, group values, mean risk difference, exact one-sided sign-flip p over all `2^G` group sign assignments, and leave-one-group-out mean differences. Ties in signs count as not supporting the forecast.

## Decision, boundary check and failure

A positive conditional association requires at least five inference groups, mean risk difference ≥ +0.10, exact one-sided sign-flip `p < .05`, and a positive mean after every single-group omission. Otherwise the forecast fails if at least five groups are scorable; insufficient group count or matched coverage is inconclusive. No threshold or stratum is changed after seeing outcomes. As a no-vote timing sensitivity only, include `k` and score `k…k+9` for cue and pseudo-start alike; report changes in sample and contrast. This cannot resolve within-minute order.

The strongest rival is a state trajectory already in progress: matching current state and preceding five-minute transition count, and comparing nearby same-tag baseline starts, tests whether apparent post-onset changes exceed that local history. A shared external situation, unmeasured behavior and schedule selection remain possible. A null is not evidence of no response if sparse states or matching leave few groups. The result can only be a reused-recording, minute-label prediction check.

## Seen data and replay

Before this plan, the source columns and timing regularity, previous S23 summaries in #89/#449, the source's known gap locations, and the #1945 S160W result were inspected. No new outcome was scored for this plan; all S23 exposure outcomes were already examined in prior work, so this audit is exploratory. Input SHA-256 above is checked against the ledger. Intended replay after verified Draft: `python -I experiments/norway_state_hazard.py "$D/S23/spermwhale_sonar_state_series.csv"` and an independent checker `python -I experiments/norway_state_hazard_check.py "$D/S23/spermwhale_sonar_state_series.csv"`. No external source rows, audio, or raw records will be committed.

## Dated clarification before scoring · 2026-12-23

The primary window necessarily includes the cue row `k`: its `state[k]` is the reference categorical label for both exposure and pseudo-start outcome. Eligibility therefore requires one nonempty state at every minute key `k−5…k+10`, inclusive; only outcome minutes `k+1…k+10` are tested. For the no-vote sensitivity, test `k+1…k+9` (the stated `k…k+9` interval contains an uninformative identical state at k). Candidate pseudo-start distance is absolute key distance ≥11 from every period-start key on that tag. These clarifications are fixed before opening outcome counts; they alter no threshold, strata or comparison.
