# Does an advantage over rivals inside the same fit make scores comparable?

Exploratory reuse of [#2211](https://github.com/DenisSergeevitch/whales2human/pull/2211).
Its separate raw scores gave 87 missing issues and 101 multiple passes.
#1754 compared unfamiliar candidates with one common fit. #2148
compared overlapping tracks to one reference. Here compare references
on one query within each fit, then compare the four resulting margins.
Raw outcomes familiar. No margin results inspected.

## Choices

Use every #2211 trial and probe in each population separately (583,
then 321 after excluding mixed components). For model excluding
candidate c, take its score for c minus its strongest other candidate
score under that same fit. Select the unique maximum across these
four signed values. For comparison compute the same margins within
the intact shared fit, the shared raw scores and the four raw scores
from their respective excluded fits. No other transform or cutoff.

First report forced name accuracy on all enrolled trials before
thresholds. For diagnosis only retain unique maxima even if all
margins are nonpositive. Record ties as unsupported. Compare both
margins and both raw choices on the same queries and report paired
gains and losses. Separately require the maximum margin to be
strictly positive for any margin-based issue. Count none, one or
multiple positive margins on enrolled and missing trials. Show
how many correct and wrong choices the refusal removes. Raw
choices need only a unique maximum for ranking.

## Equal volume

Use #2211 shared .80 quotas per date and omitted label across
statuses. Recheck both original raw rankings at those budgets.
Never issue an unsupported choice to fill a quota. Report all
shortfalls and also compare at the common minimum of the original
quota and all four supported counts per fold. Order by descending
chosen score or margin then smaller clip index for boundary ties.
At common volume, apply the separate margin's selected trial set
to the other forced choices and conversely apply each other set to
the separate margin's forced choices to separate ranking and choice.
Flag nonpositive forced diagnostics. No query labels used in decisions.

Report hits, enrolled errors, missing issues and abstentions per date,
date omissions and winning name. Require more forced hits than the
separate raw choice and fewer missing issues with no fewer hits
and no more enrolled errors than all three comparisons at common
volume, overall and after every date omission, and in the pooled
unmixed subset. Report failures, especially quota loss. A batch
ranking over artificial omissions and dependent trials cannot verify
identity or establish an operational confidence threshold.
