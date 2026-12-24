# Do disjoint waveform alerts recover more distinct worksheet episodes?

Exploratory after [#1480](id-clutter.md) recovered 131/592 four-mark
targets with 426 learned-filter TLS alerts. [#1486](id-window.md)
compared different classifiers by distinct row pair. [#1561](id-stitch.md)
joined windows for longer partitions. [#1508](id-transfer-suppression.md)
suppressed individual peaks before assembly. Here keep the detector,
peak list and predictions fixed and suppress redundant alerts **after**
scoring. No new assignment or caller claim.

## Support known before evaluating the rule

Group eligible positive worksheet windows by file and unordered pair
of original worksheet rows, before any detector alignment. Connect
successive starts within each pair if the windows share at least one
original mark (start difference <=3), taking maximal connected runs.
There are 177 such episodes, including 48 singleton runs. This nearly
equals the 176 distinct file/pair keys, so novelty lies in the selection
rule. Sensitivity requires three shared marks (gap one, 263 episodes),
two (gap <=2, 183) or collapses the entire file/pair. Without inspecting
individual hits, 313 alerts share at least one filtered peak with a
second alert in nine of 14 groups. Group CETI23-203 has 226 of these.

## Locked comparison

Verify the 7,922 retained peaks, 4,084 windows, 426 TLS alerts and
131 exact hits. Keep all unaligned alerts in the budget. Process alerts
in descending original winning score, breaking ties by file then earlier
start. Accept unless any of the four filtered peak indices in that
file already belongs to a kept alert. No time tolerance or worksheet
input for suppression. Compare with highest scores without suppression
at the same count in each file (primary), then the same global count.
Include all original alerts as the reference.

Credit one episode if at least one selected alert matches four consecutive
marks and the exact assignment under the frozen #1480 alignment. Report
hits, nonmatches, recovered runs, gains and losses versus file quotas,
groups and leave-one-group-out differences with predictions fixed.
For the global comparison re-rank at the surviving quota after omission.
Require more distinct primary episodes than both controls overall and
under each group deletion. Report sensitivity definitions regardless of
direction. Repeated alerts, row reuse, shared fitting groups and prior
inspection preclude independent biological inference.
