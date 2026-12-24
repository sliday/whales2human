# Removing a losing rival created wrong calls even when the winner stayed the same

T-2242 · @alitsvin with Codex · [Plan 81a83d9ed](id-competitionload-plan.md) · [Code](id_competitionload.py) · [Checks](id_competitionload_check.py) · [Trials](id-competitionload-decisions.csv) · [Transitions](id-competitionload-summary.csv) · [Replay](id-competitionload-results.txt) · [Checks output](id-competitionload-check.txt)

**After refitting, 16 natural and 73 masked trials went from no call
to a wrong name. In 11 and 63 respectively the original winner still
led.** Its score crossed .80. Ranking switches alone would miss this
failure. These are repeated catalogue deletion trials on reused clips.

## Which intervention matters?

Replay [#2198](https://github.com/DenisSergeevitch/whales2human/pull/2198)
chronological probes with earlier components containing each original
masked name already excluded. Remove each remaining name other than
the recorded query label, one at a time. No additional candidate or
training class disappeared. This deliberate stress sample uses known
labels and cannot serve as a deployment rule.

Of 559 natural and 1,030 masked trials, the following comparison keeps
only deletions of a losing candidate. Report the first-stage verifier
winner when its score reaches .80. Changes and leader switches are
relative to the intact baseline, including abstentions.

| Schedule and intervention | Trials | Leader switches | Call changes | Hits | Wrong enrolled | Issued absent |
|---|---:|---:|---:|---:|---:|---:|
| Natural, remove score only | 488 | 0 | 0 | 128 | 8 | 24 |
| Also purge shared PCM | 488 | 13 | 10 | 130 | 5 | 26 |
| Also refit | 488 | 67 | 62 | 134 | 18 | 23 |
| Masked, remove score only | 837 | 0 | 0 | 114 | 4 | 54 |
| Also purge shared PCM | 837 | 12 | 10 | 112 | 4 | 52 |
| Also refit | 837 | 112 | 162 | 174 | 10 | 104 |

Purging removes all reference clips in components containing the
deleted name, while keeping the fitted model. Every deletion removed
other labels' clips too (6–42 natural, 2–39 masked). No pure deletion
subset exists. On exactly the same purged gallery, refitting changed
68 and 162 calls against the purge-only control. It produced 18 and
74 hold-to-error transitions, including 10 and 64 without changing
the post-purge leader. Fit scaling, feature weights and effective
regularization can all change.

## Where the risks fall

Compared with intact calls, natural refits lost 14 hits and gained
20. Eight wrong calls became holds and four became other wrong names.
Masked refits lost seven hits and gained 67. Fifteen wrong calls became
holds. Of the 104 masked absent issues, 87 were deliberately hidden
and 17 naturally absent, up from 42 and 12. All naturally absent
examples are one label on February 1. In the natural schedule the
same 12 clips repeated over 36 surviving deletions gave 24 then 23
wrong calls, including two new issues after a hold and three resolved.

The 62 natural changes touched 51 clips and the 162 masked changes
77 clips. New wrong calls from holds affected 16 and 54 distinct clips.
Dropping any test date left 9–16 and 43–72 such transitions. These
omissions remove evaluation rows only. The 5560/5561 pair accounted
for 48/67 and 28/112 leader switches. Excluding those switches still
left 11 and 72 new wrong calls from holds. The remaining 71 and 193
winner deletions mechanically forced a different top. Their refits
changed 13 and 52 issued-or-withheld decisions.

## Direct reranking

Also verify the [#2221](https://github.com/DenisSergeevitch/whales2human/pull/2221)
all-prior direct comparison of the two current leaders using the same
stage-specific verifier gate. Score-only removal may replace a runner-up.
When both leaders stay eligible, list removal alone changes no binary
call. Full refits then change 42/388 natural and 88/566 masked binary
calls. Across all surviving-winner deletions reranked hits go from
132 to 145 and 118 to 177, with errors going from 28 to 30 and 54
to 111.

The 51 masked deletion folds yield only 44 distinct final galleries
within dates. Reversed omissions repeat 47 gallery-query outcomes.
The independent check verifies those duplicates and 173 overlaps
with previously published masked folds. Repeated histories, masks and
shared PCM prevent treating trials as independent. There is no
verification of biological identity.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use committed [features](id-pooledlag-features.csv) and save
[pinned edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv)
and [#2221 calls](https://github.com/alitsvin/whales2human/blob/5fc3ec22f841bd774ed29ae34ca6d55ccd98e638/experiments/id-runoffmask-decisions.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_competitionload.py ../inputs | cmp - experiments/id-competitionload-results.txt
python3 -IB experiments/id_competitionload_check.py ../inputs | cmp - experiments/id-competitionload-check.txt
git diff --exit-code -- 'experiments/id-competitionload-*.csv'
```

See the [post hoc scale and training mass diagnostic](id-competitionload-scale.md).
