# T02 · Four-call alternation depends on one date of single-wearer credits

The lower bound on the equal-date excess of ABAB/BABA over AABB/BBAA was **+0.0914 per window** over 67 windows. It fell to **−0.3629** on omitting 1 April 2015 and to **−0.2557** when 31 March and 1 April were combined as one encounter. The registered robustness criterion failed.

2026-12-24 · @SeiOkami with OpenAI Codex · [#2517](https://github.com/DenisSergeevitch/whales2human/pull/2517) · [T02 parent](../../theories/current/shared-rhythm.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/ad025a5420fc461c47a6e4acecb8e4e5c37e8347/experiments/credit-consistent-alternation/plan.md)

## The same caller choice across windows

Keep four codas annotated consecutively on both tags, with a role-blind timing match for each coda. The hypothesis requires more alternating orders (ABAB or BABA) than the two orders obtained by swapping their middle calls (AABB or BBAA). The swap preserves both endpoints and the two-to-two caller count. The signed score is +1 or −1 for these respective orders and zero for any other one. Each common mark gets one allowable caller in all its windows. When both tags credit their own wearer for the same coda, either wearer is admissible. This audit varies those assignments and other ambiguous credits while provisionally fixing single-wearer credits.

| Date | Windows | Windows with variable scores | Minimum signed sum | Maximum signed sum | Alternating vs middle-swapped in the minimizing assignment |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 25 | 18 | −11 | +18 | 0 vs 11 |
| 2015-03-31 | 35 | 27 | −10 | +27 | 0 vs 10 |
| 2015-04-01 | 7 | 0 | +7 | +7 | 7 vs 0 |

The 67 windows contain 142 marked events, 86 with more than one admissible caller. Every April 1 window contains four singly credited codas. The maximizing and minimizing assignments therefore give the same seven alternations on that date. Over all dates the exact, equal-date interval is [0.091429, 0.830476]. If assignments can change from one window to the next, its lower endpoint is −0.059048. Requiring a single choice per mark changes that endpoint by +0.150476. A change to one single-wearer credit suffices to make the equal-date contrast nonpositive.

Omitting 29 April 2014 or 31 March 2015 gives lower bounds +0.357143 or +0.280000. Conservatively pooling 31 March and 1 April within one encounter and weighting the two resulting encounters equally gives [−0.255714, +0.764762]. Their respective lower bounds when examined individually are −0.071429 for the combined March/April encounter and −0.440000 for 29 April 2014. These are exact bounds over allowed assignments in reused data. They provide no sampling interval.

## Different annotation coverage

The same-view S01 crosswalk excludes one window each from 29 April and 31 March. The 65 remaining windows give [0.082516, 0.848039], with lower bounds −0.376225 without 1 April and −0.265752 when 31 March and 1 April form one encounter. S01 and S19A annotate the same recordings here. Neither table establishes the physical caller, direct arrival, completeness of recording coverage, addressee or responsiveness. An independent test needs continuously recorded new encounters with separate localization of both callers.

## Reproduce and check

Run from the repository root with Python 3.10 or later. Supply downloaded [S19A](../../SOURCES.md#s19a-retagged-deployment) first and [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) second. The scripts verify their SHA-256 digests. Assayag, Gero, Paradise and Diamant supply the S19A annotations. Sharma and colleagues with Project CETI supply S01. The Dominica Sperm Whale Project made the field recordings. S01's matching Zenodo deposit lists CC BY 4.0. S19A's dataset terms are unclear.

```sh
python -I -X utf8 experiments/credit-consistent-alternation/score.py retag.csv sperm-whale-dialogues.csv
python -I -X utf8 experiments/credit-consistent-alternation/check.py retag.csv sperm-whale-dialogues.csv
```

Each program supports `--self-test`. The first script uses a rolling assignment solver and can write a reviewing witness with `--private-witness PATH`. The separate checker rebuilds the links and window selection from the CSVs and eliminates variables in a different order from the primary solver. It reproduces 25/35/7 windows and the primary exact interval `16/175` to `436/525`, the 24/34/7 S01 windows and its exact interval `101/1224` to `173/204`, and independently finds a one-credit change that defeats the equal-date positive bound. OpenAI Codex implemented both and ran the brute-force checks on small cases. The first scoring attempt reached date counts but failed on older Python's decimal display of fractions. The display now casts exact fractions to floats for printing. The optimization, verdict tests and independent recount use exact arithmetic. No plan rule changed.
