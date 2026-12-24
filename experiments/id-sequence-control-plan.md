# Does recording date explain the oracle gain?

After seeing +6.96 points for known triples, hold those exact queries
fixed. Replace same-label grouping by all same-date triples with
distinct components. Also select the two nearest companions using
Euclidean distance on four costs, breaking ties by clip number.
Choose the nearest first then the nearest remaining distinct component.
Use no test labels for selection. Recompute distances with three costs
after masking the query label. Compare both controls on forced hits,
selective hits, wrong and masked calls. Show both companion labels
correct and the natural absences on the same eligible subset. These
are offline diagnostics using the full day. A useful blind rule
should beat single by five points on equal-date forced hits, retain
selective hits and reduce masked errors. No new validation set.
