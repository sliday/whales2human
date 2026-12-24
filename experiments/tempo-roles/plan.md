# Does a recording rank carry from the focal role to other roles?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory

[The file tempo comparison](https://github.com/DenisSergeevitch/whales2human/pull/1882) ranks two recordings within a form, then asks if a second form agrees. If a shared context changes timing across roles, a form from the annotated focal role and another form from outside that role should also rank the files alike. An effect restricted to a single role could instead reflect individual pace or caller mixture. This is a comparison of completed excerpts, with no claim about reply order. [#269](../../theories/current/tempo-following.md) asked about short-lag replies. [#1899](https://github.com/DenisSergeevitch/whales2human/pull/1899) did not split each recording by role.

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), fieldwork by the Dominica Sperm Whale Project. Use the retagged table at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93 in S19A/roles.csv, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. The data licence is unclear. Link only. Verify the bytes first.

Use all 14 deployment dates. Group by the year and day encoded by the following list. In 2014 use sw106a, sw114b, sw119a. In 2015 use sw061b, sw078a, sw085a, sw090a, sw091b, sw097a, sw100b. In 2016 use sw103a, sw115b, sw133b, sw134a. These have the most rows per date before filtering, with alphabetical tie-breaking. Keep only this tag each day, including the unidentified group sw103a. Do not combine views, catalogues or reannotations. Require an exact REC, Tag and Unit, nonempty guy_coda_type, 3 to 10 clicks and positive finite first nClicks−1 gaps. Round each gap in seconds to 10⁻⁷, ties to even, before screening positivity and summing. Remove **every** copy of a repeated complete gap vector within a selected tag. Group by date, tag and recorded unit. Compare different REC excerpts within the group. Use the exact supplied type and count together for a form. These are excerpts on one recorder. Distinct recording sessions, independent type assignment, caller identity and reception are not established.

## Role screen

For this study exclude sw133b completely because of missing Focal. No replacement in the main test. After duplicate screening use only Focal 1 with Whale 1 or Focal 0 with Whale greater than 1. The outside pool may mix callers. As a sensitivity use only Whale 2 as the outside label, without claiming an enduring identity. For a second sensitivity drop all days represented by multiple tags in S19A to avoid disputed cross-tag credits. All are local annotation roles. A recording clock, echoes, propagation, a shared repertoire or timing-dependent classification could produce a match. A role does not identify a recipient.

## Rule

Within each available tag and each unordered pair of distinct REC excerpts, find all forms shared between the two focal subsets, and separately those shared between the two nonfocal subsets. For each ordered choice of one focal form and one **different** outside form compare the direction of the two within-form median span changes. One occurrence suffices in each cell. Use the average of the middle two for an even count. Score one for agreement, zero for disagreement, half for either tie. Compare to the independent random-direction expectation of 50%. Repeat with different numbers of clicks.

As a control on **matched** opportunities require the outside form also in the two focal subsets. Replace its outside durations by its focal durations while preserving the focal anchor, file pair and both form labels. Report cross-role and within-focal agreement and their difference on exactly this set. Distinct opportunities can reuse a coda, a form or a recorder. No independent trial count is inferred. A cross-role advantage does not establish imitation.

Use the parent weights (mean over form choices per file pair, then pairs per date and dates equally). Also show the mean of file pairs and the pooled opportunity rate. Repeat replacing within-cell medians by arithmetic means. The cross-role prediction uses the median date estimate, ≥55% overall, >50% for different counts and both >50% after deleting any one date. Require ten contributing dates in the main set and five with different counts. Miss the overall or different-count threshold with support and the prediction fails. A deletion failure alone or insufficient data leaves it open. Neither the matched control nor any alternative can rescue a failed primary. Give case counts, dependence on dates and a separate calculation.

The tag dates are disjoint from the two parent tests. They are reused in other research, including a concurrent comparison of recording weights on these same tags. Both plans were set before scoring these new contrasts. Schemas, tag coverage, existing scores and related work were seen. The role result and the weighting result do not count as two replications. No tuning, no independent clock or hydrophone localization.

Run from the repository root with Python 3.11 or later and external data root D.

```sh
python3 -I experiments/tempo-roles/run.py "$D/S19A/roles.csv"
python3 -I experiments/tempo-roles/check.py "$D/S19A/roles.csv"
```
