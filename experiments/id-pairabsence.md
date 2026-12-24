# Enlarged radii account for 23 of 25 hidden-name shape errors

[Plan 2a9bb11ec](id-pairabsence-plan.md) · [Code](id_pairabsence.py) · [Rival distances](id-pairabsence-radii.csv) · [Per-call comparisons](id-pairabsence-events.csv) · [Date and name totals](id-pairabsence-summary.csv)

All 67 repeat-name queries in J 1+1+3 have three remaining candidates.
Deleting the true template while retaining the original #2333 radii
leaves **2/67 false shape offers**. Recomputing radii raises that to
**25/67**. Duration rises from zero to 6/67. Every issued name is
wrong by construction. The original four-name gate also gave two
shape errors, zero duration errors and no hits.

| Hidden ID | Date | Calls | Shape fixed → revised | Duration fixed → revised |
|---|---|---:|---:|---:|
| 5987 | 2014-04-24 | 19 | 0 → 12 | 0 → 0 |
| 5981 | 2015-04-10 | 25 | 2 → 4 | 0 → 2 |
| 5987 | 2016-05-12 | 9 | 0 → 6 | 0 → 0 |
| 5981 | 2016-05-13 | 14 | 0 → 3 | 0 → 4 |

For hidden 5987 the shape radius of 5979 expands 8.03 times
(0.00272 to 0.02183). It absorbs all 18 extra errors. For hidden
5981 the radius of 5978 expands 4.90 times and adds five. The two
original errors for 5981 fall inside the initial radii of 5979 and
5987, one each. Of 23 added offers, 16 already had the same nearest
name before removal. Seven required a change of nearest name as
well as radius growth. All six added duration errors retain their
nearest name, 5978. On the separate 37 calls of 5979 the three
conditions agree with no shape offers and one wrong duration offer.

## Why the fixed result must agree

If a query is strictly inside half the original nearest-rival
distance of a surviving template, the triangle inequality makes
that template closer than every original rival, including the
deleted one. Conversely an original wrong offer survives deletion.
The script checks this equality and excludes numerical ties.
The diagnostic requires the withheld template and supplies no
operational threshold for an unseen animal.

These are reused [S01](../SOURCES.md#s01-dominica-dialogues) catalogue
labels from Gero and colleagues. No natural missing J label was
available on the late dates. The exercise quantifies dependence
on roster geometry and cannot establish caller identity.

Run `python3 -IB experiments/id_pairabsence.py ../inputs`.
