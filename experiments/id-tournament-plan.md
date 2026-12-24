# Can beating every enrolled rival replace the first ranking?

Exploratory after [#2221](https://github.com/DenisSergeevitch/whales2human/pull/2221)
reranked only the verifier's first two candidates. #1414 chose pairs
in advance. #1407 used one-vs-rest and #1538 verified cross-date
similarity. Here let all binary comparisons vote without a verifier
shortlist. Existing results on all these clips are known.

## Frozen panel and rule

Use the #2198 natural schedule (132 enrolled and 12 new arrivals) and
separately 161 enrolled, 132 hidden and 12 naturally absent under
single masks. Remove all prior PCM components touching the hidden name.
Expect three to five candidates per fold. Preserve every query.

For each pair fit #2221 all-prior logistic regression on 40 features.
Weight names equally, dates within name, PCM components within name
and day, then clips within cell. Normalize to training clip count.
Verify every corresponding #2221 probability. A candidate must win
strictly against every other name to issue. Count ties, trials with
a directed three-cycle, total cyclic triples and absence of an
undefeated winner separately. Cycles among losers need not prevent
an issue. No confidence threshold on tournament winners.

## Controls

Within each date and mask pool all queries and match the number of
issues. Compare with standard multinomial logistic regression on all
names using the same weighting hierarchy, weighted standardization,
L2 C=1, lbfgs with intercept, tol 1e-9 and 2000 iterations. Use the
maximum probability for ranking. Compare #2221 all-prior replacement
and original winner, both ranked by original verifier top score.
Also compare all four at the smaller of tournament and original .80
volumes per fold. Rank undefeated winners by weakest win probability.
Resolve cutoff ties by clip index and class ties for the multinomial
by ascending name. Report ties. Matched volumes require whole batches.

Show hits, wrong enrolled, hidden and naturally absent issues,
abstentions, coverage and transitions relative to #2221. Report dates,
test-date omissions and the subset outside the original 5560/5561
shortlist, rematching within that subset. Also report folds lacking
at least one of the two names. Require fewer hidden issues with no
extra enrolled errors and no fewer hits than both multinomial and
#2221 at tournament volume overall and omitting each test date to
consider the approach promising. Examine whether formerly excluded
true names can return. No biological attribution, independent test
or significance claim from repeated queries, masks or shared PCM.
