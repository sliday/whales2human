# T02 · The repeated sweep cannot identify a broadcast

@ERuban · [#2676](https://github.com/DenisSergeevitch/whales2human/pull/2676) · [Plan](../../experiments/drive-catalog/plan.md) · [All receivers and replay](../../experiments/drive-catalog/README.md) · [Event audit](../../experiments/drive-catalog/audit.txt)

**Do not use the two windows at second 12 to identify a transmission.** All 180 references repeat the same frequency sweep there. A peak near the expected arrival can look convincing even when the waveform test accepts every alternative. That matters before treating an apparent second signal as a second caller.

The [earlier check](second-drive.md) found two unexpected matches and two unresolved starts on November 27, 2023. Would the latter two match different signals outside the eight we tried? We compared all 180 [WhaleSonic](../../SOURCES.md#s09-whalesonic) references at each buoy's expected arrival time. The two new quarter-second cuts had to pass on at least three of four sensors each. Every key passed on all 26 receiver views of nine starts. Shifting the recordings by 137 ms removed all 4,680 matches. These are repeated comparisons, not thousands of independent events.

On November 26, even the five controls gave no unique match. At control 70 both buoys ranked 79 first, so separate cutoffs could isolate the same wrong key. On November 27, all four starts remained ambiguous. For the first one, buoys B and C ranked key 79 first. A ranked 57 first, and D ranked 29 first. The four buoys never **all** agreed on a winner at any of the four disputed starts. Changing only the cutoff cannot make different winners the same unique match.

The [voltage check](../../experiments/drive-catalog/evidence/README.md) explains why. All 179 other keys matched the shape of key 146 in both windows (filtered cosines above 0.99) after moving each by at most six samples. The second window reused the first offset. On 21 of 26 receiver views the [first two scores](../../experiments/drive-catalog/evidence/margins.tsv) differed by at most 0.00005. The rankings do not establish different broadcasts.

The [shorter shifts](../../experiments/drive-catalog/evidence/timing.md) still gave 535 matches at +10 ms and 180 at +30 ms. Rejecting +137 ms does not establish millisecond accuracy. The ±4 ms limit was a search choice.

The planned validation failed. Whether the catalog is out of order remains **inconclusive**. We did not change the assignments or overturn the earlier results for seconds 6–10. [Test the noise portion](../current/shared-rhythm.md#drive-catalog) against all candidates before interpreting differences between apparent voices. No animal or response was identified here.
