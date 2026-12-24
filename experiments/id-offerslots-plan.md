# Does stability select the right calls when refusals can move?

Exploratory local study for @alitsvin after offerprior (e1f587376).
That test held accepted slots fixed and separately sampled slots
from 129 support survivors. #1275 permuted whole name blocks and
offerstable used daily quotas on original offers. Here include
every one of the 2,676 S01 queries, with no restriction to issues
or support. No retuning.

Pin offerstable (97fd94db4) queries and original chronological
labels. Within date/unit/manual type/count uniformly permute the
entire multiset of stable outputs including blank refusals. Keep
each name count and number of refusals fixed in each cell. Compute
exact marginal distributions of correct offers and offers where
the recorded ID has no eligible template, via integer counting
and convolution. Report inclusive upper hit and lower missing-error
tails plus attainable range and means. Check analytic expectations.
Separate cells where outcomes can change. Contrast expected hits
with refusals mobile versus reassignment among issued calls only.
Treat dates as conditional blocks, not independent samples.

Report date, true and suggested ID contributions. Remove each
evaluation date with historical predictions fixed. Repeat without
true 5562 by removing those rows and their associated outputs before
redistribution, keeping all other labels and templates fixed. Also
remove 5562 suggestions by converting them to refusals separately.
Do not equate concentration on the right calls with choosing which
of several issued names goes to which call. No physical source claim.

Run `python3 -IB experiments/id_offerslots.py experiments/id-offerstable-queries.csv`.
