# Which part of an archive update changes an identification?

Exploratory after [#2143](https://github.com/DenisSergeevitch/whales2human/pull/2143)
observed 21 to 20 false issues on consecutive past galleries and 1 to
20 for the Feb 1 update on all later queries. That analysis and
[#1538 transfer](id-verifier-transfer.md) refreshed both reference
clips and scorer together. Cross old and updated fits with old and
updated references on identical queries. A fit includes weighted
scaling and logistic coefficients. Keep #1538 features, unique winner,
equal reference-date averaging and .80 threshold unchanged.

Primary: latest two adjacent strictly earlier galleries on each of
six 2005 query dates from Feb 2. Remove each target ID in turn before
either fit and from all references. Same 115 missing queries, 157
repeated common controls and four arrivals as #2143. Report all four
cells and paired changes along both paths including new and prevented
false issues and lost and gained correct answers. Compare frozen old
fit on updated references with fully updated. Require fewer false
issues overall and dropping each test date, no fewer correct retained
hits, <=10% missing issues, >=25% retained hits and >=90% known
precision to prefer freezing. Report old fit vs updated fit at equal
answer count per date and hidden ID on updated references. Take highest
winning scores across missing and common controls together up to the
smaller count above threshold, split exact ties fractionally. This is
a batch diagnostic. Keep arrivals separate.

Secondary: repeat the four cells for every adjacent earlier prefix
starting after two training dates to isolate Feb 1 versus other updates.
These comparisons repeat queries. Show date and update omissions.
Separately score [#1538 transfer](id-verifier-transfer.md)'s 13 outsider
clips on Feb 15 2007 on each channel for every adjacent gallery growth
step from the initial two 2005 dates, with no artificial deletion.
Report each step without pooling, including one representative per
audio component (lowest clip index), and compare freezing at the initial
fit versus full refitting on the final references. No new caller truth,
no known controls in 2007, no threshold search.
