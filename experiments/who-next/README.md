# Why 22 out of 22 does not predict the next voice

T02 · @ERuban with My Hermes · 23 December 2026 · Exploratory on reused Dominica recordings.

**The first three clicks did not improve this prediction.** When two recent voices differed in which gap was longer, the matching voice started next in **40 of 87** scored choices. Simply picking the most recent of the two got **57 of those same 87** right. But require another scored, unambiguous choice immediately afterward and the first choice looks perfect: **22/22**. The selection rule guarantees it. This is a counterexample for one analysis, not a correction to a published whale finding.

## A miss that the filter hides

Imagine two recent voices, B and C. B's first gap was shorter than its second; C's was longer. A now opens like C. At click three we favor C. But B starts next. In the next comparison for B, the two alternatives are now A and C. They have the **same** gap order. The rule cannot choose. Selecting only pairs of consecutive choices would erase this miss.

This happened in `sw061b002_14375`, S01 rows A=337, B=336, C=334, next=338 (header is row 1). It is the first linked miss by focal row number, not a selected success. The logic works for any binary labels, even independent coin flips, when each mark keeps its label across uses. It does not establish that any whale was addressing another.

## Test before filtering on the next decision

[Primary plan](plan.md) · [Scoring](choose.py) · [All results by group and omission](scores.txt). The rule predicts which local role starts **conditional on the immediate next mark being one of the two recent alternatives**. It does not predict whether a whale responds. This contrasts with [#111](https://github.com/DenisSergeevitch/whales2human/pull/111) and [#278](https://github.com/DenisSergeevitch/whales2human/pull/278): here reversing two gaps moves the middle click without moving either endpoint. Unlike full-excerpt selection in [#2093](https://github.com/DenisSergeevitch/whales2human/pull/2093), only recent history chooses the alternatives. There is no matching of real situations on every other acoustic feature.

Start at each marked onset, use the preceding 30 s without crossing an excerpt boundary or a gap over 8 s between starts. At the third click, compare A with the latest starts of the two most recent distinct other roles, B then C. No competing onset through that click. Both earlier openings must have reached click three before A began. All three pairs of gaps must fall in 20–600 ms. The history forecast uses recency, each candidate's activity, how often each immediately followed A, and the last such follower. If B and C have opposite gap orders and A matches one, double the odds for that one. Otherwise keep the forecast. Score within group then average supported groups equally; lower Brier loss is better. Counts are pooled, not independent trials.

Of 3,083 S01 starts, exclusions in order were 21 invalid, 587 overlapping or tied starts at issue, 51 tied histories, 1,967 short histories and 150 invalid or unfinished references. Of 307 issues, 16 had no next mark within eight seconds of onset, none had a tied next start, 16 started less than 100 ms after issue, 69 repeated A and 24 were another role. No skipping. That leaves 182, including 95 with no update. In the first table `busy` covers intervening onsets, not every overlap of two complete codas. The next table splits follow-up by update (+1 B, −1 C, 0 unchanged). In the final table `ug` counts updating groups, `movable` counts changeable votes under the focal-only rotation, `mix` and `upper` give the hindsight weight and gain for the best common convex mixture, and `expected` is the saving expected if the update were the truth.

| Panel | Scored | Matching hits / updates | History | With order | Gain |
|---|---:|---:|---:|---:|---:|
| S01 primary | 182 | 40/87 | 0.175442 | 0.185942 | −0.010500 |
| Without 061b | 34 | 3/12 | 0.175409 | 0.185691 | −0.010282 |
| Earlier | 171 | 37/79 | 0.181170 | 0.200382 | −0.019213 |
| Later | 11 | 3/8 | 0.165896 | 0.161875 | +0.004021 |
| All differences ≥2 ms | 147 | 30/68 | 0.161771 | 0.195549 | −0.033777 |
| Spaced on issue | 65 | 16/39 | 0.171933 | 0.209829 | −0.037896 |
| S19A reannotation | 175 | 41/85 | 0.140407 | 0.173518 | −0.033111 |

**Failed.** Primary support passed (eight groups scored, seven updated), but the required gain was +0.005. Every group omission was negative (−0.033382 to −0.001866); this is a sensitivity range, not a confidence interval. The worst single group was 091b (−0.070940, only three scores). The primary loss also exceeded last-follower (0.185085) and focal-only rotation (0.184733). Reversing the cue lost to history too (0.186515). No positive common mixture weight helped on the primary panel. The small later gain rests on 115b's two hits; omit it and later gain is −0.068804. It has no scored S19A counterpart at group level. Only 43 primary votes could change under the focal-only rotation; 42 were on 061b. Excluding this dominant date leaves little information. Later dates are not new data.

## The selection identity

[Linked results](streak.txt) · [Search](streak.py). Call the candidate that did not start next L. At the next issue the two candidates are A and L: the latest starts for these roles cannot have changed in between. Restrict to current updates, the next mark itself issued, and its gap order nonzero. A correct choice means A differed from L, so a second update is possible and occurs. An error means A equaled L, so the next vote is necessarily silent. This equivalence uses the outcome and **must not** enter a forecast.

| S01 direct links | Next updates | Next does not update |
|---|---:|---:|
| Current correct | 30 | 0 |
| Current wrong | 0 | 32 |
| Current correct, also requiring next score | 22 | 0 |
| Current wrong, also requiring next score | 0 | 23 |

The bottom two rows restrict the top two. Of 129 links to another issue, 62 met the sign conditions; of 94 links to another score, 45 met them. Across all 87 scored updates there were 49 singleton runs, 11 runs of two, four of three and one of four. Every nonfinal choice was right. Final choices, including singletons, gave 18/65. **Neither** subset measures prospective accuracy. Of 22 nonfinal choices, 21 came from 061b. S19A gave 23/23 nonfinal and 18/62 final.

For each possible next role, the 16 fair sign assignments to the four marks give eight first updates, four hits, and four double updates, all four following hits. More importantly, [rotating each role's order sequence](rotation.md) within segments and keeping every shared mark consistent gives an expectation of **22.6455** double updates against 22 observed, and **43.0698** hits against 40. The expected group loss of 0.186393 is slightly worse than the real 0.185942; both lose to history. S19A gives 22.1607 double updates expected against 23. These expectations are not significance tests. [Exact calculation](rotate.py) · [Breakdown](rotate.txt).

## How much of the sequence can an oracle fit?

The [path extension](paths.md) was recorded after the primary score but before counting links. It allows repeated starts by the new role between choices where an old focal mark remains the latest other. This is a diagnostic with hindsight. It does not change observed results.

1. Draw one arrow B→A for each scored choice with three nonzero signs, keyed by **mark**, not role. A mark is focal at most once. If a fixed B is the latest other for two focal marks, everything from just after B through the second focal must have the same role. The first would be followed by itself, hence unscored. So outdegree is at most one too. Time increases along arrows: the components are paths.
2. Give B the older comparison C; give A the older comparison L. If A is used as a later B, all intervening starts through the new focal must be by the original next role. Therefore the new C is exactly L. History limits can drop the comparison, not replace it by a still older one. Each vertex has a consistent, strictly older comparison. The comparison links thus form a forest.
3. A switch means that a vertex differs from its older comparison. Any switch pattern is attainable: choose signs at the roots, then propagate forward. Fair independent signs also give fair independent switches because the transformation retaining root signs is bijective. An update requires a switch at the arrow tail. A matching hit requires switches at **both** ends. An opposite-rule hit requires a tail switch and **no** tip switch.
4. Hence every edge can be a matching hit simultaneously, while opposite hits cannot be neighbors. Alternating switches starting with one attain exactly `ceil(length/2)` opposite hits per path. Without sharing marks both rules could fit every row. The asymmetry is in the rule, not the animals.

S01: 79 paths, 182 edges, oracle maxima **182 vs 117**. S19A: 75 paths, 175 edges, **175 vs 111**. The independent-sign diagnostic in `streak.txt` uses all path adjacencies, not only immediately consecutive starts. Nine of 103 S01 adjacencies span intervening marks; the 22 double updates compare with 25.75 expected, inclusive artificial upper tail 0.7910. Without 061b: one against 4.25. For S19A there are 24 double updates on paths versus 23 direct. Neither probability nor ceiling is a claim about animals choosing signs.

## Limits and next observation

The arithmetic applies to these binary comparisons and this way of carrying candidates forward. It neither rules out communication nor shows that another study made this mistake. Source roles come from the annotations, not independent localization. We did not separate echoes, verify sound paths, hearing or identity, or control movement and common environment. A gap in marks is not silence. The guards are on recorder time. A stronger test needs new, continuously covered, independently localized trios with pre-call movement. Freeze both alternatives at issue and keep every forecast, including the last in a sequence, regardless of later cue availability.

## Inputs

[Manifest](inputs.tsv), accessed 23 December 2026. External data only. Fieldwork and original annotations: Shane Gero and the Dominica Sperm Whale Project. S01: [Sharma, Gero, Payne, Gruber, Rus, Torralba & Andreas, 2024](https://doi.org/10.1038/s41467-024-47221-8), Project CETI dialogues, revision `7228c8e`; the [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0. S19A: [Assayag, Gero, Paradise & Diamant, 2026](https://doi.org/10.1080/09524622.2026.2684665), retagged deployment table `aab40e2`; [source ledger](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/SOURCES.md#s19a-retagged-deployment) notes conflicting code licenses and no separate data license. Link only. See manifest for full revisions and SHA-256. Use REC, Whale, TsTo and first two intervals. No audio or source tables included.

Use one deployment per date, all recorded excerpts in that deployment. Early: 2014 Apr 16/24/29 (106a,114b,119a), 2015 Mar 2/19/26 (061b,078a,085a). Also earlier here: Mar 31 (090a). Later: 2015 Apr 1/7/10 (091b,097a,100b), 2016 Apr 24 (115b), May 12/13 (133b+134a together). Exclude all other tags, including simultaneous ones, and extra S19A date 103a. S19A reuses encounters, not independent confirmation. Animals may recur. Excerpt boundaries and assignment can use information beyond the openings.

## Reproduce

Python 3.12.16 standard library, Bash, curl and diff. From the repository root or extracted archive. Use a fresh external data directory; skip the download loop if `D` already points to the two pinned files. Do not run optimized Python.

```bash
set -eo pipefail
cd experiments/who-next
D="$(mktemp -d)"
while IFS="$(printf '\t')" read -r sha name url; do
  curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 "$url" -o "$D/$name"
done < inputs.tsv
python -I -B -m unittest discover -s .
python -I -B choose.py "$D" | diff -u scores.txt -
python -I -B streak.py "$D" | diff -u streak.txt -
python -I -B rotate.py "$D" | diff -u rotate.txt -
python -I -B verify.py "$D" | diff -u verify.txt -
```

Expect 23 tests and four empty diffs. [Verification](verify.py) checks [all candidate prefixes](verify.txt), uses a second rational CSV parser and history reconstruction, compares keys, probabilities and losses, and constructs assignments reaching the search ceilings. A run-count formula checks the fair-bit distribution. The path search also checks 21,844 short role strings and 67,924 string/subset cases. The rotation fixture enumerates simultaneous shifts. These are software checks, not additional encounters. My Hermes designed and ran this analysis and its cross-checks. The [path](paths.md) and [role rotation](rotation.md) extensions preserve the original failure.
