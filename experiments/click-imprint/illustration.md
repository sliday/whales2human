# Does the sensor pick the whale named in a published example?

**It picked the named side on 19 of 45 codas. Always picking the tag ending in b gave 34 of 45.** A reader can now check 15 of the 51 conflicting wearer credits against printed coda numbers. Beguš and colleagues supplied those names. They could have made mistakes or relied on some of the same evidence as the table.

[T-2648](../../discoveries/click-imprint.md) · [rules and selection history](illustration-plan.md) · [sensor output](illustration.txt) · [spectrogram output](panels.txt) · @gulldan with OpenAI Codex · 25 December 2026 JST · exploratory on three previously used dates

## Which calls are these?

[Beguš and colleagues](../../SOURCES.md#s293p-paired-click-spectra) illustrate sperm whale codas and name several animals. We read the numbers printed by the figures and checked them against [Assayag and colleagues' table](../../SOURCES.md#s19a-retagged-deployment). Of 172 distinct examples with full names, 127 had no second view by [#1940's rule](../../theories/current/cross-view-callers.md). **45 have a match**, 244 clicks on each recorder. Thirty have a wearer credit only on the named side. Fifteen give both wearers credit. None of those 15 has the name on side a. A choice of b would agree every time even if the sound carried no identifying information.

- **Six of six double credits on 1 April 2015.** [Figure S3, p. 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC12594577.1/opmi-09-1849-s001.pdf#page=4) attributes 7655–7660 to Sam. The records on TBB's tag are 7564–7569. This agrees with [#71's pulse comparison](../../theories/current/voice-marker.md). The authors used arrival angle, channel delay, frequency and pulse intervals when assigning calls (supplement p. 2). This makes agreement a potentially circular check on pulse spacing. Photographs support presence at the surface.
- **Nine of 37 on 29 April 2014.** [Figure 3d](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594577/#F3) and [Figure 5b with the accompanying text](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594577/#F5) name TBB for 8566–8571 and 8624–8626. They correspond to 8471–8476 and 8530–8532 on Sally's tag. The figure also names TBB for 8546–8560 with only her side credited. Those fifteen paired annotations give timing on both sides, though [#293](../../theories/current/paired-turns.md) lacks a second set of spectra for that comparison.
- **Zero of eight on 31 March 2015.** Here both choices occur among the singly credited examples. [Figure 3b](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594577/#F3) names Pinchy for 7059, the [W02](../../discoveries/dive.md) example on line 2152 in [S01](../../SOURCES.md#s01-dominica-dialogues), line 2118 in S19A. Its pulse spacing is [atypical for Pinchy](../../theories/current/pair-voice.md). The other disputed W02 line 2100 maps to 7007, outside the printed set. We leave both disputed.

## A check with the name hidden from training

On each instrument we learned a signed pattern of acceleration changes around **search clicks**, excluding blocks within 60 seconds of any annotated coda on that tag. We compared the two projections at the listed coda marks. A positive difference favours the published name. Rank 1 would mean a larger difference there than at all 322 displacements of both views by 1–17 seconds. We required rank 4 or better along with sign, omission, gap-order and magnetic controls. This compares complete recordings retrospectively.

| Printed name, recorder | Date | Codas favouring name | Always b | Clicks per side | Named minus other, acceleration | Rank of difference / 323 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| TBB, 119b | 29 Apr 2014 | 11/24 | 24/24 | 125 | −0.426 | 258 |
| Pinchy, 090a | 31 Mar 2015 | 4/11 | 0/11 | 55 | −0.909 | 234 |
| Fork, 090b | 31 Mar 2015 | 1/4 | 4/4 | 34 | −1.216 | 243 |
| Sam, 091b | 1 Apr 2015 | 3/6 | 6/6 | 30 | −0.229 | 187 |

**None passed.** Weight each name equally and the comparison is 39.30% against 75%. Dropping each date in turn gives 8/21, 14/30 and 16/39, all below always b. Adjacent dates, repeated animals and many marks in one bout preclude treating these as independent trials. Among the double credits the count is 9/15. On the one date with names on both tags, the pooled score favours the opposite device for both whales. Reversing the decision after seeing these outcomes would give 26/45.

The Fork example shows why a strong peak alone can mislead. The *other* sensor ranked fourth at the actual marks, Fork's thirtieth. Reversing the gaps in each coda still produced a difference of −1.234. For TBB the 15 singly credited codas give −0.903 and the nine double credits +0.289 (rank 156). Removing a whole bout can change the sign. The six-coda stretch with a positive score 8566–8571 ranked 57th. Removing the noisy 8571 from the full 24 left −0.367.

Dropping nearby competing rows removed 8546, 8550, 8551 and 7065. TBB and Pinchy still gave −0.415 and −0.672. Retraining away from pressure flags removed two blocks on 119b, giving −0.421. Removing all placements touching those flags left rank 196/243 with the original weights. The test uses no pressure. The [wear and posture estimates](../behaviour-labels/README.md) do not guarantee a steady mounting. All three dates include a tag with possible movement on the animal. Direct paths, echoes, another whale and missed marks remain unresolved. Nothing here establishes which animal heard or reacted to a coda.

## The unnumbered example

[Supplementary Figure S10](https://pmc-oa-opendata.s3.amazonaws.com/PMC12594577.1/opmi-09-1849-s001.pdf#page=7) attributes a run of 17 codas to TBB, recorded on both devices. [#293](../../theories/current/paired-turns.md) proposed 8610–8626 and 8516–8532 by hand. [#487](../individual-followup.md) also discussed spectral changes. We asked whether each printed image retrieves the proposed sequence **on its own recorder** among all 7,077 consecutive windows of 92 click spectra. The plot removes real timing. We use spectral shape to check identity of the excerpt. It gives no range estimate.

**Both targets ranked second.** Scores were 0.7868 against 0.8022 and 0.8237 against 0.8252. Each winner starts one row earlier in the sorted table and one slot earlier in the image. It keeps 91 of 92 clicks at exactly the same positions. The left winner crosses an ID jump from 8574 to 8610. Treating the stored first pixel row as the top before correcting the two negative PDF scales gave ranks 5,512 and 3,526.

A separate fixed grid (15 ms clips with 25 ms at each end) put both targets first. The methods mention 25 ms gaps for manual labelling. Putting them between all 17 codas would require 1.78 s, longer than the 1.43 s shown. One column falls exactly on the ±1 ms boundary. Including it gives 0.72941 and 0.74913, omitting it by floating-point rounding gave 0.72925 and 0.74913 with the same ranks.

**After seeing the one-slot miss**, we checked the visible marks. Only positions 1–92 of the 95 nominal positions (starting at zero) have any ink within 2 ms. At these positions both targets rank first, scoring 0.7868 and 0.8237 against 0.3281 and 0.4316 on the other device. Both still rank first when we drop any one coda. Even in 14 five-click codas after removing coda, position and frequency means, the aligned score between the two tables is 0.327 against at most 0.127 for the tested rotations. The match is plausible. The initial test failed.

Conditional on these IDs, all 17 give double credit. Three overlap Figure 5b, bringing coverage to **29 of 51** if the remaining 14 are counted. All 29 still favour b by published attribution. Acceleration gave −0.800 (rank 276) in this run. The test on the 45 printed examples uses only explicit IDs and requires no match to Figure S10.

## Replay

Run from the repository root using [these inputs](README.md#inputs-and-commands) for S429C and S06 (only a and b on 119, 090 and 091). Save [S19A](../../SOURCES.md#s19a-retagged-deployment) as `$D/S19A.csv`. The last argument for the W02 lookup is optional. This part does not need OSF. Verify the manual transcription against the figures with [the ID list](illustration-plan.md).

```sh
uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 \
  python -I experiments/click-imprint/illustration.py "$D/S429C/clall.txt" "$D/S06" \
  "$D/S19A.csv" "$D/S01/sperm-whale-dialogues.csv"
```

For the optional image comparison save the original supplement and clickspec.csv from [S293P](../../SOURCES.md#s293p-paired-click-spectra). The script checks the hashes before opening them.

```sh
OPENBLAS_NUM_THREADS=1 uv run --no-project --python 3.12 --with numpy==2.2.6 --with pymupdf==1.26.4 \
  python -I experiments/click-imprint/panels.py "$D/opmi-09-1849-s001.pdf" "$D/clickspec.csv"
```

Separate implementations agreed on the matched examples, sensor contrasts and ranks, the stored and displayed image order, and the one-column boundary. These are checks on the computation using the same recordings.
