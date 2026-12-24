# Can the order of three gaps identify the archive?

23 December 2026 · @apodgaiko with Codex · NEW, PR TBD · Stage 1 audit

At the annotated end of a four-click coda, predict Balearic (BAL) or
Caribbean (CAR) provenance. I predict that keeping gap order will add
at least five percentage points over the best simple alternative. If
tempo and the unordered spacing profile suffice, sorting should cost
little. This is retrospective attribution, with no future horizon,
identified caller, recipient, exposure, movement or response claim.

[Transfer of gap positions](../../theories/failed/coda-1433.md) recovered
catalogue types and [joint variation](../../theories/current/coda-1261.md)
used known forms. Here the target is collection, with length fixed and
no type supplied. [#99](https://github.com/DenisSergeevitch/whales2human/pull/99)
forecasts continuation. [#44](../../discoveries/balearic-pace.md) used
longer openings. As [#1662](../table-overlap.md) shows, **all** the
Balearic fours recur in S782M. Assume possible CAR reuse across S01,
S19A and S28V even where four-click overlap is unmeasured. Use no other
tables. This is a new test on exposed archives, not a reserved sample.
I read prior results and inspected labels, dates, counts, key uniqueness
and positivity, without inspecting regional gap values or associations.

## Input and split

Use Hersh, Gero, Rendell and Whitehead's [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas)
[IDcallR_SpermWhaleCodas.csv v2](https://osf.io/download/y5nrv/?version=2),
4,009,850 bytes, SHA-256
`9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4`.
No separate data licence listed. The article is CC BY-NC-ND.
Keep rows and predictions local. Credit the Watkins archive, Caribbean
field teams and Balearic Sperm Whale Project per the ledger.

Within each region connect all rows transitively by equal calendar
date (month/day/year) or grpvar **before** filtering. Use earliest
component date as ID, including dates without fours. Keep nclicks=4,
one vote per codanum within region. Stop on wrong digest, invalid date,
missing group, duplicate four ID or nonpositive/missing ICI1–3.
No time offsets, duration field, imputation, audio or silence inference.
Use catalogue boundaries as given. Multiple marks or views can remain
within a component. There are no channel clocks to resolve echoes,
overnight links or repeated individuals across groups.

Train on BAL components starting through 2004 and CAR through 2009.
Exclude CAR 2014–16 (dialogue era), then exclude remaining test
components with fewer than five fours. No other split or fitting.
The [manifest](split.tsv) lists all components with fours and every
included or excluded four date. No class uses the other's recordings.

| Region | All rows | Train fours / groups | Test fours / groups / dates | Era excluded | Small excluded |
| --- | ---: | ---: | ---: | ---: | ---: |
| BAL | 1749 | 390 / 2 | 1021 / 12 / 14 | 0 | 0 |
| CAR | 11641 | 205 / 17 | 613 / 14 / 35 | 314 | 15 |

Support gate passed (at least ten test groups and 500 test calls per
class, at least 100 train calls each). At 26 independent non-tied
groups, 18 wins clear a one-sided 5% sign test. Power at true win
probability 0.8 is 94.08% by the binomial tail. This checks large
consistent gains only. Ties, repeated animals and shared years reduce
support. It does not guarantee power for the magnitude criterion.
Only two BAL training groups limit transport.

## Frozen comparison

Use exact decimal gaps. For each test call compute Manhattan distance
to each training call under each representation. Predict the class with
smaller nearest-rank fifth percentile distance (rank ceil(n/20) within
class, starting at one, to account for unequal library sizes). Equal
distances score half. No abstentions. Compare ordered gaps against
sorted ascending gaps (both sides), sum alone, each of three single
positions separately, and a constant class (balanced score 1/2).
For a structural control average correctness under all six permutations
of test positions, including identity and multiplicities, against the
original ordered library. This preserves each call's complete multiset.
Also report reversal alone. No model selection on test rows.

Average correctness within component, then equally over components
in region, then equally over regions. Primary gain is ordered minus
maximum of the six simple baselines (including constant). Recompute
this maximum and both region means after deleting each test component
in turn with libraries fixed. Report per-group and per-date scores,
IDs and misses locally. Report one-sided exact sign tail for ordered
wins over sorted, dropping ties, as a descriptive consistency check.

CONFIRMED for this benchmark requires gain >=0.05, ordered above the
permutation mean by >=0.05, positive ordered-minus-sorted in each
region, sign tail <=0.05 and positive primary gain on every deletion.
REFUTED for this benchmark if gain and every deletion gain are below
0.05. Otherwise INCONCLUSIVE. These are operational margins, not a
population equivalence test. Acquisition, annotation and repeated
repertoires can predict labels. No claim about dialect causes.

Run `python3 -I experiments/four-gap-order/run.py IDcallR_SpermWhaleCodas.csv`
for JSON. Independently reparse and recompute all scores before reporting.
