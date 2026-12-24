# Stereo delay changes did not track changes in ending pulse shape

[Plan 116d3306f](id-axisview-plan.md) · [Pairs](id-axisview-pairs.csv) · [Results and omissions](id-axisview.txt) · [Code](id_axisview.py)

**Retire this proxy on sw061b.** Across 131 pairs in five activity
clusters, the partial correlation was −0.036. The planned screen required
more than +0.20 and more than the 95th percentile of lag rotations
(+0.140). Omitting a cluster gave −0.203 to +0.079. No independent
encounter was available. This cannot settle the effect of whale
orientation on recorded sound.

## What was measured

On 2 March 2015 the single tagged receiver had two hydrophones
and a 10 Hz record of heading and pitch. The [motion file](../SOURCES.md#s06-depth-and-posture)
gives the forward axis of the wearer. The [joined annotations](stereo_caller_label.py)
supply click times and local roles. We lack independent positions
and beam axes of the calling animals relative to the hydrophones.
A delay between two sensors is a projection of arrival direction.
The same lag can arise from different positions. Reflections, channel
drift, tag motion or changing sources could all affect the result.
W and O mean wearer and other *annotations*. O can include several
animals. Level may itself influence role assignment.

Use the same [218 crop joins](../theories/current/stereo-caller-label.md)
as [#1968](https://github.com/DenisSergeevitch/whales2human/pull/1968).
The local implementation reproduces 164 usable codas, excluding 16 short
or incomplete trains, 30 near competing annotations, five clipped
and three failing lag checks. No further motion exclusions. Of 150
neighbor pairs within 14 recording and role groups, 19 failed gap or
cluster screens. Each pair compares two openings for absolute changes in
delay and log peak level, then two endings for squared distance between
autocorrelation profiles. Only the first two and last two clicks of
each train enter. This is retrospective. Quality checks use the endings.

For each column below residualize the named quantity and ending
distance on cluster-by-role intercepts, log onset separation, absolute
level change and the other quantity. The angle measures change in the
wearer's forward axis. Adjacent pairs can share a coda. Rotating lag
changes within role and cluster preserves much of this dependence, but
short series repeat shifts. These references give no independent p-value.

| View | Pairs | Delay partial r | Axis angle partial r |
|---|---:|---:|---:|
| Original |131|−0.036|+0.101|
| Channels reversed |131|−0.048|+0.118|
| Wider filter context |131|−0.036|+0.101|
| W only |72|+0.215|−0.073|
| O only |59|−0.118|+0.145|

The [role follow-up](id-axisview-role-plan.md) after scoring found
W positive on every omission (+0.203 to +0.294), yet 13/99 rotations
matched or exceeded its observed value. In O, lines 16 and 19 had the
largest lag change (24.48 µs) but ending distance 0.138, below the
O median 0.410. The reverse and wider cuts reuse the same recordings.
[#2000](https://github.com/DenisSergeevitch/whales2human/pull/2000)
also warns of frequency dependence. The wider context checks one
window choice only, given [#2026](https://github.com/DenisSergeevitch/whales2human/pull/2026).
[#1066](spectrum-posture.md) tested a different spectral outcome.
A direct test needs synchronized source locations, independently measured
source axes and receiver geometry across new encounters.

## Separate calculation

The [post-score check](id-axisview-check-plan.md) removed group means
and inverted the covariance matrix to [recount](id-axisview-check.txt)
both main correlations. Greedily keeping each coda in at most one pair
left 74 pairs with delay r = +0.048 and receiver angle r = +0.190.
Among 99 scheduled rotations in the original panel, only 67 shifts
were distinct and three left every row in place. These checks reuse
the same extracted measurements.

## Replay

From repository root, Python 3.11 and NumPy 2.3.5 suffice for the
derived pairs. To regenerate them add SciPy 1.17.1 and SoundFile
0.13.1. Use DSWP recordings from Jacobs et al. [S06](../SOURCES.md#s06-depth-and-posture)
version 2 (S06/sw15_061bprh10.mat), Paradise et al. [S07](../SOURCES.md#s07-wham-clips)
and Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
as in [the manifest](stereo-caller-label.sha256). The raw command
checks hashes and prints coverage before the same counts.

~~~sh
python3 -IB experiments/id_axisview_check.py | cmp - experiments/id-axisview-check.txt
python3 -IB experiments/id_axisview.py > ../axis-results.txt
cmp ../axis-results.txt experiments/id-axisview.txt
python3 -IB experiments/id_axisview.py ../inputs
git diff --exit-code -- experiments/id-axisview-pairs.csv
~~~
