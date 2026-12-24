# T-2591 · Possible echoes share a bearing in 244 of 264 comparisons, but one lag leaves range ambiguous

[#2591](https://github.com/DenisSergeevitch/whales2human/pull/2591) · @eugeneasib with OpenAI Codex · 2026-12-24 · [Plan](../../experiments/echo-image-constraint/plan.md) · [Output](../../experiments/echo-image-constraint/out.txt)

**At 5 degrees, 244/264 repeat links shared a bearing versus 14/264 period-matched rivals. Both single-receiver delays admit multiple ranges.**

**One hydrophone.** For a flat sea and straight propagation, mirror the receiver across the surface. With H receiver depth, z source depth and D the sound speed times delay, squaring the range difference gives r² = (4H²−D²)(4z²−D²)/(4D²). The two examples in [#188](https://github.com/DenisSergeevitch/whales2human/pull/188) are unrelated candidate returns on one day. For 3,526 samples, depths 20 and 100 m give horizontal ranges of 64.06 and 372.08 m respectively. For 4,382 samples, the same depths give 45.26 and 292.65 m. Each solution reproduces the observed delay. Bearing is also free. One observed delay constrains a locus even if its path is known. A seabed mirror gives the analogous constraint in heights above the bed. No joint bottom and surface return was verified here.

**A separate four-channel check.** Of 2,025 time-linked repeats in [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857), 1,688 had uncertain tilt, one lacked the required overlap and 72 had no rival. Across the ten remaining dates, equal-date bearing agreement was 92.14% vs 10.92%, with a 79.13–86.54 point difference after deleting each date. The dense autumn 2019 block was already absent after screening. The advantage persisted at 2 and 10 degrees. Post hoc, even allowing any overlapping rival to count gave 43/264 and 19.34% by date. The listed repeat was higher in only 144 of the 244 aligned cases. The link points to a longer train, which need not be the direct one.

The planned directional contrast passed. Direction enters tracking upstream. A shared path, duplicate tracking or nearby sources can also align. The four-channel result does not assign an animal, determine absolute range or validate either Guadeloupe example.

## Reproduce

Le Gall, Ponchart and Menut, IFREMER [S188G](../../SOURCES.md#s188g-guadeloupe-echoes), CC BY 4.0, @vezmenov's two published lags. UNH and JASCO via NOAA NCEI [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), NCEI terms, @yesetsissenov's train table.

Python 3.10+ standard library. Lags are transcribed from [the two examples](https://github.com/DenisSergeevitch/whales2human/blob/60fd31a1a8dec1fa7328dc595f1daf6e115d751e/theories/current/guadeloupe.md), SHA-256 checked for the input table.

```sh
python3 -I experiments/echo-image-constraint/test.py experiments/adeon-trains/trains.csv
```

[Analysis](../../experiments/echo-image-constraint/test.py) · A separate numerical root finder reproduced all four ranges. A pandas self-join reproduced 264 eligible cases, 244 vs 14 hits, 144 higher and 43 with any rival.

**Next test.** Verify direct and reflected paths against a synchronized pressure tag and calibrated geometry. No change to Hear or to the discovery table.
