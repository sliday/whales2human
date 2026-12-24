# Does actual pairing add information after fixing day and names?

Local exploratory check after pairday (f628fbd32) reported 12/12
shape matches. Contextpairs enumerated all paired singles and
pairreplicate permuted whole name blocks. Here keep labels fixed
and re-pair only the linked calls. No new recordings or searches
for better cutoffs.

Use pairday historical block IDs with id-sequence component labels
and the S07 line map. Verify unique calls, ordered labels, dates
and published decisions. Use the same S01 F five-click 1+1+3
positive four-digit calls with positive duration and gaps at four
decimals and all same-date gap copies removed. Compute templates
from daily means of gap shares and recorded duration, averaging
strictly previous dates equally. Keep just the two candidates and
score lower paired squared cost with half credit within 1e-12.

Orient by ascending name, holding the first label's calls fixed.
Enumerate every permutation of the second label's calls separately
within date and unordered name pair, including observed. Use the
product for total paired credits and exact conditional inclusive
tails. Report expected hits, range, counts of movable events and
events whose score can change. Also show the clear-window subset
re-permuted internally. As a sensitivity preserve original ordering
by splitting strata by earlier clip label. A constant score cannot
support a pairing effect. Shared calls and days limit inference.

Separately remove every linked target from its own date's query
pool and cross all remaining eligible S01 calls of those two names
on that day. Retain the same earlier templates, including any earlier
linked references. Report empty strata explicitly. No assumption of
a shared channel for rematched or other calls.

Run `python3 -IB experiments/id_pairshuffle.py ../inputs experiments`.
