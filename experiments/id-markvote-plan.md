# Does unanimous component deletion improve high-confidence pair agreement?

#2320 held the fit fixed when removing earlier gallery dates. #2217
omitted dates from verifier fitting alone. #2207 removed components
on held dates for a different verifier decision, #2130 tested another
classifier. Markinfluence examined January 23 components on natural
reranks. This checks every historical block with both #2221 stages
refitted, and requires stability of the original .80 agreement call.

- Reproduce all 144 natural and 305 masked #2221 decisions and scores.
  Keep original query features and chronological masks. For each
  remaining historical #2141 PCM component remove every member
  from training and scoring. Refit both stages using remaining
  clips and the same weights, thresholds and full prior dates.
- Abstain in a variant without both verifier classes, a unique
  ranking of the first two, either of the original top two names,
  or an unambiguous direct comparison. Recompute the top two and
  direct choice otherwise. A different second name is allowed.
  Missing all history for an original contender is loss of support.
  Losing one of multiple dates is recorded separately.
- Retain a baseline .80 plus agreement call only if every deletion
  yields the same issued label. A failed variant is never ignored.
  Separately count changes of baseline leading name, pair, direct
  decision, threshold status and support on every query. Summarize
  model and pair support even for initially withheld queries.
- Among baseline gate calls compare the same number per date ×
  mask by original verifier score or original top-minus-second gap.
  Pool known and unavailable statuses before ranking. Break ties by
  smaller clip number and disclose boundary ties. Report correct,
  wrong known, new or hidden calls, losses, date exclusions and label
  concentration. The quotas are retrospective. Masks and deletion
  replicates share evidence. No inference about biological identity.
