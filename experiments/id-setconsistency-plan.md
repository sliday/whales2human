# Does maximizing partition confidence recover a missed seven-mark set?

[#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167)
ranked fixed inputs. [#2173](https://github.com/DenisSergeevitch/whales2human/pull/2173)
named groups supplied via the two fixed gates.
[#2180](https://github.com/DenisSergeevitch/whales2human/pull/2180)
reranked individual peaks. [#2183](https://github.com/DenisSergeevitch/whales2human/pull/2183)
counted feasible alternatives but scored only its first proposal.
Here choose among multiple complete sets by frozen acoustic confidence,
measuring how often the search itself creates false proposals.
The top-ten ceiling of 11/35 doubles and first-set outcomes are known.

## Frozen comparison

Keep all 67 components, including the two with no admissible sets.
Rebuild the 14 candidate peaks >88 samples apart, subsets of seven
separated by >441 samples, past penalty and tie order from #2183.
Take up to ten sets in descending objective order. Reproduce the first
set positions, spectral masks, both logistic probabilities and decisions
and verify the first fully matched rank against #2183 before comparison.

Run each full #2167 model independently, scoring all sets with its
original training scaling and coefficients. Pick the maximum, breaking
ties by original rank. Compare with the first set using the unchanged
inclusive cutoff in both cases. No consensus, refitting, extra features
or threshold changes. Use #2175 raw cuts and the identical within-window
permutation for every candidate. A mark matches within 88 samples.
Always record the best partition mask up to label exchange, even when
the gate withholds it. A correct proposal requires a full set, exactly
two reference rows and an exact split with fractional tie credit.

Report matched marks, full sets, full doubles, correct masks on full
doubles before abstention, issued exact, errors and single-row calls.
Show retained, lost and gained correct proposals and newly issued
single splits, per date and omitting each date. Compare at the original
proposal count by taking highest maximized scores globally and within
date with fractional boundary ties. These are retrospective diagnostics.
As a negative control remove every fully matching set among the ten
for each double with at least one such set, do not replenish, and
count substitute issues. No reference information enters ordinary
selection. The masked control uses truth and cannot serve as a gate.

For each model require at least three extra complete doubles, at least
two additional correct issues, no net increase in single-row calls,
no more than 10% proposal errors, positive correct gains after each
date omission and at both matched budgets. Report failures and the
known bounds. Candidate sets and dates are dependent, with supplied
count and rough endpoints, acoustically selected anchors and no
verified caller identities or independent detection ground truth.
