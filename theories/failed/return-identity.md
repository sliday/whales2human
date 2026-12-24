# T-1170 · Does a long pause help predict what a returning voice will produce?

[@embriodead, PR #1170](https://github.com/DenisSergeevitch/whales2human/pull/1170)
with Codex · [Plan](../../experiments/return-identity-plan.md) ·
[Full results and replay](../../experiments/return-identity-results.md)

**Retire two specific predictions on these annotations.** At the
first click of an observed return, knowing that ten to sixty seconds
had elapsed since the same local role's last start did not reliably
improve forecasts of the returning series.

We first expected a higher proportion of the 1+1+3 rhythm after a
longer absence from the marked exchange. Matching recording, role
and the two previous rhythm indicators gave a difference of −7.89
percentage points on ten dates. The six later dates contributed
only ten matched long returns on four dates, all four contrasts zero.

A second possibility emerged after inspecting those results. Perhaps
the returning role was less likely to repeat **any** count. The early
raw rates looked promising, 98/156 long versus 669/830 short. Later
they were 11/14 versus 161/201. We fixed a forecast that halves
repeat odds after a long pause, accounting for B's previous count,
its repetition history and agreement with the latest completed
intervening series. Equal-date Brier error rose from .1430 to .1442
early and .1289 to .1373 later. Pooling early returns reversed the
verdict, with 97 of 156 from one day.

The rule helped on [both May dates](../../SOURCES.md#s04-may-recordings)
and [one EC2 day](../../SOURCES.md#s19a-retagged-deployment). Those
37 long returns deserve a follow-up. Test the unchanged forecast
with independently located callers, measured behavior before the
return and verified coverage on new dates. We cannot establish
which whale heard the other, why it resumed, or what the rhythm means.

Related work covers [audience size](../current/audience-identity.md),
[overlap](../current/overlap-repeat.md) and [regional rhythm
copying](regional-rhythm.md). Here the series from another role
is required in both pause classes.
