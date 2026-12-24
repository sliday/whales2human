# The paired-channel match is much stronger at the clicks

The [planned](id-audiobackground-plan.md) contrast survives all six episode omissions. On exactly matched comparisons using different clicks in each view, the paired channel wins **92.97% at the pulse and 56.93% thirty milliseconds earlier**. The gap stays at least 33.62 percentage points after dropping any one episode. The early windows still carry some matching information. This does not isolate a physical mechanism or a caller.

| Sample | Episodes | Pairs | Directions | Pulse profile | Early profile | Pulse level | Early level |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original |8|459|3672|91.62%| |84.78%| |
| Matched |6|231|1848|92.97%|56.93%|87.86%|58.67%|
| Matched and level restricted |6|68|258|88.33%|56.15%|75.97%|50.71%|
| No component reuse, original |8|53|424|90.39%| |82.52%| |
| No component reuse, matched |6|28|224|93.04%|51.44%|83.92%|52.34%|
| No component reuse, level restricted |5|11|48|86.67%|57.22%|75.83%|43.89%|

The 3 dB control limits the target versus competitor difference on both cuts for each direction. It does not remove all level effects. Only 11 disjoint pairs remain there. Each direction compares the odd clicks of one channel against even clicks of the opposite channel or vice versa. Averages weight directions within pairs, pairs within episodes and episodes equally. These are repeated comparisons from sw061b on March 2, 2015.

## Coverage and limitations

Of 704 proposed earlier windows across 144 clips, 62 failed at least one guard. Overlapping failures include 42 and 41 near detected peaks on channels A and B, 51 near another S19A row's marks, two near the same row's marks and two near an original selected center. None failed boundaries. All retained cuts had positive energy. The whole-clip guard removed 42 clips and four more lost their last competitor, leaving 98 clips in 84 crop components. The same 231 pairs supplied both cuts. Two of eight episodes lost support.

The guards cover the 218 timed S19A rows and detector peaks in each crop. Unmapped events, clock errors, low-level impulses, reverberation and propagation differences can remain. The aligned pulse positions depend on both channels. A useful next test would determine positions from one channel alone and evaluate on another deployment. No independent-device, identity or behavior claim follows.

## Local replay

[Code](id_audiobackground.py) · [Window exclusions](id-audiobackground-windows.csv) · [Matched scores](id-audiobackground-pairs.csv) · [Episode rates and omissions](id-audiobackground-summary.csv). Inputs are checked against the local manifests and hashes from audiochannel 1c8781c79 and audiopairs eff5c0781. The script verifies both original split scores on all 459 pairs.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiobackground.py ../inputs experiments experiments/id-audiopairs-pairs.csv
```
