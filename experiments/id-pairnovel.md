# The late 5R1 gate issues no correct names in two newly represented units

[Plan 1db6f2ab3](id-pairnovel-plan.md) · [Code](id_pairnovel.py) · [By day and name](id-pairnovel-days.csv) · [Support, errors and abstentions](id-pairnovel-summary.csv)

Among 200 eligible [S01](../SOURCES.md#s01-dominica-dialogues) calls
after 2010 (2014–16, ten dates, 11 IDs), **114 lack the correct
5R1 template**. Eight IDs account for these calls. Four IDs have
history on 86 calls. Only 5759 appears in both sets. Five IDs
contribute 93 calls on their first raw labelled dates across all types.
A recorded name can predate its first eligible 5R1.

| Late S01 | IDs | Calls | Empty | Forced right / wrong | #2333 right / wrong / withheld |
|---|---:|---:|---:|---:|---:|
| Supplied unit, missing | 8 | 114 | 29 | 0 / 85 | 0 / 3 / 111 |
| Supplied unit, known | 4 | 86 | 0 | 38 / 48 | 3 / 2 / 81 |
| All units, missing | 8 | 114 | 0 | 0 / 114 | 0 / 6 / 108 |
| All units, known | 4 | 86 | 0 | 7 / 79 | 1 / 10 / 75 |

The empty local rosters cover four IDs on two dates. The global
gate gives two wrong names there. On the other 85 missing calls
both methods have competitors. Local errors number three (two calls
of 5586 and one of 5151) and global errors four. All 16 late global
gate errors cross unit boundaries. No late roster has just one
candidate. No ties occur.

A and S first supply eligible named 5R1 templates after 2010.
Their 136 calls cover six IDs and five dates. Only 5759 returns
(31 calls). The supplied-unit gate keeps four wrong answers and
the global gate keeps twelve, both with zero hits. Forced choice
gets 7/107 and 2/136 respectively among nonempty rosters. These
units provide little evidence on returning names.

## Full histories

Each result uses every earlier qualifying day in its own archive,
with no updates on the target day. Forced choice includes singletons.
The gate requires two candidates and a unique nearest template
strictly inside half its nearest rival distance.

| Release and roster | Calls | Empty / one / competing | Forced right / wrong | Gate right / wrong / withheld | Gate errors on missing / competing missing |
|---|---:|---:|---:|---:|---:|
| S01 unit | 488 | 85 / 66 / 337 | 179 / 224 | 54 / 15 / 419 | 8 / 102 |
| S01 global | 488 | 14 / 21 / 453 | 82 / 392 | 4 / 36 / 448 | 17 / 188 |
| S24G unit | 250 | 27 / 66 / 157 | 142 / 81 | 51 / 8 / 191 | 3 / 6 |
| S24G global | 250 | 14 / 21 / 215 | 80 / 156 | 3 / 17 / 230 | 8 / 34 |

Across S01, 21 IDs lack a template at first and nine return. In
[S24G](../SOURCES.md#s24g-identity-cues) all eight return. The
releases reuse Dominica Sperm Whale Project recordings from Gero
and colleagues. Manual type, available names and repeated calls
limit inference to catalogue agreement. These totals cannot measure
recognition by listeners or errors on unnamed recordings.

Run `python3 -IB experiments/id_pairnovel.py ../inputs`.
