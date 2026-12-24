# W04 · Could reused peers explain the matched excess?

Owner @SeiOkami with Codex. This is an exploratory audit of the published [T-28 result](../discoveries/fourth-click-new-encounters.md) on the same spent encounters. #28 disclosed 53 comparison slots for 41 distinct mild peers and reported 7 of 19 matched sharp calls reaching seven against 1/3 expected. It averaged up to three mild outcomes for each sharp call and allowed the same mild call to enter several averages. The test below asks whether the excess can disappear when each mild call is used once. [#494](https://github.com/DenisSergeevitch/whales2human/pull/494) addresses merged boundaries, and [#1358](../theories/current/w04-recent-lengths.md) compares recent lengths and third-gap duration. Neither is the matching rival tested here.

## Prediction and inputs

At the fourth annotated mark, require both first gaps to be at least 220 ms and the third to be in [15, 160) ms. Sharp means that the third gap divided by the mean of the first two is below one third. Predict that the same annotated coda reaches a seventh mark before its annotated end. The caller is the anonymous apparent source of that coda. These tables contain no identified recipient, independent source assignment, live time horizon, contemporaneous history or verified recording coverage. A miss means fewer than seven marks in the annotation.

Reuse every published #28 sharp case and date summary from the 1981–1995 and 2018–2020 Caribbean sample outside the W04 launch comparison. The same dates, recordings and potential overlap with whales used elsewhere remain spent. Match only within the original date/location key and original reported top-three edges. Group by physical date for deletion checks, including any blank-location views of the same day. Unknown units and any uncertain cross-date encounter overlap preclude independent group counts. Known before the plan are #28's published aggregates, outcomes described in its report, and table schemas. There is no reserved split or new acquisition.

[Source S28V](../SOURCES.md#s28v-caribbean-repertoires), Vachon et al. (2022), CC BY 4.0, is used only through #28's repository derivatives. Input SHA-256:

- w04-transfer-cases.csv: 71aa89c761d3f69995dafb7bbffcacdb37212b0186289ee23790bb9ee556ac60
- w04-transfer-by-date.csv: 00b83d9c4c84136cede789a64ffd97f14317c1a65000dc792ab079351e32e195

## Frozen comparison

Reproduce #28 by summing exact per-case peer fractions and comparing with date counts, including all sharp rows with no peer. Build a bipartite graph with sharp cases and mild peer IDs. Check that repeated IDs within a date/location key have consistent lengths and that a row cannot match itself or include a duplicate peer. The graph is a restricted set of already published matches. Further eligible peers, absolute peer timing and mild recording identifiers are unavailable.

Within each key, require the greatest possible number of disjoint sharp–mild pairs, each annotated call used at most once. Enumerate the minimum and maximum attainable number of sharp sevens minus mild sevens over all matchings of that size. Outcomes define the bounds only. Sum the key bounds and count pairs and supported days. List no-peer sharp cases and short sharp calls. Report reuse and coverage by date key, and recompute bounds after dropping each physical date.

If any consistency check fails, or fewer than ten pairs from four dates remain in the full comparison, the audit is inconclusive. Otherwise the excess is robust to revised assignments if its lower bound is positive overall and after every one-date deletion. An overall upper bound at or below zero contradicts the excess on this graph. Other outcomes leave the excess sensitive to pairing or date. The interval describes assignment uncertainty on these rows and gives no sampling uncertainty for independent whales.

Planned replay: python -I experiments/w04_disjoint_peers.py from the repository root. Verify the cardinalities and contrast bounds with a separate enumeration. This audit cannot adjudicate coda boundaries, repeated repertoire or caller identity.
