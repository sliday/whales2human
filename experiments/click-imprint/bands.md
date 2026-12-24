# Is the gap-order result carried by the tail-beat band?

**Moving the faster part of the recording costs 15 percentage points on the accelerometer, even when the slow motion stays exactly in time.** Moving only the slow part costs less than a point at the 0.9 Hz split. Both sensors show this dependence. We can separate two parts of the measurement. The whale and the attachment can both move quickly.

[Finding](../../discoveries/click-imprint.md#what-moved) · [Method](bands.py) · [All 12 tags and checks](bands.txt)

| Sensor and split | Intact | Move faster | Move slower | Faster alone / shifted | Slower alone / shifted | Dates with larger loss moving faster |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Acceleration 0.9 Hz | 65.26% | 50.20% | 65.17% | 66.01 / 49.74% | 51.80 / 48.70% | 8/9 |
| Acceleration 1.5 Hz | 65.26% | 50.47% | 64.12% | 63.71 / 49.20% | 54.52 / 50.39% | 8/9 |
| Magnetic field 0.9 Hz | 63.51% | 51.02% | 64.39% | 64.62 / 51.65% | 51.79 / 49.84% | 7/9 |
| Magnetic field 1.5 Hz | 63.51% | 49.60% | 63.30% | 65.25 / 50.74% | 50.87 / 50.06% | 8/9 |

These are equal-date choices of the original over the reversed gaps in 2,445 late blocks. At 0.9 Hz the difference between the two losses on acceleration was 14.96 points, 13.50–16.93 omitting one date. The exception was 26 March 2015. Two of 512 assignments of signs to the date differences gave a mean that large. On the magnetic sensor 16 and 24 April 2014 were exceptions. Both sensors pass the displacement criteria below at both cutoffs. Moving only the faster acceleration by a quarter second instead gave 37.44% at 0.9 Hz. A periodic wave can reverse a timing choice after half a cycle.

**Limits.** Taking second differences already emphasizes fast changes. The comparison measures what this particular decoder uses. The slower component trained separately still carries some information. The analysis cannot exclude faster harmonics of swimming, a repeated body movement or vibration transmitted to the device. It cannot date an effect before or after a click. Every centred filter uses later samples.

## Rules

25 Dec 2026 JST. @gulldan with Codex. Exploratory follow-up. This page consolidates the local decision at `8ab8f1679` before calculating the band scores. The scores were known when preparing this compact replay. A is acceleration and M is magnetic field. The [T-2648 gap-order comparison](order-plan.md) on nine reused Dominica dates gave 65.26% on A against 49.85% shifted and 63.51% on M. [#1793](../../theories/current/click-stroke.md) on the same archives found that the tail-beat phase from 0.08 to 0.30 Hz modulates the hunting gaps. Both effects are known. Here the *actual* slow waveform, its detailed relation to the marks, the fitted full sensor template and both candidates survive intact while we move just its faster complement. A score unchanged after moving the faster component would challenge a local rapid transient. A large loss with little effect moving only the slow component would argue against the slow recorded motion alone. No assignment to a body part, caller or listener.

**Inputs.** Same source credits, versions, clocks, tag names and nine dates as [order](order-plan.md#other-dates-in-the-same-archive). [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) Marques et al., [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al./DSWP v2 native A and M and sampling rate fs, [S1821W](../../SOURCES.md#s1821w-wear-estimates) @yesetsissenov. Sort unique S429C marks. Use 134ad only for 134a, at 12.5 Hz, others at 10. Use all 12 tags including 106b and 114b. Fixed axis reflections have no effect, published heading and pitch not used (#2654, #2647). Same 48-mark blocks starting at first mark of each run split at gaps outside [0.25,1.5] s. Discard remainders and require whole block within [wear start+48, end−48]. Early ends before untrimmed midpoint−60, late starts after midpoint+60. At least 20 early and 20 late blocks per tag. Require pinned inputs and the same 2,005 training and 2,445 test blocks, otherwise stop.

**Frequency comparison.** For each tag and each axis of A then M, compute the centred second difference d at native rate r in double precision. Use only finite input within the support of comparisons, stop if violated. Split d into L and H=d−L. L is the sum over j=−12r,…,12r of d[n−j] with weights proportional to sinc(2cj/r) multiplied by Kaiser window beta 8.6 of length 24r+1, normalized for unit DC. sinc(x)=sin(pi x)/(pi x). First c=0.9 Hz, chosen above the fundamental and twice the highest stated frequency. Repeat at 1.5 Hz (including up to five harmonics) with no change to the decision. Show max |response−1| over 0–0.60 Hz and max |response| from c+0.30 Hz to Nyquist on the r/131072 grid. The 12 s filter support never bridges the two halves. This is a centred analysis including measurements after a click.

**Scoring.** Keep the full [order template](order-plan.md#one-comparison) fitted to unaltered early d for this tag and sensor. At each candidate click, use five three-axis samples centred there (−2…+2 samples) with linear interpolation at r × seconds. Normalize each 15-vector to unit length, keeping zero zero. Average 48 vectors per block. Fit w to the early mean of the aligned block vectors minus the mean of the two ±17 s alternatives for each, solving covariance w = mean with population covariance plus identity times 0.1 × trace/15. Rescale w to unit regularized standard deviation. Score the higher dot product on the late true times versus the reversed gaps (first and last fixed), ties half. Report the full signal and its two shifts. Then, before unit normalization, sum L at the original marks with H at marks shifted ±17 s for both candidates, and vice versa. Apply the same w, no refit. Repeat for smaller shifts ±0.25 s as a descriptive timing check. Separately retrain and score within L alone and within H alone using original times and ±17 s negatives for calibration as usual. Report original and mean ±17 s scores for each pure band. No fitting across tags. Show first losing full-signal block per tag or zero if none.

**Decision.** Primary A, M is an adverse control. Average hits within tag, then equally per date then equally across dates. Count the decoder as depending on fast timing only if, for both cutoffs, moving H by ±17 s (average two scores) loses ≥5 percentage points, moving L loses <2 points, H alone with refit beats its negative by ≥5 points and the difference between the two displacement losses is positive on ≥7/9 dates. Require the three mean inequalities also on dropping each single date and on giving May 12–13 a single mean vote. Show exact sign-flip rank among 512 date signs for the H vs L displacement contrast and error on omitting a date. Display pooled counts. An M success defeats specificity to acceleration. Fast content can still come from movement of the animal, orientation, local vibration, unresolved aliases or the electronics. A frequency split cannot by itself tell them apart. A second implementation was planned for the core numbers.

## Replay

Use [the order test inputs](README.md#inputs-and-commands), with D outside the checkout.

```sh
C=experiments/click-imprint
OPENBLAS_NUM_THREADS=1 uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 \
  python -I "$C/bands.py" "$D/S429C/clall.txt" "$D/S06" > "$D/bands.txt"
grep -E '^(percent|positive|passed)' "$D/bands.txt"
```

Compare with [bands.txt](bands.txt). The first four lines check the filters. Each tag row then gives hits for full, shifted, moving fast or slow by ±17 s, moving each by ±0.25 s, slow alone and fast alone each paired with its shift control. The last entry is the first loss. The mean and sensitivity rows give percentages or differences in percentage points. The original order output was reproduced byte for byte after sharing the input reader. Independent code reproduced every tag's ten counts and first loss in all four conditions. No new dates.
