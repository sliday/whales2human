# [T-2073] Does a partner’s spatial word predict the next route term?

Owner: @SeiOkami with Codex. Pre-score reanalysis of the already-used HCRC Map Task annotations. No whale outcomes are in scope.

## Question and closest work

When a speaker next names a direction in the same dialogue, does their partner’s most recent direction word match that choice more often than the speaker’s own earlier direction word, after conditioning on the target speaker’s annotated dialogue-move class? The prediction is a positive partner-minus-self match advantage, with giver→follower and follower→giver reported separately. This is a human negative control for role-conditioned spatial-word transfer; it cannot show that whale calls have lexical meaning.

Closest work: #1533/T-1533 uses the first word of every run as an anonymous symbol in a role-pooled transition test; #2010/T-1533’s new role-direction check splits that same test by giver/follower direction and excludes move labels. #2045/T-2045 audits participant/map splits and lexical overlap, without a timed partner-word transition statistic. This plan tests an exact, predeclared spatial lexicon, aligned move labels and the target’s own prior word. All HCRC results are exploratory because the corpus was already used in T-1533 and T-2045.

## Data and eligibility

Use the pinned HCRC Map Task NXT v2.2 archive, SHA-256 `d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416`, source S1533M, CC BY-SA 4.0. Keep the archive outside Git; publish aggregate derived counts only. Use all 128 dialogues. The dialogue’s participant group is the grouping unit (16 groups; group means reported, no claim of independent recordings). Speaker role is the corpus `who` value: `g` giver or `f` follower.

Use timed `tu` tokens with numeric start/end, `end ≥ start`, text matching lowercase `[a-z']+` after casefolding, punctuation flag not true, and POS code not `.` or `CD`, following T-1533. Spatial lexicon, fixed without corpus inspection: `left, right, straight, up, down, north, south, east, west`. Assign a token its enclosing move’s `label` only when exactly one distinct move label is aligned; drop tokens with zero or multiple labels. No audio or transcript excerpt is used or published.

An opportunity is a target spatial token t for which (a) the target has a prior spatial token b in `[t.start−30 s, t.start)`, (b) the other speaker has a spatial token a in `(b.end, t.start)`, and (c) a and b have different words. Choose the most recent a and b by end time; ties break by source file order. The pair’s candidates are the exact lower-case word in a (partner) and b (own history). Score each as 1 only if it exactly equals t’s word. Opportunity contribution is partner-match minus own-match. Stratify by `(target role, t’s move label)` and average eligible strata equally within each participant group; include strata with at least five opportunities. Require ≥20 opportunities in each of ≥12 of 16 groups and ≥4 eligible role×move strata overall, else report “inconclusive: coverage” with no relaxed rule.

## Comparison, shuffle, and decision

Primary statistic is the equal-weight mean of the 16 group means. Report each group and both role directions. As the move/context control, make 999 shuffles of partner candidate words without replacement within each dialogue × partner-cue move label × target move label stratum, using `random.Random(20261223)`. Keep target words, own-history candidate, times, roles, move labels and opportunity counts fixed. Singleton shuffle cells stay fixed. The shuffled statistic is the equal-weight mean of group means; the one-sided tail is `(1 + shuffles ≥ observed)/1000`.

Call this human control positive only if observed partner-minus-own advantage is >0, at least 12/16 group means are positive, and the shuffle tail is ≤0.05. Otherwise it fails to demonstrate this transfer at this corpus/lexicon/annotation resolution. The role-direction difference is descriptive, not a second success criterion. This comparison conditions on dialogue move and recent own spatial word but cannot rule out finer physical route progress, which the released annotation schema does not encode as timed direction steps. It therefore does not reproduce or supersede #61’s route-disjoint audit.

## Replay and provenance

After plan clearance, use a standard-library parser and a separately written aggregate checker. Exact replay commands are `python -I experiments/spatial_word_role.py --archive "$MAPTASK_ZIP"` and `python -I experiments/spatial_word_role_check.py "$MAPTASK_ZIP"`, where the caller supplies the archive path outside the checkout. Verify the archive digest before reading; a digest mismatch stops. The source has no audio in this archive. No source rows, words, names, locations or local paths may enter the public tree.

## Dated implementation notes — 2026-12-23

The initial plan commit `b48eac6a542e39a52680237ef34981aad8a7a7df` defines the historical primary: score all group×target-role×target-move strata with at least five opportunities, shuffle partner labels within dialogue×partner-cue-move×target-move cells, and leave singleton cells fixed. A later clarification commit `cd382c3d7a03a647bc3f5da45030ef5f9d2bbe14` added target role to shuffle cells and dropped small cells from group means. This was post hoc and is a sensitivity only; it does not replace the original primary. The scorer also initially missed words when a move-span endpoint referenced silence/noise rather than a word. The final reader indexes all timed-unit elements for span boundaries; the separately written checker agrees.

The first exploratory output used the wrong shuffle rule and incomplete span joins (2,533 opportunities, +0.068438, 15/16 positive groups) and is invalid. A subsequent strict alternative before the span-join fix gave −0.291989 on 2,533 opportunities (845 scored). The corrected historical primary is 3,260 opportunities, 2,927 scored, +0.109590 and 14/16 positive; the post hoc role-preserving + small-cell exclusion sensitivity is 845 scored and −0.072359. These distinctions are reported on the result page.

The shuffle starts from opportunities where the partner and own-history candidate words differ, then permutes partner words without preserving that inequality. A shuffled partner word can therefore become equal to the own-history candidate. The shuffle tail is a decoy-alignment comparison, not proof of transfer or evidence that a real partner cue changed the next choice. Physical route progress is also not encoded as timed direction steps. Interpret the positive primary as a qualified annotation-level human control only.

After Draft [#2073](https://github.com/DenisSergeevitch/whales2human/pull/2073), the provisional `[NEW]` title became `[T-2073]`; scientific rules and inputs did not change.

See the [review recount](../theories/failed/spatial-word-transfer.md#timing-and-shuffle-recount-in-review) for the exact replay boundaries and shuffle-cell counts.
