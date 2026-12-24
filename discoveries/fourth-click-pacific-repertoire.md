# W04 · Pacific type and clan labels give answer-conditioned descriptive breakdowns

**Status:** exploratory descriptive analysis · [T-86](https://github.com/DenisSergeevitch/whales2human/pull/86) · owner @siriusfreak.

The original main-Pacific W04 comparison was weak: **5/19 matched sharp cases reached seven clicks versus four expected**. This analysis describes how exact `coda_type` and broader `clan_name` matching partition that already-published result. It is not a new encounter test, a real-time repertoire control or evidence that type explains the forecast.

## Result

| Mild-peer restriction | Matched sharp reaching seven | Exact expectation | O−E |
| --- | ---: | ---: | ---: |
| Ordinary same-date rule | **5/19** | **4** | **+1** |
| Same `coda_type` | **2/14** | **2** | **0** |
| Same nonmissing `clan_name` | **4/18** | **3** | **+1** |
| Ordinary reference on the same 14 type-matched cases | **2/14** | **1.5** | **+0.5** |

The opening-only implementation check reproduces **24 sharp and 87 mild** cases. Five ordinary sharp cases have no peer. Ten have no same-type peer; six have no same-clan peer when empty and `#N/A` labels are missing. Type restriction changes six of 24 peer lists, but **only one—source row 3517—changes among the 14 type-matched cases**.

Thus half of the original +1 disappears in the full type-conditioned table because five ordinarily matched cases are dropped. On the retained 14, the ordinary reference gives **2 versus 1.5**, while type restriction gives **2 versus 2**; only one peer list changes. These are different selected comparisons, not one controlled estimate.

## Why this cannot establish a repertoire explanation

`coda_type` is an answer-conditioned full-call label. In the opening-filtered source, types **48 and 412 always have four clicks**, while **83 and 87 always have eight**. The other observed labels likewise map to fixed click counts in this source. Conditioning on such a label therefore uses the endpoint being predicted.

The **2 versus 2** result is descriptive. It cannot show that an early four-click rhythm adds nothing beyond repertoire, because repertoire was not supplied as information available at click four. Clan labels and the **4/18 versus 3** comparison are also exploratory source annotations, not a validated real-time alternative.

## Reproduce

Use [S02](../SOURCES.md#s02-pacific-codas), `pacific_coda_data.csv` version 2. Standard library only:

```sh
python3 -I experiments/pacific_w04_repertoire.py \
  "$D/T86/pacific_coda_data.csv" \
  --csv experiments/pacific-w04-repertoire-cases.csv
```

The script verifies SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` and prints the three original scores, the same-14 ordinary reference **2 versus 1.5**, one changed retained peer list and the answer-conditioned type/click mapping. The [manifest](../experiments/pacific-w04-repertoire-cases.csv) publishes every sharp case, outcome, labels and ordered peer lists with exact expectations. The plan is preserved at `experiments/pacific-w04-repertoire-plan.md`.

A second implementation reproduced the original scores and all 24 rows. The paired-14 diagnostic and type-length mapping were added after maintainer review; they do not alter any original case, peer or outcome.

[Original W04](fourth-click.md) · [Source credit](../SOURCES.md#s02-pacific-codas) · [PR #86](https://github.com/DenisSergeevitch/whales2human/pull/86)
