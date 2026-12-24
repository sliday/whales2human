# Plan: do the two views of one coda name the same caller?

@aklto with Claude Code · 2026-12-22 · branch `hear-who-cross-view` · status: **plan, written before scoring**

## Progress check this could move

Stage 1 **Hear**, check **settled** (now 3 of 4). The strongest rival to
the caller credits we use is that they follow annotation habit or loudness
rather than the source. A coda logged on two tags of one day is **one
call by one whale**. A rule that names the caller must therefore name
the same whale in both views, and it must never give the call to both
wearers. That consistency is ground truth we can check without trusting
any label. Arrival order is a physical cue that does not use loudness:
a coda from the wearer of tag A reaches A before B.

**What would pass "settled" (for wearer vs other tagged whale on tag
pairs only):** the frozen per-view rule R2 below, scored on the held-out
pairs, decides at least 30 matched codas on at least 2 held-out dates,
gives the call to two different wearers in at most 5 % of them (Wilson
95 % upper bound at most 10 %), **and** within-excerpt arrival order
agrees with its calls in at least 90 % of at least 10 comparable
cross-call pairs in at least 2 excerpts. Anything less leaves the bar at
3 of 4. Even a pass says nothing about untagged callers.

**Fail:** held-out contradiction rate above 10 %, or arrival concordance
at most 0.60 over at least 10 comparable pairs. **Inconclusive:**
otherwise (including too few decided codas or comparable pairs).

## Closest work (open PRs searched for offset, attribution, both tags, cross-tag, wearer, IPI, clock)

- #1418 (meowfield): level-invariant physical wearer-vs-other attribution,
  inconclusive 3/6 gates. Uses physical features with credits as truth;
  here credits are a rule under test and the truth is cross-view consistency.
- #1538 (alitsvin): pair verification names 20 of 190 omitted-caller
  trials (ID verifier). Different question (open-set caller ID).
- #1512 (boris-timofeenko): overlapping calls are listed in exchanges
  annotated on both tags. Coverage, not attribution.
- #1514 (yesetsissenov): two tags on one Norway whale disagree by seconds.
  Different data; supports reporting clock spread.
- #66 (AlexVolkov31): 45 double wearer credits unresolved by reannotation.
  Here double credits are counted as rule errors, and a frozen IPI rule is
  scored on held-out pairs.
- #1247 (kolascoco), #1572 (ontenkutsenko): pulse spacing as wearer or
  depth information; no cross-view ground truth.
- Merged and closest: T-650 [credit check](../theories/failed/credit-check.md)
  scored two-view IPI votes **against credits** and excluded double
  credits; T-877 [depth credit](../theories/current/depth-credit.md) D4/C6
  split a fitted clock line by credit. This plan treats credits as one
  rule among others, tunes the IPI rule on one date and holds out the rest,
  and uses a clock-free within-excerpt arrival order.

## Data

[S19A](../SOURCES.md#s19a-retagged-deployment) `retag.csv` (SHA-256
`17b37605…069856`, listed in [inputs.sha256](inputs.sha256)). Hebrew
month names in `Date` are normalised (מרץ = 03, מאי = 05).

## Matching (label-free, already run)

[`hear_who_match.py`](hear_who_match.py) reads only `Tag`, `TsTo`,
`nClicks`, `ICI1..40`, `REC`, `Date`. Two rows on different tags of the
same date match when click counts are equal (≥3) and every ICI agrees
within 2 ms. Offsets `tA − tB` within ±5 s of the pair's modal offset
(1 s bins) are kept, then made one-to-one by closeness to the median.

**Already seen before this plan (times only, no labels, no IPI):**
090a/b 176 matches, 119a/b 75, 091a/b 60, 078a/c 9, 078b/c 4, 133a/b 9,
100a/b 1, none on 078a/b, 106a/b, 114a/b. Offsets drift through the day
(090a/b from −1449.806 s to −1449.645 s), but within one excerpt pair the
offsets span at most about 2 ms on most excerpts (10 ms on one 119 and
one 091 excerpt). I have also read the published counts of double
credits on these pairs (T-650 excluded 43; T-877 reports 102 credited on
both tags at a matched time), so the R1 result below is a **recount**
of known material, not a held test. I have not looked at `Focal` or IPI
on matched rows.

