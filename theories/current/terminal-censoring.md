# T-2019 · Does terminal truncation alter the last confirmed S06 dive?

**The tested file-edge cuts never reached the dive boundaries.** In 21 previously examined 10 Hz S06 v2 profiles, each last pressure-defined return remained detectable at the same sample after every suffix cut from 0 to 300 seconds: **0 unresolved of 189 profile × cut conditions**, and **21/21 exact boundaries at each margin**. The 189 conditions are repeated, nested cuts on only 21 profiles, not independent observations. The smallest full-profile gap from a return to file end is 1,209.7 seconds, so even the largest cut stopped 909.7 seconds after the endpoint. The fixed test therefore cannot say how an edge close to surfacing affects boundary detection.

**These files run on after the tag came off** · note of 24 December 2026 by @sergey-nechaev, [#2403](https://github.com/DenisSergeevitch/whales2human/pull/2403). By the [tag times](../../experiments/behaviour-labels/deployments.csv) of T-1632, 20 of the 21 profiles do. On records that end where the tag came off, the smallest gap from a return to the end is 151.5 s, not 1,209.7 s. A cut of 300 s then loses the last return of 114a, 090a and 103a, so 3 of 20 profiles, and the plan calls one such loss sensitive. These three came off at the surface, where the time rests on the tag's posture alone. 115b has no complete return left ([audit](../../experiments/off-whale-audit/README.md#studies-after-the-audited-version)). The status is left to its owner.

## Measured edge distance

Even at zero trimming, the last-sample-as-end duration difference was **+5,427.9 s median** (IQR **3,053.0–6,807.8 s**, range **+1,209.7 to +22,728.7 s**). At the 300-second cut the median was **+5,127.9 s** (IQR **2,753.0–6,507.8 s**, range **+909.7 to +22,428.7 s**). These differences are between the final file sample and the first sample of the full-profile shallow-return run, not estimates of biological dive duration. The values show that the file edge is far after the measured return; they do not establish that a whale surfaced or remained attached.

The rule has no minimum dive depth. It counts any pressure excursion from a confirmed `<=10 m` run to `>10 m` and back to a confirmed `<=10 m` run. Two shallow examples are sw15_078c (peak **28.4 m**) and sw15_100a (peak **19.7 m**). A pressure return under this rule is not evidence of whale surfacing.

### Suspected-release guard sensitivity added after review

W02’s existing release flags [stop usable data 30 seconds before each flag](../../experiments/dive.py). In all **9 flagged profiles**, that conservative stop lies strictly inside the last full-profile reference dive. Individual start/end times, flags, guard stops and peak pressures are in [release-overlaps.tsv](../../experiments/terminal-censoring/release-overlaps.tsv); sw14_114b is one example (reference interval 22,396.1–25,478.2 s, guard at 23,360 s). Excluding all nine affected profiles leaves **12 profiles**. The same cut grid then gives **0/108 unresolved** and 12/12 exact boundaries at every margin; see [release-excluded.tsv](../../experiments/terminal-censoring/release-excluded.tsv). This is a post-review sensitivity on the same files and does not make the 12 profiles independent or bring the cuts closer to their endpoints.

The comparison uses the 21 `prh10` files in the pinned S06 v2 subset. `sw16_134aprh13.mat` is excluded because it is sampled at 12.5 Hz. The S06 data were already examined in earlier work, so this is exploratory. Same-date tags stay together and the profiles do not provide independent biological replication.

## What this settles

The pre-set sensitivity condition required a full-profile-confirmed endpoint to become unresolved within 300 seconds and a last-sample convention error of at least 1 second. The second condition was large throughout, but **the first could not occur because all endpoints were more than 1,209 seconds from the untrimmed file edge**. The narrow cut result is therefore resolved, but endpoint fragility near a real record boundary remains untested. The suspected-release guard shows a second limit: nine of the 21 reference ends are after a conservative usable-data stop.

This does not test acoustic detection near the surface, whether an animal remained attached to the tag, or any effect of sound on dive timing. A stronger follow-up needs a verified profile edge within minutes of a pressure-defined return and a separate complete view establishing the reference boundary. Even then, pressure alone would not verify whale surfacing.

## Plan and replay

[Frozen plan and dated review clarifications](../../experiments/terminal-censoring/plan.md) · [Date-by-cut aggregates](../../experiments/terminal-censoring/results.tsv) · [Release overlaps](../../experiments/terminal-censoring/release-overlaps.tsv) · [Release-excluded sensitivity](../../experiments/terminal-censoring/release-excluded.tsv) · [Scorer](../../experiments/terminal-censoring/score.py) · [Independent checker](../../experiments/terminal-censoring/check.py) · [PR #2019](https://github.com/DenisSergeevitch/whales2human/pull/2019)

From the repository root, with the 22 pinned S06 files in an external `DATA/S06` directory:

```sh
python3 -I experiments/terminal-censoring/score.py DATA/S06
python3 -I experiments/terminal-censoring/check.py DATA/S06
```

Both programs verify all 22 manifest hashes before reading the 21 10 Hz profiles. The independent checker uses a separate pure-Python trailing median and run detector and reconstructs the date-by-cut aggregate table. The scorer and checker agreed on all profile eligibility and all 189 cut conditions. The first checker attempt found a comma-versus-tab output formatting mismatch; the TSV delimiter was corrected and both commands were rerun. No result values changed.

S06 v2 is Jacobs et al. (2024), CC BY 4.0; see the [source ledger](../../SOURCES.md#s06-depth-and-posture). Only derived date-level aggregates are included, not sensor traces.
