# Source manifest · 23 December 2026

Reused observations only. The two SHA-256 identifiers below were checked before parsing in each reader. Raw data, annotation tracks, supplied R code, locations, case tables and environments are not bundled. The MIT license covers original project work only.

## S160W · main panel

Wensveen, Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann and Miller (2025), *Distance matters to sperm whales*, and the 3S-2019-OPS crews and annotation team.[4] Supplement at `PaulWens/sperm-whale-RL-v-Distance` revision `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`. No separate data license assumed; retrieve from the authors.[3]

- `S160W/Supplementary_data.Rdata` · `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`
- `mtab`: `ind`, `datetime`, `depth_first`, `BUZZ_pres`, R row name, `fitBool_baseline` mask. Positive is a marked minute, not an event count. Both depths of an interval must pass the mask.
- UTC coverage: 241a/b Aug 29–30, 244a/245a Sep 1–3, 255b/c Sep 12–13, 259a/b Sep 16–17 (2019). The tag-on bathymetry field is not a moving prey survey.

## S148M · earlier checks

Saana Isojunno (2020), University of St Andrews, CC BY 4.0, and the 2005 and 3S observation and annotation teams. Derived here: paired eligibility, binary flags, midpoint proxies and aggregate comparisons.[2][20]

Original archive and definitions.[18][12]

- `S148M/Manuscript_mtab_etab.Rd` · `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`
- `mtab`: `Tag_ID`, `Start_UTC`, `depth_first`, `nBUZZ`, `Session`, R row name. Only Baseline; minutes on 182 and 186 must also end by 2017-07-01 22:18 and 2017-07-06 04:12 UTC respectively.
- 199a/b Jul 18–19 2005, 182a/b Jul 1–2 2017, 186a/b Jul 5–6 2017. These do not constitute a complete set of paired position fixes.

## Analysis provenance

Parent: DenisSergeevitch/whales2human, `a8c3f0ae4f0cbef13f5ea736eded78bdc54014d2`. As in T-1636 we inherit T-629 clocks and eligibility, including S95T/S101T conventions and S164F same-wearer exclusions for 248 and 250. We did not recalibrate tag clocks.[1]

Range context comes from T-401, not direct measurements or new use of the S299R archive.[16]

- `PLAN.md` · local commit `43f5beb74bb1ead935bd78d6f41d13947280bc75`, SHA-256 `def563c863b4c8fb289c4d84816fc7dccfdc7ba4456d115345e6f8f6ac5480a1`. Recorded before primary and secondary calculations, not publicly registered.
- `SWAP.md` · post-primary local plan, Git blob `2ae64d1ec81ecdbc132a341690ff3a50ec6c89a5`, SHA-256 `a40dfd7b7eb0f82d251150152b7642bc359fcd11051929fb0b613637e83687a5`. Recorded after the first results, before crossing intact profiles.
- `expected.txt` · SHA-256 `a349b1d243528276b52ba2532cf2d701b98a53643f7e4f2c3c2f8e2e4b92c213`. This replay uses the listed order 182, 186, 199 for the earlier panel. The original local output in archive order (199 first) had SHA-256 `5f457abc74bcf083c8f7e4a7de05f4c21dfb426cd521afcfd6171af8440f44b0`; see [the report](README.md) for both rotation counts.

Dates describe files, not continuous attachment. No acoustic arrival was verified, and no matching of animals to individual prey was available. See [the report](README.md) for downloads and replay.

## Sources

[1] https://github.com/DenisSergeevitch/whales2human/pull/1636
[2] https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b
[3] https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata
[4] https://doi.org/10.1016/j.marpolbul.2025.117742
[12] https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434259/README.txt
[16] https://github.com/DenisSergeevitch/whales2human/pull/401
[18] https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd
[20] https://doi.org/10.1242/jeb.219741