## Units

The unit is the **matched coda** (one call, two views). Codas cluster in
excerpt pairs (`REC` on each tag) and dates. Counts are reported at all
three levels. Uncertainty: Wilson interval over codas, plus a bootstrap
over excerpt pairs (2,000 resamples, seed 1).

## Split

- **Development (choose δ):** 090a/b, 31 March 2015.
- **Held out:** 119a/b (29 April 2014), 091a/b (1 April 2015), 078a/c and
  078b/c (19 March 2015).
- 133a/b (12 May 2016): 133b has no `Focal`, so no signature; timing only.
- 100a/b: one match; reported, not scored.

All these dates have been used before by many PRs (see
[which recordings count](README.md#which-recordings-count)). "Held out"
means not used to choose δ, not new encounters.

## Rules

**IPI of a view:** median of `IPI1..IPIn` values that are > 0 and
< 60,000 (drops 0 and 65535); at least 3 needed, else no IPI.

**Wearer signature of a tag:** median view IPI over that tag's rows with
`Focal = 1` that are **not** in any matched pair; at least 10 needed.

**R1 (S19A `Focal`).** Per matched coda: A only, B only, both, neither.
Contradiction = both. Rate = both / (A only + B only + both).

**R2 (per-view IPI, nearest wearer).** On the view from tag X of pair
(X, Y): dX = |IPI − sigX|, dY = |IPI − sigY|. Name X's wearer if
dX ≤ δ and dX < dY; Y's wearer if dY ≤ δ and dY < dX; else nobody.
Joint call: if the two views name different wearers → contradiction; if
at least one names a wearer and there is no contradiction → decided for
that wearer; else undecided. **δ choice on 090a/b only:** grid
{0.025, 0.05, 0.075, 0.10, 0.15, 0.20, 0.30} ms; take the largest δ whose
development contradiction rate (contradictions / (decided +
contradictions)) is ≤ 5 %; if none, the smallest δ. Frozen before any
held-out score is printed.

**R2-own (secondary).** Same δ; a view says "own wearer" if dX ≤ δ.
Contradiction = both views say own.

## Arrival check (clock-free)

Within one excerpt pair, take codas the rule calls for A's wearer (i)
and for B's wearer (j) with |tA,i − tA,j| ≤ 30 s (drift ≤ about 0.2 ms
at the 5.6 ppm seen on 090). Concordant if offset_i < offset_j −
0.1 ms, discordant if offset_i > offset_j + 0.1 ms, tie otherwise.
Concordance = concordant / (concordant + discordant), also by excerpt.
For R1, calls are single credits; for R2, decided joint calls.

## Strongest competing explanation and what this cannot exclude

- **Close wearers.** If the two wearers are within about a metre along
  the line between the tags, true calls give arrival differences under
  the timing noise, and concordance falls toward 0.5 even for correct
  calls. So low concordance with many ties is inconclusive, not a fail;
  only strong discordance fails. The ICI disagreement between views
  (reported) sets the timing noise scale.
- **Shared processing.** Both views may come from one annotation pass
  using pulse spacing; then IPI agreement between views is not
  independent. Reported as a limit.
- **Untagged callers.** A third whale can make a call logged on both
  tags; consistency cannot check "nobody" answers.

## Products

`experiments/hear-who-clocks.tsv`: per tag pair and excerpt pair the
match count, first time on tag A, median, minimum, maximum and SD of the
offset; per tag pair the OLS drift (ppm) and residual SD. Times only.

## Commands

```sh
python3 -I experiments/hear_who_match.py RETAG_CSV OUT
python3 -I experiments/hear_who_score.py RETAG_CSV OUT/matches.csv
```
