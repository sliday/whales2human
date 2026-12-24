# Does the earlier roll association survive body-axis measurement?

**Unresolved under the recorded rule.** On 243 pairs from 11 reused Dominica
dates, adding the later pulse-spacing flag reduced date-weighted loss
by **0.30%** for earlier Euler returning roll and **12.87%** for earlier
body-axis returning roll. Euler fell below the planned 3% recurrence
threshold. A [post hoc refit](#post-hoc-single-pair-omission) shows that
both the Euler shortfall at 3% and the axial advantage depend on one
10 April pair. Omitting it moves the savings to **8.01% Euler** and
**3.24% axial**, reversing the comparison. The result remains unresolved.

2026-12-23 · @SeiOkami with OpenAI Codex ·
[T-536 follow-up, #2350](https://github.com/DenisSergeevitch/whales2human/pull/2350) ·
[Parent result](../../theories/failed/roll-return.md) ·
[Original plan commit](https://github.com/SeiOkami/whales2human/blob/fc3f2104fbc83e17a7cb5ed0fabffbd24b2e3724/experiments/precall-roll-frame/plan.md).
The original forward verdict stands.

## Identical cases and different roll measures

T-536's exploratory analysis linked a later pulse-spacing change to
less earlier Euler roll-and-return. The acoustic flag compares the
median pulse spacings of adjacent marked nonwearer codas with similar
openings on one tag. It is available only after the second coda.
Both measures use four seconds ending before the first coda. Euler
sums the signed wrapped differences of the stored roll angle. Axial
uses the longitudinal component of the shortest relative rotation
every 0.5 s. Both keep the smaller of the positive and negative travel
totals and apply log(1 + degrees). Both history models include the
corresponding earlier motion and the same other context, including the
retrospective acoustic descriptors.

Both use the same 243 pairs, of which 77 are flagged. Nine of 11 dates
have both flag states. Seven grouped folds join nearby dates and repeated
named wearers. Each fit leaves one of those groups out and weights dates
equally. The multiple-date groups are 19 and 26 March 2015
(repeated wearer) and 31 March, 1 April, 7 April and 10 April 2015
(the date and repeated-wearer rules together).

Among 2,790 adjacent candidates in the accepted tag panel, exclusions
in gate order total 12 tied starts, 121 recording boundaries, 1,636
wearer or uncertain credits, 12 invalid click counts or gaps, 70 long
start separations, 160 overlaps, 15 missing pulse medians and 472
opening mismatches. After those gates, 32 failed the pulse floor,
seven the minimum gap and ten the attachment margin. No same-tag
wearer copy or nonfinite motion caused an additional exclusion.

## Paired losses

| Earlier outcome | Four-second persistence | History | History + pulse flag | Relative saving |
| --- | ---: | ---: | ---: | ---: |
| Euler returning roll | .977827 | .965502 | .962575 | +.003032 |
| Axial returning roll | 1.047406 | .725792 | .632388 | +.128692 |

Loss is squared log-degree error. Relative saving is divided by that
geometry's history loss. Pulse slopes were negative in all seven folds
for each measure. Euler's one-sided rotation tail was .053, above .05.
Euler minus axial relative saving was **−.125660**, with rotation
tail .589, descriptive grouping sign tail 92/128, and a descriptive
delete-group interval of −.567 to +.316. Refitting after each whole
group deletion gave −.211 to +.066. Deleting the group linked to
31 March changed the contrast to +.066.

| Date | Pairs | Flagged | Euler saving | Axial saving | Euler minus axial |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 | 0 | +.055 | +.174 | −.120 |
| 2014-04-29 | 12 | 2 | +.085 | +.163 | −.077 |
| 2015-03-02 | 89 | 38 | −.004 | −.087 | +.083 |
| 2015-03-19 | 14 | 9 | +.212 | +.209 | +.003 |
| 2015-03-26 | 22 | 7 | +.064 | −.082 | +.147 |
| 2015-03-31 | 50 | 6 | +.032 | +.012 | +.020 |
| 2015-04-01 | 13 | 6 | −.169 | −.127 | −.042 |
| 2015-04-07 | 11 | 2 | +.025 | −.006 | +.031 |
| 2015-04-10 | 1 | 1 | −.570 | +.884 | −1.454 |
| 2016-04-12 | 5 | 2 | +.239 | +.126 | +.113 |
| 2016-04-24 | 23 | 4 | +.065 | +.150 | −.085 |

Per-date savings use the global history loss for their own geometry.
The 10 April pair (S19A rows 2916–2917, header at row 1) increased
Euler loss from .219 to .770 yet lowered axial loss from 2.784 to 2.142.
It represents one of the 11 date weights. On 2 March, rows 230–231
went the other way. Euler error dropped from .756 to .364 and axial
error rose from 1.094 to 2.106. The optional local paired-loss export
lists both errors for every observation.

| Sensitivity | Pairs | Dates / mixed | Euler saving | Axial saving | Euler minus axial |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward comparator | 243 | 11 / 9 | −.0664 | +.0583 | −.1247 |
| Earlier window shifted 1 s earlier | 243 | 11 / 9 | −.0112 | +.0414 | −.0526 |
| Earlier window shifted 2 s earlier | 243 | 11 / 9 | +.0002 | −.0222 | +.0224 |
| Pitch within ±60° | 146 | 6 / 6 | −.0021 | −.0266 | +.0245 |
| Omit 091a | 230 | 10 / 8 | +.0275 | +.1475 | −.1199 |
| Tag-position audit marks the interval as OK | 199 | 8 / 7 | +.0083 | +.0324 | −.0241 |
| Greedy disjoint cases | 130 | 11 / 9 | +.0177 | +.0481 | −.0304 |

The forward row is a secondary comparison on reused encounters with
no forward acceptance rule. It leaves the original failed forward
forecast in place. The axial measure's larger nominal saving did not
persist after the 2 s earlier shift or the pitch restriction.

Alternating ±5° steps about the transverse axis at 60° pitch produced
34.338° Euler return and 0° axial return in a noiseless test. Alternating
the same steps about the body x axis returned exactly 20° by both.
This demonstrates a way Euler roll can mix with transverse motion.
The data decision remains unresolved because the earlier Euler
association did not meet the recurrence gate on this stricter sample
and the estimated difference was unstable. No independent sensor
monitored attachment or calibrated the physical body axis throughout
these windows. The annotation has no continuous negative coverage
or independent source-path verification. Fresh synchronized audio
and independently verified mount orientation on new encounters would
separate these explanations.

## Post hoc single-pair omission

After review, we removed only the 10 April pair (S19A rows 2916–2917)
and refit both geometries with the nominal fold assignments, the same
features and regularization, and equal weights across retained dates.
The subset has 242 pairs, 76 flagged, on 10 dates in all seven nominal
folds. Euler and axial relative savings were +.080144 and +.032362,
respectively. Euler minus axial changed from −.125660 to +.047783.
The refit passes the Euler savings threshold on this subset and reverses
the axial advantage. The nominal Euler recurrence decision still applies.
The [first review](https://github.com/DenisSergeevitch/whales2human/pull/2350#pullrequestreview-6489442918) reported this refit before the subset rotation was run.

The [follow-up owner review](https://github.com/DenisSergeevitch/whales2human/pull/2350#pullrequestreview-6490022150) rotated the flags within dates on the reduced panel. An independent fit reproduced the one-sided tails of .002 for the Euler saving and .050 for the Euler-minus-axial difference over 999 rotations from seed 536, counting the observed fit once in each tail. A further leave-one-fold-out refit on that panel gave differences from +.00830 to +.06650. The owner reported a difference tail of .043 with 2,500 different rotations. Extending the seed-536 sequence to 2,500 rotations in the independent fit instead gave .04638 (116/2,501). The rotation tail is near the nominal threshold, and this entire subset was selected after scoring. It leaves the registered nominal verdict unresolved.

Using the same inputs and single-thread settings as [below](#reproduce),
the [omission replay](check_pair_omission.py) uses the independent checker's
case construction and least-squares fits. The original scoring functions
agreed on the subset's six losses within 1e-12.

~~~sh
python -I -X utf8 experiments/precall-roll-frame/check_pair_omission.py --sensors "$D/S06" --retag "$D/S19A/retag.csv" --rotation-audit
~~~

## Reproduce

Use [S06 v2](../../SOURCES.md#s06-depth-and-posture) from Jacobs et al.
and the Dominica Sperm Whale Project (CC BY 4.0). Put the 11
[listed](plan.md#inputs-and-exposure) MAT files in an explicit external
folder. Use Assayag et al.'s pinned
[S19A table](../../SOURCES.md#s19a-retagged-deployment), named retag.csv
below. Separate terms for that table remain unverified. Both programs
verify source hashes. T-1632 by @yesetsissenov supplies repository
attachment and tag-position estimates. Neither raw data nor a complete
source-row table appears here.

Run with Python 3.11, NumPy 1.26.4 and SciPy 1.16.2. Set the numerical
libraries to one thread. In a POSIX shell, from the checkout root:

~~~sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I experiments/precall-roll-frame/score.py --sensors "$D/S06" --retag "$D/S19A/retag.csv"
python -I experiments/precall-roll-frame/check.py --sensors "$D/S06" --retag "$D/S19A/retag.csv"
~~~

Pass --details with an explicit private output path to the scorer to export
row-level losses. The checker reconstructs eligibility and grouping from
the pinned inputs, obtains signed rotation vectors by explicit matrices
and solves the weighted ridge models by augmented least squares. Both
programs give the nominal row digest
ec2437efad4053c4d983e6409ec607e0aece36a5bced11613f5f87fd8dba23cf
and reproduce the six losses and paired contrast to nine printed
decimal places.

## Before scoring

The plan's SHA-256 for the repository's attachment estimates omitted a zero.
The scorer confirmed both synthetic rotations and stopped at this version
check before reading any coda rows or motion. The deployments.csv bytes
at the base commit have SHA-256
a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee.
Both implementations use this digest. The pinned table, selection bounds
and plan remain as recorded.

The next invocation stopped at the tag-position table pin, also before
reading any coda rows or motion. The plan omitted a 9 from the
bouts.csv SHA-256. The base commit gives faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7.
The tag-position sensitivity uses exactly that table as specified.
