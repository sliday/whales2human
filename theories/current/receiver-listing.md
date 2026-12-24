# T-2304 · Does earlier receiver motion predict two-tag coda listing?

**Inconclusive.** None of the three reused Dominica encounters provided a matched pair of calls listed and unlisted on the second tag. The test required at least ten pairs overall and at least two per encounter. The pre-arrival motion contrast was not scored.

[PR #2519](https://github.com/DenisSergeevitch/whales2human/pull/2519) · @SeiOkami with OpenAI Codex · 2026-12-24
· [Frozen plan](https://github.com/SeiOkami/whales2human/blob/b46edc29bec485e250c242d21ce4280088d88ae8/experiments/receiver-listing/plan.md)
· [Decisions recorded before scoring](../../experiments/receiver-listing/method-note.md)

## Where the contrast disappeared

Both classes start with an annotated coda credited to the wearer of A. A disjoint set of common codas brackets the projected time on B. Class 1 has a uniquely linked non-wearer mark on B. Class 0 has no onset listed within 0.25 s of the projection. Stop at conflicting credit, a nearby unmatched mark, or a competing click. The catalogue does not establish audibility or which whale heard the sound.

| Encounter | Tags | A focal starts | Clock exclusion | Collision | Ambiguous | Listed / unlisted on B | After sensor gates | Matched pairs |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a/b | 111 | 25 | 2 | 70 | 14 / 0 | 11 / 0 | 0 |
| 2015-03-19 | 078a/c | 92 | 77 | 4 | 1 | 1 / 9 | 0 / 0 | 0 |
| 2015-03-31 / 04-01 | 090a/b | 182 | 86 | 17 | 32 | 47 / 0 | 0 / 0 | 0 |
| Same encounter | 091a/b | 110 | 40 | 8 | 26 | 36 / 0 | 0 / 0 | 0 |

As required by the [recording rules](../../experiments/README.md#which-recordings-count), a compatible B mark inside the clock window that both tags credit to their wearers cannot enter either class. The [owner review](https://github.com/DenisSergeevitch/whales2human/pull/2519#pullrequestreview-6490286046) corrected the earlier total of 86 to **84 of the 129 ambiguity exclusions**. The independent checker counts 64, 0, 8 and 12 on 119a/b, 078a/c, 090a/b and 091a/b respectively, using equal click counts, every gap within 2 ms and onset within 0.25 s of the projection. A separate post hoc check across same-day tags, with equal click count and every gap within 2 ms but no clock constraint, flagged three further potential conflicts among the 98 listed candidates. All three were on 091a/b and had already failed the moved-tag screen. They cannot supply an opposite-class pair when that screen is lifted. None of the nine class 0 candidates had such a same-day counterpart among the available annotations. The check can flag similar distinct codas, and missing or differently cut copies can leave a source dispute undetected. Class 0 therefore denotes an unlisted onset in the registered clock window.

Three of 107 acoustic candidates failed the attachment or recording-time gate and 93 intersected a piece marked as moved in the S06 behavior table. Removing the moved-tag veto left **95 listed and 9 unlisted**. The nine were all 078a → 078c from one annotated exchange, and the single listed call on that encounter was 078c → 078a. In a post hoc check the nine projected onsets span 75.6 s. The first pressure sample at or after each projected onset put 078c no deeper than 1.1 m, with eight of nine shallower than 1 m. The [S19A source note](../../SOURCES.md#s19a-retagged-deployment) and [T-1487](deaf-surface.md) document missing annotations at such shallow depths. The comparison would confound listing with calling direction and provides no test of listing during comparable surface annotation effort. The independent census found zero opposite-class edges passing the direction and motion-history calipers, even allowing row reuse. The March 31/April 1 encounter contributed 83 of the 98 listed calls and zero unlisted calls before the sensor gates. Dropping it does not create a comparator. All three encounters had zero pairs with either clock shift, a wider correspondence window, non-focal calibration anchors or the past-only sensor gate.

In a post hoc [check suggested by the owner](https://github.com/DenisSergeevitch/whales2human/pull/2519#pullrequestreview-6490453522), 078c lists eight codas between the first and last projected onsets of the nine unlisted calls (758.807–834.442 s on 078c, S19A rows 1478–1485). Over the corresponding interval on 078a, the table lists 45 codas (3225.6685–3301.271 s, rows 1338–1382). Both counts include the endpoints and use row 1 for the CSV header. The exchange was partially annotated. A future test needs a record of annotation effort near the surface.

The planned comparison tests whether B moves differently **before** an A emission that will gain a B listing. [#2304](https://github.com/DenisSergeevitch/whales2human/pull/2304) addresses clock and activity coverage, [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) shallow listing, and [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) time windows around B's listings. Holding A's listed emissions fixed here could distinguish listing selection from a response, given comparable examples in the same direction. Shared dive state and changing distance or orientation remain alternatives. With no pairs, neither an effect estimate nor encounter sign-flip interval is defined.

## Replay and a deciding observation

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment), credited to the field and annotation teams in the source ledger, and [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) v2 native acceleration and pressure. Verify the pinned releases with the scorer. S06 carries CC BY 4.0. S19A is linked through the ledger. All dates were used previously. No source rows are redistributed.

From the repository root, provide a local folder of the eight named MAT files and the retag CSV. Both scripts use NumPy and SciPy on one thread.

```text
python -I experiments/receiver-listing/score.py --s06 S06 --retag retag.csv
python -I experiments/receiver-listing/check.py --s06 S06 --retag retag.csv
```

The primary script returns 0/0/0 pairs. Its feature self-check corrupts later samples for 107 projected emission times. The first self-check used bitwise equality across different array layouts, which was too strict for floating-point means. A fixed absolute tolerance of 10⁻¹² resolved that assertion. This changes neither eligibility nor the support count. A separate source re-read and enumeration verifies the class counts and zero feasible edges, with and without the moved-tag veto.

A deciding observation requires verified sender timing, continuous synchronized receiver audio and stable receiver sensors. In the same calling direction, obtain source emissions with and without B listings during comparable movement states and documented annotation effort at the surface as well as at depth.
