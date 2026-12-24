# Can removing a losing rival change the name issued?

Exploratory after [#2198](https://github.com/DenisSergeevitch/whales2human/pull/2198)
and [#2221](https://github.com/DenisSergeevitch/whales2human/pull/2221).
#2207 dropped individual PCM components. #2210 and #2211 retained
the gallery while changing training pairs. The local gallerycompetition
audit withheld multiple passes. Here remove an entire nontrue label,
holding each chronological query fixed. Baseline outcomes are known.

## Support and stages

Replay all 144 natural and 305 masked chronological queries. Masks
already remove every past component touching the hidden name. For
each original gallery name except the recorded query label, delete
that name. Exclusions use the label only for stress sampling. Never
select a favorable deletion. Preserve the same remaining roster and
both cross-date classes across stages or report unsupported. Metadata
give 559 natural and 1,030 masked deletion trials. Primary subset
deletes a label other than the original forced winner (488 and 837).
Report removal of the winner separately.

1. Delete the candidate score only. This must preserve every surviving
unique first choice and its original .80 decision.
2. Keep the verifier fixed. Also remove every reference clip in a
PCM component touching the deleted name. Recompute weighted gallery
means on survivors. Record collateral clips and dates.
3. Refit the entire #2198 verifier on exactly that remaining gallery.
Compare with each preceding stage on identical queries. This measures
training sensitivity, including scaling, reweighting and sample size.

Verify original scores and .80 calls. Count switches between surviving
leaders, thresholds crossed without a switch, hit losses and gains,
new and resolved enrolled mistakes, issues on naturally absent and
masked probes, explicit hold-to-error and error-to-hold changes and
wrong-name changes. Separately replay #2221 all-prior binary replacement
on the selected top two, holding the first-stage .80 gate fixed at
each stage. Verify intact pair decisions. Report the subset retaining
both original leaders as a control for mechanical runner-up changes.

Show all opportunities and affected distinct clips, by test date,
dropped name and switched pair. Repeat excluding changes within
5560/5561, omit each test date from totals and identify trials with
no collateral reference removal. Count repeated masks and reversed
deletion orders as dependent, including how many final galleries
repeat. No operating rule, new threshold or biological attribution.
