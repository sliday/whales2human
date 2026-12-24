# Plan · Are coda types prefix-free within a clan?

T-1815 · Owner @siriusfreak · exploratory structural test on reused catalogues

## Strange hypothesis

A listener cannot use a coda's identity before its end if a shorter coda can also be the beginning of a longer one. A **prefix-free** repertoire would avoid that ambiguity: within a clan, no shorter type's complete rhythm should match the opening of a longer type after a single tempo adjustment. This resembles a comma-free code's boundary advantage, but the test here is only the prefix condition, not full self-synchronisation or concatenated-code decoding.

A positive result would be a structural property of annotated coda-type templates. It would not show that whales know types, predict endings, or use the property in communication.

## Competing explanations

1. **Prefix-free repertoire:** ordered rhythm separates complete short types from longer openings more than expected from their interval multisets.
2. **Arbitrary rhythm ordering:** the same median gaps in another order produce as many collisions. Permuted templates are the primary comparison.
3. **Catalogue construction:** whole-call clustering, annotator boundaries and click-count selection can create or remove prefix relationships. Any result is conditional on these labels and does not establish an evolved code.
4. **Shared universal endings:** a long final gap or slowdown may reduce collisions. The permutation control preserves each type's interval multiset but deliberately not that ordering; a positive result would specifically implicate order, not duration or click count alone.

## Data and templates

- S02 Pacific v2, SHA-256 `96bbf264…4acf`: `clan_name`, `coda_type`, `nclicks`, `ICI1–30`, `date`.
- S01 DominicaCodas, SHA-256 `53dd44fb…6b45`: `Clan`, `CodaType`, `nClicks`, `ICI1–9`, `Date`.

Use positive complete intervals only. Exclude unknown/blank/`#N/A` clans or types. For each clan × type, take the elementwise median gap vector. Require **at least five calls on at least two recording dates**. No model fitting, no held-out threshold tuning and no individual-call prefix matches are used.

Every archive is previously examined. S02 is primary; S01 is a separate structural transfer, not independent biological replication of a recipient response.

## Frozen collision rule

Within each clan, compare every ordered pair of templates A (shorter, `m` gaps) and B (longer, `n > m` gaps).

1. Take B's first `m` gaps.
2. Fit one scale `s = median(B_i / A_i)`, with ordinary upper median for even `m`.
3. Require `0.5 ≤ s ≤ 2`.
4. A is a prefix collision of B if every `|B_i − s A_i| / (s A_i) ≤ 0.10`.

Score collisions and eligible ordered pairs per clan and archive. The 10% tolerance and scale limits are fixed now. Print every real collision with clan, both types, gap counts and scale.

## Permutation comparison

For each archive independently, generate **200 decoy repertoires**, seed 20261224. In each replicate independently permute the gaps of every clan-type template with Fisher–Yates. This preserves each template's click count, total duration and median-gap multiset, and preserves clan/type sample sizes. Recompute all collisions and eligible pairs from scratch.

Report real and decoy collision rates, decoy median and 5th percentile, and the fraction of decoys with no more collisions than real. Also report each clan's real rate and leave-one-clan-out real rates as influence diagnostics.

## Gates

Coverage requires at least five clans and 100 eligible ordered pairs in S02, and at least two clans and 20 pairs in S01. Otherwise the corresponding panel is **inconclusive**.

`Prefix-free structure supported` requires all:

- **G1 primary:** real S02 collision rate ≤ the decoy 5th percentile and at least 50% below the decoy median.
- **G2 transfer:** the same two conditions hold in S01.
- **G3 influence:** removing any one S02 clan leaves the real rate ≤ the corresponding decoy 5th percentile (decoys recomputed for each omission).

If coverage passes but the real collision rate equals or exceeds the decoy median in either archive, the hypothesis **fails structurally**. Any other unmet gate gives **inconclusive**. A zero decoy median makes the relative-reduction gate undefined and therefore inconclusive; zero real collisions alone is not enough.

## Sensitivity, not gates

Report 5% and 15% tolerances and a version using type templates only from types with at least ten calls. No threshold is selected because it looks favourable.

*Post-scoring wording correction: the original phrase “individual call templates” was imprecise. The implemented sensitivity uses clan-type median templates from groups with at least ten calls, not every call as a separate template. This sensitivity enters no gate; the correction changes no score.*

## Verification and limits

A second implementation will rebuild medians, scale fits and decoy distributions from the plan. It must reproduce every real collision and summary. This checks arithmetic on the same catalogues, not biological replication.

Strongest limitation: coda types and boundaries are themselves derived from whole annotated rhythms. A prefix-free template set could be a catalogue artefact, and a colliding set does not prove listeners confuse codas. A decisive recipient test would freeze boundary predictions before the final click on independently segmented new recordings.
