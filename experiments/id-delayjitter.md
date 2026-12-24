# A half-millisecond shift changes one tied order and preserves every win

[Plan d76182998](id-delayjitter-plan.md) · [Marks](id-delayjitter-marks.csv) · [Pairs](id-delayjitter-scores.csv) · [Daily results and omissions](id-delayjitter-results.txt)

The same 52 [matched BLE pairs](id-delayreplica.md) were each tested
twice. Relative to the centered [fractional estimator](id-delayties.md),
only the July 3 pair at samples 158591 and 169977 changes. Moving
both cuts earlier turns its tie into an error. All 15 original and
26 pilot wins and all five previous errors survive both shifts.

| Panel | Shift in ms | Shifted integer | Shifted refined | Gain, pp | Gain after dropping one date, pp |
|---|---:|---:|---:|---:|---:|
| Original | −0.5 | 74.58% | 84.58% | +10.00 | −3.33 to +16.67 |
| Original | +0.5 | 74.58% | 87.08% | +12.50 | 0 to +16.67 |
| Pilot | −0.5 | 72.18% | 85.21% | +13.03 | +8.83 to +15.98 |
| Pilot | +0.5 | 72.18% | 85.21% | +13.03 | +8.83 to +15.98 |

The original fails the positive gain requirement without April 15
in both directions. The pilot passes, including +14.29 points without
April 10. This checks direction only. It does not repeat the
[permutation comparison](id-delayplacebo.md).

## Which part moved?

Shift the 128-sample reference and entire ±8 lag search together
for channels 3 and 4. Keep event times, groups, level matching and
original 1/2 assignments fixed. Refit medians on the shifted early
cuts. Give half credit for ties and equal weight to dates with pairs.

| Panel | Shift in samples | Early one-step | Early larger jump | Early fraction only | Late fraction only |
|---|---:|---:|---:|---:|---:|
| Original | −8 | 1 | 0 | 162 | 38 |
| Original | +8 | 0 | 0 | 163 | 38 |
| Pilot | −8 | 2 | 1 | 112 | 66 |
| Pilot | +8 | 1 | 0 | 114 | 66 |

No matched late mark changes integer lag. No fractional estimate stays
fixed within 1e-12. The larger early jump is −1 to −4 samples on April
10. One early integer also changes for July 3. Keeping all original
integer peaks and substituting shifted offsets reproduces the one
changed decision. Substituting shifted integers alone preserves every
centered decision. No flip occurs on a pair with all early and late
integer peaks unchanged. These hybrids are numerical diagnostics since
different maxima can lie on different lobes.

The input cuts share 120 of 128 samples with the centered reference.
They offer a limited test of window sensitivity. They supply neither
independent measurements nor evidence of physical delay accuracy,
natural timing errors or animal identity.

## Replay

Follow [delayties](id-delayties.md) for software, [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
credits, manifests and raw prefixes. Keep the pilot and delayties files
beside this script. It checks hashes for the helper, scores, marks and
prefixes and replays all centered orders before reporting shifts.

```bash
set -eo pipefail
python3 -IB experiments/id_delayjitter.py ../research-id-channelcheck/experiments experiments \
  ../inputs/channelcheck ../inputs/holdchannel experiments | cmp - experiments/id-delayjitter-results.txt
git diff --exit-code -- experiments/id-delayjitter-*.csv
```
