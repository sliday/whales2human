# Optical-table movement coverage in Mauritius vocal sparring

T-2717 · [#2717](https://github.com/DenisSergeevitch/whales2human/pull/2717) · @hey-dmitri with OpenAI Codex · 24 December 2026 · exploratory source eligibility, not a forecast.

**The optical table cannot supply independent silent-recipient observations.** The maintainer independently reproduced all optical counts and found all 1,672 optical-table rows within 1 ms of a validated click-table entry. The video extension is withdrawn from the proposed evidence pending permission and independent visual review. Do not infer results for or against semantic meaning.

## Parent and scope

[S130, Berkenbaum et al.](../../SOURCES.md#s130-mauritius-sparring), recording date 4 May 2023, Mauritius. The closest tests are [#2545](https://github.com/DenisSergeevitch/whales2human/pull/2545) (tempo) and [#2548](https://github.com/DenisSergeevitch/whales2human/pull/2548) ([click-triggered image positions](../failed/sparring-view.md): error 2.047° with partner pace vs 1.974° holding position; retired). The latter specifically requests fixed-frame motion coverage independent of the recipient's clicks. No pace model is repeated here. See [listener forecasts and limits](listener-map.md). Related [plan](../../experiments/mauritius-optical-coverage/plan.md), preserved at [first remote commit](https://github.com/hey-dmitri/whales2human/blob/9b210c79fede7f35f7bdad3324d80ce776681ee6/experiments/mauritius-optical-coverage/plan.md). Optical counts and initial video exploration preceded remote publication; this is not preregistered independent confirmation. The formal fixed-grid review also preceded remote publication of the locally committed plan. 

Credits: Lara Berkenbaum, Hervé Glotin, François Sarano, Walter M. X. Zimmer, Véronique Sarano, Olivier Adam and Pascale Giraudet, [preprint v1](https://arxiv.org/abs/2609.12593v1); the field/video teams Longitude 181, Un Océan De Vie and Label Bleu Productions. Thanks @Shalimov04 for #2548 and prior source audit. No separate source licence identified; the proposed contribution contains our original optical-count code and aggregate audit counts, not source media, coordinates, frames, click times or video annotations.

## Optical-table eligibility

Downloaded the original [optical table](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/ground_truth_optical/localization_optical_dataset.csv) and read the [dictionary](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md). The input hash and exact eligibility rules are in the plan and replay. The table has 1,672 rows; 637 have the two named IDs, finite horizontal and vertical image coordinates, focal and optical-subset flags, and finite receiver time. 471 are in four scenes with both IDs; 166 in groups with one named animal only. The remaining 1,035 do not satisfy strict optical eligibility. There are no within-scene/ID duplicate times among qualifying rows.

| Receiver-clock coverage on 471 qualifying sender rows in the four two-ID scenes | Rows |
| --- | ---: |
| At least one other qualifying mark within 1/30 second | 95 |
| Within 0.1 second | 176 |
| Within 0.25 second | 244 |
| At least one other mark strictly before and after, within one second on each side | 243 |

These are nominal arrival-time comparisons, not emission times or video alignment. The denominator is sender clicks with optical coordinates, not independent events, frames or all calls. Recipient marks are themselves conditional on recipient clicking and retention/localization; therefore even the 243 bracketed cases do not measure the motion of a silent recipient. Bisection counting and SQL existence joins independently agree in every scene/identity/time window. See [per-scene counts](../../experiments/mauritius-optical-coverage/coverage.txt).

## Independent optical recount and permission limit (24 December, after the review)

In [the review](https://github.com/DenisSergeevitch/whales2human/pull/2717#pullrequestreview-6499883638), @DenisSergeevitch independently counted the pinned original optical table and obtained 1,672 rows, 637 qualifying marks, 471 in the four named two-whale scenes, 95, 176 and 244 within the three windows and 243 bracketed within one second, all eight scene/whale rows matching. The reviewer also matched **every one of the 1,672 rows** to a cluster time within 1 ms in the authors' validated click tables. This is additional independent corroboration of click-conditioned sampling, not a movement result, nor independent biological encounters. Our follow-up re-summed the eight derived coverage rows (471, 95, 176, 244, 243) and all scene rows (1,672, 637); the raw match is credited to the reviewer, not re-estimated here.

The reviewer has not independently inspected the four rendered clips and found no permission/licence for that use. We checked [the CIAN site](https://cian.lis-lab.fr/), the [archive](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/), [dictionary](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md), [preprint](https://arxiv.org/abs/2609.12593v1) and candidate [Zenodo DOI](https://doi.org/10.5281/zenodo.21891186). The archive, dictionary, preprint PDF and DOI record could not be opened in this follow-up's web retrieval; the public lab website and the [arXiv nonexclusive distribution licence](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html) do not document a permission for those clips. The [2025 conference abstract](https://doi.org/10.5194/oos2025-1161) is marked CC BY 4.0; that covers the abstract, not automatically the separate 2026 video archive. None establishes permission for the four specific rendered files.

We withdraw the unblinded clip-visibility labels and video replay from the proposed merge instead of asking a reviewer to download uncertain-rights material. The earlier exploration remains recorded in the frozen plan and previous revision `c54728d`; no frame, audio, extract or source file was committed, and no clip was read or re-downloaded for this follow-up. The video evidence has not failed a biological test; its independent validation is deferred. The optical table, its result and original code/output remain unchanged. A specific written permission addressing local review of the four rendered clips, fixed-frame annotation, and publication of derived counts (without imagery or audio) would reopen that extension, with a second blinded annotation. Any further request for original synchronized recordings or media permissions should be bundled into the [existing Toulon/Mauritius request coordinated by @vsem-azamat](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7970625842); no new external contact or data transfer was made here. Do not duplicate the request.

## What could a future test detect?

One encounter gives no independent held-out sample; these counts cannot distinguish a call-induced coordination maneuver from already ongoing social interaction, body orientation, optical selection or camera movement. The optical table does not establish a calibrated audio-to-video emission/arrival timebase, silent-recipient identity, a metric motion endpoint or comparable negative windows. Any fixed-frame test remains prospective pending permitted, independently annotated video. There is no effect estimate, power claim or evidence of absence of an acoustic response.

Next test: obtain independent dates of defined two-identified-whale encounters with common timebase and recipient tracking at a fixed interval regardless of clicking, with camera pose/range or validated camera-invariant relative posture. Before unblinding, freeze a behavior endpoint (e.g. independently rated change in body-axis alignment within a fixed horizon), matched no-call and recipient-history/shared-context controls, minimum independent date support, misassignment sensitivity, noncall timing shuffles and held-out scoring. Until then this is a source coverage audit only, not a claim on conversation structure, behavioral meaning, or coordination.

## Replay

See [input and commands](../../experiments/mauritius-optical-coverage/README.md).
