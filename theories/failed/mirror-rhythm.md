# T-1775 · Does a listener answer with the previous coda in reverse?

**Retire the mirror-rhythm rule.** On 201 sequential exchanges, reversing the
just-heard coda did not predict the presumed listener's next rhythm. It lost to
forward copying, to a prior role-1 coda and to reversed decoys from the same
recording. The combined contrast was negative on six of seven Dominica dates.
The two otherwise eligible retagged exchanges had opposite signs and a negative
mean; neither survives the literal history rule.

@siriusfreak · [PR #1775](https://github.com/DenisSergeevitch/whales2human/pull/1775)
· [frozen plan](../../experiments/mirror-rhythm-plan.md), commit `46421ca980`
· [scorer](../../experiments/mirror_rhythm.py), commit `6444d968c3`
· [T02 shared rhythm](../current/shared-rhythm.md). **Exploratory:** all
recordings had been studied. No independent encounters or biological
replication.

## The strange prediction

Suppose another local role makes coda A and the presumed tag wearer answers
with coda B. A mirror grammar would put A's intervals into B in reverse order:
A's long final gap would become B's long opening gap. This is not ordinary
coda-type copying. It also differs from [PR #12](https://github.com/DenisSergeevitch/whales2human/pull/12),
which swaps past and future codas as a causal-direction control but never
reverses the intervals within a call.

The prediction time was A's last click. A ended 0.25–5 s before role-1 B began;
no other marked coda started in between. The published scorer used the latest
role-1 coda that ended before A and at most 30 s earlier, even when a more
recent role-1 coda overlapped A. A, B and that history each had 4–12 clicks. Overlapping
replies, near-palindromic A and cases with fewer than two matched decoys were
excluded without looking at B's rhythm.

Each coda was represented by its elapsed time at one quarter, one half and
three quarters of its click index, divided by its total span. This keeps order
while removing duration and click-count differences. Error is mean squared
error of those three coordinates.

## Result beside the alternatives

Lower error is better. `H` repeats B's own previous shape, `F` copies A
forward, `R` reverses A and `D` averages reversed forms of up to ten recent,
click-count- and duration-matched codas from A's role in the same REC. The
combined contrast is the mean of `F−R`, `H−R` and `D−R`; positive would favour
the mirror.

| Date | Exchanges | H | F | R | D | Combined |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | .001397 | .006786 | .002702 | .001495 | +.000524 |
| 2014-04-24 | 9 | .000074 | .000373 | .083579 | .080239 | −.056684 |
| 2014-04-29 | 1 | .000062 | .002402 | .084589 | .080544 | −.056920 |
| 2015-03-02 | 83 | .002055 | .003651 | .064192 | .061364 | −.041836 |
| 2015-03-19 | 18 | .000995 | .002183 | .062476 | .057451 | −.042266 |
| 2015-03-26 | 58 | .002176 | .004411 | .059605 | .052350 | −.039959 |
| 2015-03-31 | 27 | .000306 | .001783 | .060410 | .058424 | −.040239 |
| **Equal dates** | **201** | **.001009** | **.003084** | **.059651** | **.055981** | **−.039626** |

The equal-date losses of R were **.056567** against F, **.058641** against H
and **.003670** against D. The direction comparison favoured reversal only on
16 April 2014, but there R still lost to both history and decoys. Every
leave-one-date-out combined contrast stayed negative, from **−.046317** to
**−.036743**.

S19A sw103a supplied only two exchanges under the published history lookup,
below the frozen five-case transfer floor. Rows 3140/3141 were slightly positive
(**+.00001293**) and rows 3192/3193 negative (**−.00270115**); their mean was
**−.00134411**. This panel is underpowered and changes no verdict.

## Implementation departure and literal-plan audit

Frozen plan rule 3 required B's immediately preceding role-1 coda to have ended
before A started. The published scorer instead skipped any later role-1 coda
that overlapped A and selected an earlier one. This affected **132 of 201** S01
exchanges and both S19A cases. Thus `H` above is a prior role-1 shape, not always
B's immediately preceding coda, and the presumed wearer was already calling
during A in those cases.

Applying rule 3 literally leaves **71 S01 exchanges on seven dates** and **no
S19A exchanges**. The strict audit remains negative on six dates and in every
date omission, so the departure does not rescue the mirror prediction.

| History rule | S01 n | H | F | R | D | Combined | S19A n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Published lookup | 201 | .00100931 | .00308400 | .05965055 | .05598093 | −.03962580 | 2 |
| Literal preceding-coda rule | 71 | .00080428 | .00376792 | .05924258 | .05686951 | −.03876200 | 0 |

Strict leave-one-date-out combined contrasts range from **−.04537787** to
**−.03573565**. The frozen plan is unchanged; `--strict-history` exposes this
post-review audit separately from the published result.

A concrete miss is S01 CSV rows 213/214 (header counted as row one): H error
was **.005795**, F **.001897**, R **.132464** and D **.104927**. Reversing A
was by far the worst forecast. Even where reversal beat forward copying, it
could lose both other checks: rows 1714/1715 gave R **.006840** versus F
**.049474**, but H **.000046** and D **.007120**.

## What survived

A prior role-1 coda was an exceptionally strong template in these sequential
turns, although it was not always B's immediate predecessor. Shared session
rhythm also predicts B better than the
particular reversed A. The result does not show that whales never reverse a
pattern; it rejects this fixed, duration-normalized mirror rule under these
selection conditions.

Local roles can pool animals, and role 1 is only the presumed tag wearer.
Arrival at the recorder is not verified reception at the animal. The tables
can omit calls, and missing annotation is not silence. No hearing, attention,
intention or meaning is inferred. A future test needs independently assigned
callers and a prediction fixed on new encounters, not another reversal cutoff
chosen from these rows.

## Reproduce

Keep the original CSVs outside the checkout. Both hashes are verified by the
script.

```sh
python3 -I experiments/mirror_rhythm.py --self-test
python3 -I experiments/mirror_rhythm.py \
  --dominica "$D/S01/sperm-whale-dialogues.csv" \
  --retagged "$D/S19A/retag.csv" --details
python3 -I experiments/mirror_rhythm.py \
  --dominica "$D/S01/sperm-whale-dialogues.csv" \
  --retagged "$D/S19A/retag.csv" --strict-history
```

Expected headline: 201 S01 exchanges, equal-date H/F/R/D errors
`.00100931 / .00308400 / .05965055 / .05598093`, combined `−.03962580`;
two S19A exchanges with opposite signs and mean `−.00134411`. Strict history
gives 71 S01 exchanges, H/F/R/D `.00080428 / .00376792 / .05924258 / .05686951`,
combined `−.03876200`, and no S19A cases. `--gate` prints eligibility without
scoring B. The synthetic checks detect planted mirror and forward replies,
reject a same-session substitute and abstain on a palindrome.

## Independent reconstruction

A second agent implemented the frozen plan without first reading the primary
scorer or results. It reproduced all **201 S01 and two S19A** A/B/previous-B row
keys, ordered decoy sets and eligibility counts. Every error agreed within
`1e-9`; the largest difference was `4.98e-11`, from the primary detail file's
ten-decimal formatting. Per-date means and equal-date gains agreed.

The first independent selection omitted four S01 exchanges and one S19A
exchange because it restricted previous-B history to A's REC and filtered
history before validity. Correcting only that eligibility logic produced exact
agreement. This checks reconstruction and arithmetic on the same encounters;
it is not biological replication.

Sources: Sharma, Gero, Payne, Gruber, Rus, Torralba, Andreas, Project CETI and
DSWP, [S01](../../SOURCES.md#s01-dominica-dialogues), revision 7228c8e;
Assayag, Gero, Paradise and Diamant / DSWP,
[S19A](../../SOURCES.md#s19a-retagged-deployment), revision aab40e2. No source
rows are redistributed. Row locators and aggregate scores are our calculations.
