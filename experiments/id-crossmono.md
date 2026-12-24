# Removing receiving-side click times reduced recovery to 5 of 64

T-1615 · [Plan](id-crossmono-plan.md) at f7f49ab70 · [Main counts](id-crossmono-counts.txt)

The planned raw channel test failed. AMAR705 channel 2 gave 72/81
correct picks, recovering only 5/64 queries. An unlabelled pool of
the four-channel SW timestamps recovered 44/64 with the same lag
scorer. Supplying candidate tracks is unnecessary for that comparison,
but supplying clean times makes a large difference.

## Design

Keep the same 64 queries as [#1612](https://github.com/DenisSergeevitch/whales2human/pull/1612)
and the coarse timing correction from [#1600](https://github.com/DenisSergeevitch/whales2human/pull/1600).
Each has an earlier reference, a late partner and competition on the
other recorder. AMAR384 provides a grouped query from seconds
[11.02,16) of a 20 s block. The receiving input is raw AMAR705
audio. Use the #1060 initial peak rule, including the 8 dB gate
and 12 ms minimum peak spacing, without its coherence or source
filters. Search [9.01,19) at 1 ms spacing over ±2 s. Require four
matches and 70% coverage within 5 ms, with a two-hit advantage over
every lag more than 20 ms from the winner.

Count unique picked peaks within each query. A hit matches the
earlier partner's late times within 1 ms, one-to-one. Recovery
requires at least four hits and 80% of picks correct in a query.
The reference covers 1113 marks in the longer candidate intervals,
including times the shorter query may not cover. The same mark
can occur in different trial denominators. Unconfirmed picks count
against precision even if a real pulse was missed by the reference.

| Input | Issued / queries | Hits / picks | Hits on another track | Recovered |
|---|---:|---:|---:|---:|
| Channel 2 |5/64|72/81|1|5|
| Channel 1 |8/64|95/118|2|5|
| Pooled SW times |44/64|378/388|10|44|
| Reversed intervals on channel 2 |1/64|2/12|3|0|

Channel 2 got 88.89% precision versus the 90% target. Recall across
the reference denominator was 72/1113. Recovery was 7.81% versus
the 40% target. The advantage over reversal stayed positive omitting
any date but missed the 20-point requirement. Shifted receiving
windows issued 8/512. Only 1/18 first occurrences of track pairs
was recovered. None of the eight separate clock-screen queries was
recovered. The [separate recount](id-crossmono-recount.txt) reproduces
the primary channel 2, channel 1, pooled and reversed recovery counts.

## Extra checks after seeing the raw failure

[Density and tolerance](id-crossmono-clutter.txt), frozen at 9b94ec2a3.
At most eight peaks per receiving-file second are retained by
bandpass envelope in the sparse comparisons. Available counts are
reference marks with a peak within 1 ms before lag selection.

| Channel 2 | Tolerance | Available | Hits / picks | Recovered | Shift issues |
|---|---:|---:|---:|---:|---:|
| All |5 ms|1046|72/81|5|8/512|
| All |2.5 ms|1046|197/226|18|9/512|
| Sparse |5 ms|810|282/321|28|3/512|
| Sparse |2.5 ms|810|227/256|25|1/512|

The combined rule missed both precision and recovery. Sparsity
discarded reference marks yet made more queries recoverable.
This pattern is consistent with distracting peaks producing
competing lag maxima.

[Two intervals](id-crossmono-repeat.txt), frozen at c701af9df.
Estimate a common lag center from early and late query marks with
2.5 ms tolerance and allow 10 ms local adjustment. No earlier 705
label, time or fitted lag enters the search. With all peaks, recovery
rose to 31/64 but precision was 319/380 (83.95%). With sparse peaks
it recovered 23/64 with 197/223 correct. Reversals recovered zero.
The all-peak rule recovered 9/18 first occurrences and 2/8 screen
queries. None of these alternatives cleared all targets.

| 2019 | Queries | Raw recovered | Combined recovered | Two intervals recovered |
|---|---:|---:|---:|---:|
| Oct 30 |19|0|9|10|
| Oct 31 |25|2|9|13|
| Nov 2 |2|0|0|0|
| Nov 5 |18|3|7|8|

The receiving channel participates in the four-channel reference.
Early matching and late partner presence select the queries. The
experiments cannot estimate accuracy for arbitrary queries, verify
species or establish identity. [#1622](https://github.com/DenisSergeevitch/whales2human/pull/1622)
tests peak quality on a held site using the same inferred event
references. A test against independent event labels is still needed.

## Replay

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90)
and #1060, #1152, #1600 and #1612. Place the
[pinned timing study](https://github.com/alitsvin/whales2human/tree/c14b613eaa10c27ad0e2dc7a7128647687c0b849/experiments)
at ../research-id-twoarrays and
[the query study](https://github.com/alitsvin/whales2human/tree/f47c032d6d658a842ef06d93dc57db6e2899c8fd/experiments)
at ../research-id-relink. Follow their replays for the original
40 FLACs, track caches and query CSV. Exclude automatic-only files.
From the repository root with Python 3.11, NumPy 2.3.5, SciPy 1.17.1
and SoundFile run

```sh
src=../research-id-twoarrays/experiments
study=../research-id-relink/experiments
data=../inputs/twoarrays
peaks=../inputs/mono1615
python3 -IB experiments/id_crossmono_peaks.py "$src" "$study" ../inputs/dual-audio "$peaks"
python3 -IB experiments/id_crossmono.py "$src" "$study" "$data" "$peaks"
python3 -IB experiments/id_crossmono_clutter.py "$src" "$study" "$data" "$peaks"
python3 -IB experiments/id_crossmono_repeat.py "$src" "$study" "$data" "$peaks"
```

## Delayed verification and error audit

[Post-score plan](id-crossmono-plan.md#delayed-mark-verification-after-the-two-interval-result)
at 20660de6c. Keep the two-interval dense search fixed. For each
late peak compare the observed delay to the median delay of the
other picks. Drop discrepancies over 1 ms and withhold sets below
four picks. The original lag fit uses all marks. This is a consistency
check, not independent prediction.

| Late filter | Hits / picks | Recovered / 64 | Correct picks lost vs dense | Screen hits / picks |
|---|---:|---:|---:|---:|
| None |319/380|31|0|19/29|
| Median |277/317|33|42|16/21|
| Top eight per second |261/300|29|58|16/25|
| Both |229/259|29|90|16/21|

[Full results](id-crossmono-verify.txt). Each added filter cleared
the shifted controls with zero issues and gave no reversed recoveries.
Median retained 10/18 first-occurrence recoveries. Its 87.38% precision
still missed the 90% requirement. Query recovery can rise when fewer
correct marks survive because it depends on the fraction correct.

[Error audit](id-crossmono-audit.txt) at f9566be2b. None of the 40
unconfirmed median picks matched another SW track within 1 ms. Nine
fell within 5 ms of the intended track. On all channels we recentered
the #1060 coherence and direction checks at each selected channel 2
peak, omitting the channel 1 trigger and SNR cuts. Compare to the
mean direction of valid earlier target marks under the 6.5° rule.
The delayed control repeats the check 50 ms later.

| Picks | Count | Coherence passed | Direction fit | Compatible with target | Compatible with another early track |
|---|---:|---:|---:|---:|---:|
| Confirmed |277|274|274|274|0|
| Confirmed +50 ms |277|44|44|0|17|
| Unconfirmed |40|28|25|14|0|
| Unconfirmed +50 ms |40|6|5|0|1|

Directional compatibility is suggestive for 14 picks. The same array
and model helped build the reference. Echoes and nearby sources remain
possible. **All 40 remain errors.** The separate recount covers the dense and
sparse two-interval searches before the delay filter. It does not
test the directional audit.

```sh
python3 -IB experiments/id_crossmono_repeat.py "$src" "$study" "$data" "$peaks" --verify
python3 -IB experiments/id_crossmono_audit.py "$src" "$study" "$data" "$peaks" ../inputs/dual-audio
```

## Separate recount

The [recount script](id_crossmono_recount.py) uses the same query CSV,
reference marks and receiver audio as the main study. It extracts
peaks from the FLACs and accumulates grid votes without importing
the original scorers. It does not reconstruct the upstream reference
tracks. The [output](id-crossmono-recount.txt) reports the one-interval
methods and both two-interval peak densities. Shifted counts apply
the named method to the other eight windows per query.

```sh
python3 -IB experiments/id_crossmono_recount.py "$src/id-twoarrays.csv" "$study/id-relink.csv" ../inputs > ../inputs/crossmono-check.txt
cmp ../inputs/crossmono-check.txt experiments/id-crossmono-recount.txt
```
