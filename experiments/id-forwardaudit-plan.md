# Can adding one earlier day induce a false name on the same future clip?

[Transfer](id-verifier-transfer.md) evaluated the latest gallery and
naturally missing names. [#1538](id-verifier.md) withheld one name
using both earlier and later dates. Here compare adjacent past-only
galleries on identical deliberately hidden labels and queries.

Freeze #1538 full features, pair fit, averaging and .80 threshold.
For every labelled S01/S07 date in 2005 with at least three earlier
dates, use each actual test ID in turn as hidden. Remove all its clips
before fitting either gallery. Compare all earlier dates except the
last to all earlier dates. Use only folds with both pair classes at
both fits. Count hidden false names even if the hidden ID had no
examples before removal. Flag that case separately. Retained controls
are the other queries on that date with their labels present in both
galleries. Report other arrivals separately without treating them as
retained. Do not retry abstentions.

Primary outcome is newly issued minus prevented hidden false names,
paired by clip. Show changes of wrong name separately, retained hits
gained and lost, wrong names, per-date and per-label results and
omit each query date. Require a positive net overall and on each date
omission for a stable increase. Also average signs as rates within
label and query date then across dates within label and equally
across labels. These contrasts are descriptive on reused data.

Secondary stress test uses every adjacent pair of earlier prefixes
starting from two dates on the same future queries. Report changes by
update, and omission of each update and test date, keeping repeated
queries separate from primary results. Only Feb 1 introduces a new
ID (5130) after the initial two dates. For that update also refit
using only the extra clips of previously enrolled IDs, then add 5130.
Compare on the same hidden cases and common retained controls. Report
when one step adds no clips after deletion. Do not infer general
effects of new enrollment from this single historical event.

## Diagnostic after observing a +25 and −6 split on Feb 1

Reverse the order on this single update. Add the previously unseen ID
before updating returning IDs and refit each time. Count pooled
paired changes, by hidden label, under both orders to reveal interactions.
