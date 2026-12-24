# Mirror-rhythm plan: does a listener reverse the coda it just heard?

**Status: frozen before computing any between-coda rhythm score.** This is an
exploratory test on previously studied recordings, not independent biological
replication. No coda pair has been selected or scored for this question.

## Hypothesis and competing explanations

After a non-overlapping coda from another local role (A), the presumed tag
wearer's next coda (B) has its click intervals in the **reverse order** of A's.
A long final gap in A would therefore become a long opening gap in B.

The alternatives are:

- **Forward copying:** B resembles A in the original order.
- **Personal habit:** B resembles its own preceding coda regardless of A.
- **Shared session:** any recent coda from the same local role and recording
  predicts B as well as the actual A, because the whole exchange shares tempo,
  rhythm and annotation choices.

A mirror response must beat all three. A general tendency to repeat a coda
type does not predict a mirror advantage. A palindromic A cannot distinguish
forward from reversed copying and is excluded before scoring.

This differs from PR #12, whose time mirror exchanges past and future codas to
control causal direction. Here the intervals **within A** are reversed. It also
differs from coda-type, duration and tempo forecasts: the outcome is the
ordered, duration-normalized rhythm shape.

## Events and information available at prediction time

Use one predetermined tag per S01 development date: sw106a, sw114b, sw119a,
sw061b, sw078a, sw085a and sw090a. Use sw103a on 12 April 2016 in S19A as the
separate, already studied transfer panel.

1. A has local role other than 1; B has role 1. Roles are recorder-local, not
   verified individual identities.
2. A and B are in the same REC. A ends before B starts, with a gap of at least
   0.25 s and at most 5 s. There is no coda start by any role between A's end
   and B's start. Overlapping A/B exchanges are excluded.
3. B's previous role-1 coda ended before A started and at most 30 s before A
   started. It supplies the personal-history template.
4. A, B and the previous B each contain 4–12 clicks, positive intervals, and a
   total span of 0.1–8 s. Every interval is 0.004–2 s.
5. At A's last click, freeze A, the previous B and all decoys. The outcome is
   B's complete normalized rhythm. A later mark never determines eligibility.
6. Exclude A when its forward and reversed templates have RMS separation below
   0.02; these codas cannot answer the directional question.

Each B can be scored once. A coda may not serve as both A and B in the primary
sample. If a chain would reuse one, keep the earliest exchange and record the
later exclusion. Count all exclusions in order.

## Fixed rhythm representation

For clicks at relative times `t[0] ... t[n-1]`, let `C(u)` be the piecewise
linear elapsed time at fractional click index `u`, with `C(0)=0` and
`C(n-1)=t[n-1]-t[0]`. Sample three interior positions:

```
S_j = C((n-1) * j/4) / (t[n-1]-t[0]),   j = 1,2,3.
```

This vector is invariant to coda duration and click count. Its reversal is
`R(S) = (1-S_3, 1-S_2, 1-S_1)`. Error between two shapes is the mean squared
error of their three coordinates. No parameter is fitted to whale outcomes.

For each exchange compute:

- `E_H`: B versus its previous role-1 coda;
- `E_F`: B versus A forward;
- `E_R`: B versus A reversed;
- `E_D`: mean error of B versus the reversed forms of all eligible decoys.

Decoys are codas from A's role in the same REC that end before A starts, pass
the same coda limits, differ from A's click count by at most one, and have a
span within a factor of two of A's. Take at most the ten most recent. Require
at least two. Decoys preserve local role, session and approximate availability
without being the coda immediately answered.

Average errors within each date, then give informative dates equal weight.
Report individual exchanges and every decoy count. Do not pool clicks as
independent observations.

## Decision frozen before scoring

The three equal-date gains are `E_F-E_R` (mirror direction), `E_H-E_R`
(beyond personal history) and `E_D-E_R` (actual-cue specificity). The combined
contrast is their mean.

A **candidate mirror result** requires all of the following:

- at least 40 scored exchanges on at least six S01 dates;
- all three gains positive, with the combined contrast positive on every
  informative S01 date (an exact two-sided date sign-flip tail at most .05);
- the combined gain remains positive after deleting each date in turn;
- at least five S19A exchanges and positive S19A combined contrast.

If the mirror loses to forward copying or to decoys, or the combined S01
contrast is not positive, **retire this mirror rule**. If coverage or date
support is below the floors, the result is **inconclusive**, not a success.
A result that passes some but not all comparisons is unresolved; no component
may be dropped to rescue it. S19A direction alone cannot establish replication.

The strongest remaining rival is shared annotation or caller assignment. Even
a passing score would not establish hearing, intention, a word or a meaning.
Role 1 is the presumed wearer; reception at the animal and direct paths remain
unverified. Missing annotations are not silence.

## Verification and reproducibility

Planned commands:

```sh
python3 -I experiments/mirror_rhythm.py --self-test
python3 -I experiments/mirror_rhythm.py \
  --dominica "$D/S01/sperm-whale-dialogues.csv" \
  --retagged "$D/S19A/retag.csv" --details
```

The scorer will print source hashes, eligibility counts, per-date errors and
gains, leave-one-date-out ranges, abstentions and source row locators. Synthetic
checks must give a positive contrast for planted reversed replies, no mirror
contrast for planted forward replies or shared drift, and abstain on exact
palindromes. A second implementation will reconstruct every scored exchange
from the CSVs and compare row keys, decoy sets and errors.

Inputs are S01 revision 7228c8e, SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`,
and S19A revision aab40e2, SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Original researchers and terms are recorded in SOURCES.md. Raw CSVs stay outside
the public tree. S01, S19A and their aggregate outcomes in other experiments
were already known; only the mirror-rhythm comparison is new. No threshold will
be changed after seeing the scores.
