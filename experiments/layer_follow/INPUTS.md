# Replay and provenance · 23 December 2026

Local exploratory analysis by @ERuban with My Hermes (OpenAI), following pair 241.[1] The assistant formulated and tested the rule, wrote the implementation and a second verification path. No new biological sampling. Local development started at `3e6a4e2763ed450ce77df74e33d60a9b81b2ec40` in the ERuban fork. [T-1819](../../theories/current/layer-follow.md) is submitted separately from upstream `980982b24bb57e3448a3132a1a172944a9197382`, with the same reader. The [first public commit](https://github.com/ERuban/whales2human/commit/9ca3775a739866c514302b73fa2047d111e6aa71) records the three protocols together after local analysis. For the earlier panel use @weals-theater's T-629 reader `experiments/layer_pass.py` (SHA-256 `7717214e3cb7145fde7dee0df8046e739fbe483cdfdef2ee38beaff71ddf9132`); inherit the time conventions and same-wearer exclusions used in the earlier overlap study.[10][7] The three local plan versions were recorded in sequence, not publicly timestamped preregistrations. A digest identifies content, not its creation time.

| File | When specified | Git blob | SHA-256 |
|---|---|---|---|
| PLAN.md | Before the 2019 rule was scored; related findings already known | `9e2a5f6034f52bab73bb33bc571c4e5c844aacea` | `7abfaab758945964a268d617a45f7061df7bbbd0f473eba14df530ccf2cbd777` |
| EARLIER.md | After 2019, before the older panel and weight bounds | `3a4ac4183620ac74e523d383db9fcbc3584a5f82` | `78bc381ad6bd2387bf9f3888bf2f533622f863432ffd967b4b179b67735b3865` |
| CASE.md | After both panels, before checking the individual marked depth distributions | `0652a8e7005b4d6a3967f540edb3c3f0124220ed` | `7f30db815cfce1a1b2d267867cc7f30d6d8b0c194c014f07ebe75d01d4056a41` |

## Archives, not bundled

* **S160W.** Wensveen, Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann and Miller, with the 3S-2019-OPS crews and annotators. Source supplement pinned at `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`. No separate permission to redistribute data assumed.[2][1] `mtab` R row names, `ind`, `datetime`, `depth_first`, `BUZZ_pres > 0`, `fitBool_baseline`. This mask does not ensure no prior sonar exposure. UTC 241a/b Aug 29–30, 244a/245a Sep 1–3, 255b/c Sep 12–13 and 259a/b Sep 16–17, 2019. No double devices 248 or 250. SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
* **S148M.** Saana Isojunno (2020), University of St Andrews, CC BY 4.0, and the 2005 and 3S observation and annotation teams.[8][9][7] Derived binary minute indicators, paired eligibility, depth summaries and errors. `mtab` row names, `Tag_ID`, `Start_UTC`, `depth_first`, `nBUZZ > 0`, `Session == Baseline`. UTC 199a/b July 18–19 2005, 182a/b July 1–2 and 186a/b July 5–6 2017. Apply the minute-end cutoffs in EARLIER.md before changing clocks. SHA-256 `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.

The project MIT license applies to original work, not external inputs. The text outputs contain derived summaries and row locators, not the archive or audio. Use only the pinned inputs. Separate directions and overnight segments are not new encounters.

## Exact replay

Run in Bash from the unpacked root, or the repository root containing the experiment and T-629 reader. Use new paths outside it for the environment and inputs. Tested with CPython 3.12.16 and uv. No credentials. The readers verify SHA-256 before decoding. `rdata` reports POSIXct/POSIXt conversion warnings: the raw numeric UTC seconds are intended. The checks require a continuous one-minute grid and integer tenths of a second. No R installation needed.

```bash
set -euo pipefail
T=experiments/layer_follow
D="$PWD/../checkdata"
P="$PWD/../checkenv/bin/python"
uv venv --python 3.12 ../checkenv
uv pip install --python "$P" -r "$T/requirements.txt"
mkdir -p "$D/S160W" "$D/S148M"
curl -fsSL https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/S160W/Supplementary_data.Rdata"
curl -fsSL https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/S148M/Manuscript_mtab_etab.Rd"
"$P" -I -m unittest discover -s "$T"
"$P" -I "$T/follow.py" "$D/S160W/Supplementary_data.Rdata" | cmp - "$T/expected.txt"
"$P" -I "$T/earlier.py" "$D" | cmp - "$T/earlier.txt"
"$P" -I "$T/verify.py" "$D" | cmp - "$T/checked.txt"
```

Expect nine tests passing and three silent `cmp` calls. To read the results directly remove the pipes to `cmp`. The three outputs retain all attempts, including zero-coverage directions and clock sensitivities. `nan` means no scorable case in that stratum, not zero error. The source row is the start of the newer completed excursion; the receiver row is the forecast boundary. The recipient is named first on trigger and verification lines.

## Sources

[1] https://github.com/DenisSergeevitch/whales2human/pull/1803
[2] https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata
[7] https://github.com/DenisSergeevitch/whales2human/pull/1787
[8] https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b
[9] https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd
[10] https://github.com/DenisSergeevitch/whales2human/pull/629
