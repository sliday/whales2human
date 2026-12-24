# Four clicks gave an unreliable sex cue and made the next click harder to predict

[T-776 · #776](https://github.com/DenisSergeevitch/whales2human/pull/776)
· @Waland2 with OpenAI Codex · [Plan and decisions](../../experiments/rhythm-sex-plan.md)
· [Replay and all misses](../../experiments/README.md#t-776-rhythm-and-sex)

**Retire this rule.** We learned the typical rhythm of the first four
clicks for males and females in one family. On another family it scored
**39.2% balanced accuracy**. Always guessing either sex would score 50%.
On **143 tag turns**, following the first whale’s rhythm only on a
predicted match increased the fourth-click error from **13.23 to
16.81 ms**. It lost to history on all five scoring dates.

**Correction, 23 December 2026.** The timing verdict rests on the
tags alone. [T-1011](../../experiments/s07-join-audit/README.md) found that matching
a clip’s length to a catalogue row does not reliably locate its clicks.
The [maintainer’s independent check](https://github.com/DenisSergeevitch/whales2human/pull/776#pullrequestreview-6471484106)
found the corresponding clicks at the expected position in just one
of the 279 historical clips. **All 2010 timing results below are
sensitivity checks only.** The sex marker uses intervals from the
tables and needs no clip alignment.

This is an exploratory test of [shared rhythm](../current/shared-rhythm.md).
[#535](https://github.com/DenisSergeevitch/whales2human/pull/535) used field
sex to predict click three. [#605](https://github.com/DenisSergeevitch/whales2human/pull/605)
used repertoire variety to predict click two. Here we use one opening,
strip out its speed and predict click four. The recordings overlap.

## Does the same rhythm identify the same sex in another family?

Divide the three gaps by their sum. Average those shares per whale,
then equally by sex. The 2005 family F averages were 42%, 35%, 23%
for females and 34%, 35%, 31% for males. A new opening gets the label
of the nearer average. Even in training the two males differed.
The rule got **53 of 53** right for Thumb and **7 of 39** for Scar.
The [roster](../../SOURCES.md#s776a-field-identities) comes from field
records, independently of this rule.

| Family U, 2008–10 | Field record | Openings labelled male | Correct |
| --- | --- | ---: | ---: |
| Fork 5151 | Adult female | 34/35 | 1/35 |
| Knife 5562 | Adult female | 69/75 | 6/75 |
| Canopener 6058 | Young female | 22/63 | 41/63 |
| Spoon 6035 | Young male | 42/79 | 42/79 |

Average the correct fractions over whales of each sex, then across
sexes. Using only the time from first to fourth click gave 35.5%.
Dropping any U date gave 36.7–41.0% for rhythm. Refitting without one
training whale gave 36.3–41.7%. Of 60 reallocations preserving male
counts in training and U, 46 did at least as well. Even moving the
decision threshold anywhere along this fitted direction after seeing
the answers gave at most **50.8%**.

The two young U whales alone gave 59.1%. Holding family and broad stage
fixed leaves just **two** sex allocations, one as good as observed.
Spoon was a calf and Canopener a juvenile. In their one shared
[S82R recording](../../SOURCES.md#s82r-recording-identifiers) on
11 February 2010 the rule labelled 15/32 of Spoon's calls male,
9/29 of Canopener's and **23/23 of Knife's**. In all three shared
recordings with his mother Fork, Spoon had a lower male fraction than
she did. Family, individual, age and which rhythms were recorded
remain plausible explanations. All historical males were young.

Later F scored 56.8% vs 47.2% for span, with four training whales
reappearing. Six [tag wearers](../../SOURCES.md#s196t-tag-inventory)
scored 59.4% vs 65.9% for span. The only male there, Tweak, was right
on 8/22 by rhythm. Fork went from 34/35 male votes to 43/199 on her
2015 tag. Pinchy went from 69/106 in training and 28/37 later to
30/134 on her tag. Year, sampling context and equipment all changed.

## Did a predicted match help time B's next click?

The selection rule requires A to start up to two seconds before B
and A’s fourth click to precede B’s third by at least 100 ms at the
recorder. Only the tags provide usable order here. Predict the time
to B's fourth, given a marked continuation. **History** takes the median
third gap among the 15 closest 2005 openings by B's first two gaps.
Give one quarter weight to B's most recent eligible third gap within
30 seconds before A when available (5 historical, 126 tag cases).
**Follow** means rescale A's third gap to B's first-to-third duration
and move history one quarter of the way toward that value.
**Match** follows only if the template assigns A the field sex of B.

| Date | Followed / scored | History | Match | Follow all |
| --- | ---: | ---: | ---: | ---: |
| 2010-02-11 (sensitivity) | 16/35 | 10.88 | 11.59 | 11.91 |
| 2010-03-04 (sensitivity) | 5/5 | 14.58 | 20.53 | 20.53 |
| Historical, equal dates (sensitivity only) | **21/40** | **12.73** | **16.06** | **16.22** |
| 2014-04-29 | 1/1 | 17.80 | 28.65 | 28.65 |
| 2015-03-02 | 70/99 | 18.94 | 21.98 | 28.77 |
| 2015-03-19 | 1/2 | 7.50 | 8.61 | 12.05 |
| 2015-03-26 | 16/27 | 11.27 | 12.48 | 15.19 |
| 2015-03-31 | 12/14 | 10.63 | 12.35 | 12.01 |
| **Tags, equal dates** | **100/143** | **13.23** | **16.81** | **19.33** |

Mean absolute error in milliseconds. At the planned coverage, tying
or losing to history or following all retires the rule. The tags clear
the minimum of 20 cases on two dates with both decisions represented
(100 updates and 43 skips). Match improved
7 historical forecasts, worsened 14 and tied 19. On tags those counts
were 26, 74 and 43. Removing any single date or recipient kept the loss
to history. Without the 99-turn day, match still missed by 15.52 ms
vs 11.80. Only two tag cases had a male B. **Incoming tag voices have
no known sex.** Their score tests the acoustic rule alone.

* **Sensitivity only.** The linked clips 655 and 727 both fail the
  crop-position check. They do not establish that Scar preceded
  Fingers or that the cue cleared the 100 ms margin. Using the assumed
  order on historical keys 1609 → 1681, Scar’s rhythm was classified female.
  Following it for Fingers moved 112.4 ms down to 93.6. She took
  130.7 ms. These keys also feature in #535. In the opposite direction,
  on [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue lines
  357 → 358 (header 1), following moved 167.34 to 183.04 ms, close
  to Atwood's 184.63. Lines 612 → 613 moved 129.73 to 155.29 ms
  when Atwood took 129.86.
* In the 40 historical pairs the rule got A's sex right 21 times.
  Using field sex instead gave 13.87 ms and matching stage 14.08.
  Following on opposite votes gave 12.89 ms historically and 15.75
  on tags. Using span gave 16.05 and 17.91. Repeating B's last gap
  gave 54.90 and 151.59.
* **Was there room to win?** Even choosing the better of history and
  following each time with the answer visible gave 10.97 and 12.38 ms.
  The most any selection rule could save at this weight was therefore
  1.76 and 0.85 ms, below the 2 ms candidate target. The observed
  *loss* to history was avoidable. Optimizing one weight for matches
  in hindsight chose .038 historically (12.62 ms) and zero on tags.

## Why the comparison matters

Rotating A openings within day and caller or local role gave an error
as low as match in 8,453/10,000 historical placements and only 20/10,000
on tags, counting the original. On tags, also keeping the same REC gave
266/10,000. Further matching whether each of A's first two gaps was
≤180 ms gave 735/10,000. Those restrictions left 119 then 112 turns
in blocks larger than one, down from 141. Replacing A's third gap
with its 2005 prediction gave 15.05 ms. Shuffling can break shared
pace and local activity. Beating mismatched calls need not beat history.

On 43 turns with ≥15 trials on earlier tag dates, matching also on
preceding movement, activity and onset delay gave a **weaker** baseline.
Match helped against it (21.32 vs 23.85 ms) but lost to following all
(17.56). On those same turns ordinary history gave 9.80 and match
11.15. The [movement comparison](../../experiments/rhythm-sex-plan.md#after-2010-before-tags)
changes both the sample of neighbours and the distance calculation.
It cannot identify an effect of movement.

## Coverage and limits

* Of 4,930 historical [S01](../../SOURCES.md#s01-dominica-dialogues)
  series, 3,773 were outside the roster. Four disputed credits and ten
  inadequate openings left 346 training calls on 14 dates, 252 U calls
  on seven dates and 545 later F calls on 12 dates. Later panels share
  dates. Only the 2005 observations trained the templates.
* Of 343 indexed historical series, 64 lacked clips. The remaining
  279 (1,491 marks) formed 147 fragments. Exclude 147 first starts,
  86 source failures and six late cues. The 40 pairs use 28 fragments
  and five recipients. [Exact audio overlaps](../../SOURCES.md#s535l-clip-links)
  reproduced the relative positions of the clips, leaving the calls
within them unverified. All 279 clip lengths matched the
  annotated span plus a second within one sample. That same duration
  helped link the clips. On channel one just 7/320 mark positions
  passed the peak screen vs 14.25 on average at displaced positions,
  counting reused marks. **No turn passed all seven input checks on
  either channel.** The historical forecast is conditional on the index.
* Use one view on each of six [development dates](../../experiments/README.md#which-recordings-count).
  Of 2,257 series (12,555 marks), block 45 double credits, 48 short
  or invalid prefixes and 31 unmatched or ambiguous
  [S19A](../../SOURCES.md#s19a-retagged-deployment) links as inputs.
  They still interrupt adjacency. Of 862 wearer series, 807 entered
  the marker test. For timing exclude 99 first starts, 12 ties, 1,691
  source or input failures, 200 distant starts, 78 late cues and 34
  competing marks. Five recipients in 31 REC groups scored. No turn
  qualified on 24 April 2014. Neither panel lost a qualifying turn
  to missing B4 or had another mark within 2 ms of B4.
* Requiring A4 at least 100 ms **before B started** gave 23.41 vs
  13.87 ms on 25 historical turns and 15.10 vs 11.91 on 58 tag turns.
  Dropping possible cross-tag disputes using just B's first two gaps
  gave 16.78 vs 13.21 on 141. Dropping a possible echo with nearly
  identical opening gaps gave 16.88 vs 13.29 on 142. With
  [pulse spacing](../current/voice-marker.md) consistent with B and
  different for A, 89 cases on four dates gave 15.40 vs 13.27.
  These checks cannot establish a direct path, a listener's exposure
  or correct source labels. The labels and duplicate checks are
  retrospective. Missing annotations cannot establish silence.

These are reused encounters. B had started and might already have
planned its next click. A stronger test needs synchronized localization
of several age-matched callers of both sexes with the same recipient,
verified arrivals before entry and new dates across families.
