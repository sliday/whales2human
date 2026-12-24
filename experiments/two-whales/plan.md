# Plan: does the "99.4% individual whale identification" of Bermant et al. 2019 hold on days the network has not seen?

**Exploratory.** Designed by Claude Fable 5.2, carried out by Claude Opus 5.6, for @solucas1. Committed before the checks on invented data and before any score on the real names.
The recordings are the S01 Dominica dates that many pages here have used.

## 1. The claim

Bermant, Bronstein, Wood, Gero and Gruber 2019, *Scientific Reports* 9:12588, https://doi.org/10.1038/s41598-019-48909-4 (open access, PMC6715799).

Abstract, exact words:

> "(3) 'individual whale identification' where we obtained 99.4% accuracy using two Dominica sperm whales."

Results, exact words:

> "Evaluating the networks using 8,032 codas labeled by coda type, 1,898 codas labeled by clan class (949 belonging to each class 'EC1' and 'EC2'), and 516 codas labeled by whale identity (258 belonging to each whale #5722 and #5727), we obtain respective accuracies of 97.5%, 95.3%, and 99.4%."

> "Given the relatively small number of codas labeled by whale ID, we opt to evaluate the model using the entire dataset."

> "In addition, the results of the clan class and whale ID analyses indicate clan-level and individual-level characteristics of sperm whale vocalizations, in accordance with the findings of 43,44. Thus, not only do our results provide novel computational methods and techniques; they also offer important biological insight into sperm whale vocal behavior."

References 43 and 44 are Oliveira et al. 2016 and Gero, Whitehead and Rendell 2016. Both are about a whale's own way of making a coda of a given type.

The published program does what the text says. In `RNNClassifier.py`, function `train_model_id`:

```
model_id_fitting=model_id.fit(x_id_data, y_one_hot, epochs=net_id_epochs, shuffle=True, verbose=1)
metrics = model_id.evaluate(x_id_data, y_one_hot)
```

The same 516 codas are used to fit and to score.

## 2. Why it matters

- This is the first machine-learning paper of the group that became Project CETI. The 99.4% is in its abstract and is the number later papers repeat when they say a network can tell individual sperm whales apart from coda timing.
- In this repository the question "can a coda tell us who is calling" sits under every test that needs a caller. `discoveries/published.md` lists "Codas carry cues to the unit and to the individual" as supported by several studies. Our own tests on the same catalogue found much weaker numbers (28% against 12.5% for eight names, #1275; 58.6% that reversed when one unit was removed, #1201). A printed 99.4% and our 28% cannot both describe the same thing. Nobody here has checked which one the 99.4% is.
- `SOURCES.md` says of this paper: "We did not use this study's code, models or supplementary data." So it is unaudited here.

## 3. The suspected flaw and the rival explanations

The network has about 856,000 parameters and 516 codas, and it is scored on the codas it was fitted to. Three rival explanations of 99.4% do not need any "individual-level characteristic" that carries to a new recording:

| | Rival | What it predicts |
| --- | --- | --- |
| R1 | **Memory.** The network stores the 516 codas. | High score on the fitted codas even with whale names shuffled. Lower score on codas left out. |
| R2 | **Day, not whale.** Codas of one day resemble each other (same bout, same drift in tempo, same context). 196 of the 516 codas come from one day, 12 February 2010. | High score when codas of a day are split at random between fitting and scoring. Score near chance when whole days are left out. |
| R3 | **Which call, not how it is made.** The two whales made different coda types on the days they were named. Then the network reads the number of clicks. That is a difference in what was recorded from each whale, and may or may not be a habit of the whale. | A rule that sees only the click count scores nearly as well as the full timing. Inside one coda type the whales are not told apart. |
| C | **The claim.** Each whale has its own coda timing that holds from day to day. | High score on days left out, far above what shuffled names give. |

A fourth point is selection. The program removes whales `'0','5151','5560','5586'` by hand and then every whale with fewer than 200 codas. Three of the removed whales have more than 200 codas (371, 342, 285). The paper does not say why these two were kept.

## 4. Which observations tell them apart

One table and four ways of scoring it:

1. Fitted and scored on the same codas (the paper's way). Says nothing by itself: R1, R2, R3 and C all predict a high score.
2. Same, with whale names shuffled. A high score here shows R1 is enough.
3. Codas split at random. Separates R1 from the rest.
4. **Whole days left out (primary).** Separates R2 from R3 and C.
5. Click count only, days left out; and inside one coda type, days left out. Separates R3 from C.

The design can come out in the paper's favour: if the two whales are told apart on left-out days at 90% or more, the claim stands and we say so.

## 5. Closest results in this repository

Checked on `main` and on all open PR heads (`refs/pr/*`) with the words `Bermant`, `48909`, `99.4`, `whale ID classif`, `individual whale identification`, `training accuracy`, `evaluated on the same/training`, `memoris/memoriz`, `5722` with `5727`. **No page audits this paper's classification numbers.** `Bermant` occurs only as a click detector baseline (T-296, `phasehunter-coda-benchmark.md`), as a citation in `experiments/watkins/PLAN.md` and `discoveries/watkins-pace.md`, and in `experiments/source-quotes/works.csv`.

Nearest results, all on the same S01 catalogue and the same 2005 to 2010 dates:

- **#1275, T02 "Which coda types identify a known caller"** (`theories/current/caller-by-type.md`). One 5R1 coda on a held-out date names the right whale 28.0% of the time against 12.5% for eight names. 1+1+3: 2.4% against 9.1%. It works inside one coda type. It does not use the paper's two whales as a pair, its network, or all types together.
- **#1201, T-1201 "Two known names across days"** (`theories/failed/id-verification.md`). Nine pairs, same type, shape 58.6% against duration 47.9%, reversed without unit U. The pair 5560 and 5727 was wrong with all three references.
- **#1195, T-1195 "Personal rhythms across years"** (`theories/current/individual-repeat.md`). A fragile personal gain.
- **#2467, T-2467** (ours). Audit of another published network forecast (Mevorach 2025). Different data and question.
- **T-2419 `clan-name-leak`** and **T-1709 `accent`**: labels that leak into the score, for clans, not whales.

Shared encounters: all 18 dates of whales 5722 and 5727 in `DominicaCodas.csv` (listed in section 7). They are part of S01 and were read by #1195, #1201, #1275, #1267, #2335 and others.

The observation that separates the remaining explanations: the score on whole left-out days, with all coda types together, for exactly the paper's two whales, against names shuffled between days.

## 6. Data files

| File | Where | Version | SHA-256 |
| --- | --- | --- | --- |
| `DominicaCodas.csv` (8,719 rows) | https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv | commit `7228c8eed2cc27ddd23b74c51aeccec9d762389e` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| The paper's own Dominica table, `41598_2019_48909_MOESM2_ESM.xlsx`, sheet `codas` | https://pmc-oa-opendata.s3.amazonaws.com/PMC6715799.1/41598_2019_48909_MOESM2_ESM.xlsx | PMC6715799.1 | `9c4e75adf35de264d42d90a625ce360c3479c216719f21129cdaa64f5036b2f0` |
| Paper text `PMC6715799.1.txt` | https://pmc-oa-opendata.s3.amazonaws.com/PMC6715799.1/PMC6715799.1.txt | PMC6715799.1 | `967d885973a11a5a11aec79852ec122448e9ede23802226b2aaf209cdf3e5f03` |
| Authors' program `RNNClassifier.py` | https://github.com/dgruber212/Sperm_Whale_Machine_Learning | commit `26adf5d9956af5014eace6581cfe879367a876a0` (8 July 2019) | `5f4930aa37cd2f4e6eb04dae80ae8930e1d3aaf95ee5b5e078027482b31234a1` |

The programs verify each checksum before use.

Checked by the architect: the paper's spreadsheet and `DominicaCodas.csv` agree on all 8,719 rows in `codaNUM2018`, `Duration`, `ICI1` to `ICI9`, `CodaType`, `Clan`, `Unit`, `IDN` and the date read day first. So the test runs on the CSV, which is the form the authors' program reads (`pd.read_csv`). The replay repeats this comparison and prints the count.

Read the program as text. Do not run it. Do not commit any of these files; link them. Add a new source entry or extend S01 in `SOURCES.md`, and correct the sentence that says the supplementary data were not used.

## 7. Inclusion rules and constants

Reading:

- Open the CSV as `utf-8-sig` (it starts with a byte-order mark).
- `Date`: replace `-` by `/`, read as day/month/year. (Four later dates are spelled both ways. None of them belongs to the two whales, but use one parser everywhere.)
- `IDN` is text. Some rows hold `6070/6068` or `59871?`. `0` means not identified, not a whale.

Who qualifies:

- Rows whose `IDN` is exactly `5722` or exactly `5727`. Expected: 300 and 216, total 516. Both are in unit F, clan EC1, in every row.
- No other filter. No coda type is removed (the authors' whale ID step removes none).

Expected blocks. A **block** is all codas of one whale on one date.

| Whale 5722: date, codas | Whale 5727: date, codas |
| --- | --- |
| 2005-02-11, 3 | 2005-01-23, 20 |
| 2005-02-15, 6 | 2005-01-26, 9 |
| 2005-02-27, 7 | 2005-02-03, 2 |
| **2005-03-06**, 8 | 2005-02-07, 3 |
| 2005-03-09, 20 | 2005-02-18, 1 |
| **2008-02-23**, 15 | **2005-03-06**, 4 |
| **2008-03-23**, 12 | **2008-02-23**, 4 |
| 2009-02-18, 16 | **2008-03-23**, 16 |
| 2010-01-23, 15 | **2010-02-12**, 82 |
| 2010-02-02, 37 | **2010-03-04**, 75 |
| 2010-02-11, 18 | |
| **2010-02-12**, 114 | |
| **2010-03-04**, 29 | |

23 blocks, 18 dates. Five dates have both whales (bold): 2005-03-06, 2008-02-23, 2008-03-23, 2010-02-12, 2010-03-04. Thirteen dates have one whale: eight with 5722 only, five with 5727 only. If the counts differ from this table, stop before scoring.

The coda as the network sees it (copied from `gen_ici_matrix` and `whale_id_processing`):

- Take `ICI1` to `ICI9` in seconds. Let `j` be the position (counting from 0) of the first value equal to 0. If none is 0, `j = 8`.
- Make nine zeros. Put the first `j` intervals into the last `j` places. Drop the first place. The result is 8 numbers, intervals at the right, zeros at the left.
- For a 10-click coda this keeps `ICI1` to `ICI8` and drops `ICI9`. That is what the program does. Keep it.
- No scaling.

Constants:

- Nearest neighbours: `k = 5`, plain Euclidean distance on the 8 numbers. Ties in distance: the smaller `codaNUM2018` first. With two whales and `k = 5` a vote cannot tie.
- A coda's neighbours are searched only among codas of **other dates** (both whales' codas of its own date are excluded).
- A block is **scored** if it has 3 or more codas. Expected: 13 blocks of 5722 and 8 of 5727, 21 in all. Smaller blocks still serve as neighbours.
- Random seeds: 0 for everything unless stated.

## 8. Unit of comparison and the score

The unit is the **block** (one whale on one date), not the coda. Codas of one day are not independent.

Score `S`, "accuracy on new days":

1. For each coda, the predicted whale is the majority among its 5 nearest codas from other dates.
2. For each scored block, the share of its codas predicted right.
3. Average these shares over the scored blocks of 5722, and separately over those of 5727.
4. `S` is the mean of the two averages.

So each whale counts equally, each of its days counts equally, and the day with 196 codas cannot carry the result. A rule that knows nothing scores about 0.5. State the exact mean of `S` under the null from step 10.

Also report the plain share of codas right, per whale and per block, in a table with every block shown.

## 9. Replication first

Before any new score, reproduce what the paper printed.

a. **Counts.** 8,719 rows. Clan EC2 has 949 rows (the paper's "949 belonging to each class"). After the program's removal rule exactly two whales remain, 5722 and 5727, with 300 and 216 codas, 516 in all. The paper says "258 belonging to each". 258 + 258 is 516, but the table and the published program give 300 and 216, and the program has no balancing step for whales (it has one for clans). Report both numbers side by side. Do not call it an error: the printed number may come from a version of the program that was not published.

b. **The 99.4%.** Rebuild the network from the program text in a virtual environment outside the repository (`pip install tensorflow-cpu` resolved from PyPI in this sandbox on 24 December 2026; `torch` is also on PyPI):

- Base network: LSTM 256 (returns sequences) → LSTM 256 → Dense 1 with sigmoid. Loss mean squared error, Adam at its default rate, 20 epochs, no shuffling, batch 32. Input: places 1 to 8 of the nine-place vector; target: place 9 (the last interval). Fitted on a random 90% of all 8,719 rows (`random_state=123`).
- Whale network: the first LSTM of the base, frozen → new LSTM 256 → Dense 256 ReLU → Dense 2 softmax. Loss categorical cross-entropy, Adam at 0.01, 50 epochs, shuffling on, batch 32. Input: the 8 numbers of section 7.
- Fit on all 516 codas and score on the same 516, as the paper did. Three seeds (0, 1, 2). Report each accuracy beside the printed 99.4% (and the paper's "98.3%" during training).

The replication counts as done if at least one seed gives 97% or more. If none does, report the numbers, say the printed value was not reproduced, and go on: the primary test does not depend on the network.

c. **Same codas, shuffled names.** Fit the same whale network ten times with the names shuffled between blocks (the shuffle of step 10, seeds 0 to 9) and score each on its own 516 codas. Report the ten accuracies. This shows how high the paper's way of scoring goes when there is nothing to learn. Also give the trivial case: 1 nearest neighbour scored on its own codas is 100% by construction.

Pieces b and c use whale names only on fitted codas. They may be run before the gates of section 11.

## 10. Primary test

Question: are the two whales told apart on days that took no part in the fitting, better than when the names are shuffled between days?

- Statistic: `S` of section 8, on the real names.
- Null: the names carry nothing that holds across days. Shuffle names **between blocks**, keeping what the field design fixes:
  - on each of the five shared dates the two blocks keep opposite names: swap them or not (2⁵ = 32 ways);
  - among the thirteen single-whale dates, eight blocks get 5722 and five get 5727 (1,287 ways).
  - That is 32 × 1,287 = **41,184 arrangements. Enumerate all of them**; no random draws on the real data.
- The neighbours of a coda do not depend on names, so compute them once and only recount votes per arrangement.
- `p` = share of the 41,184 arrangements whose `S` is at least the real `S` (the real arrangement is one of them). One-sided.
- Why not shuffle all 23 blocks freely: a prototype on invented data gave 2.4% false alarms at a nominal 1% and 8.8% at 5% (2,000 worlds), because a free shuffle often gives both blocks of a shared date the same name, which never happens in the field. The restricted shuffle gave 0.9% and 6.3%, then 1.3% and 5.0% (700 worlds each, to be redone with 2,000).

Second number for the size of the effect, to be fair to the authors' network:

- `S_net`: the whale network of step 9b, scored by leaving out one date at a time (18 fits, seed 0). For this run the base network is fitted once, on all rows whose date is **not** one of the 18 dates, so no left-out coda touches any part of the network. Score exactly as in section 8.
- Define `S_best = max(S, S_net)`. The size rule below uses `S_best`, so the claim gets the better of the two.

Uncertainty: for `S`, leave out each of the 18 dates in turn (from neighbours and from scoring) and give the lowest and highest `S`. Give separately the value without 2010-02-12.

## 11. Planted-world checks, to pass before the real names are scored

A world keeps the real 23 blocks with their dates and sizes and invents the codas:

- four coda types with 4, 5, 6 and 7 clicks, as fixed templates of intervals written into the 8 places as in section 7;
- each block draws its own mix of types from a Dirichlet distribution around the whale's base mix (concentration 4 × base, or 1.2 × base in the "strong day" variant);
- each block draws its own tempo factor, exp of Normal(0, 0.06);
- each interval gets noise, exp of Normal(0, 0.04).

Worlds with nothing planted (2,000 each, 1,000 random restricted shuffles per world):

1. both whales have the same base mix and no voice difference;
2. the same with the strong day effect;
3. the same as 1, but dates up to two days apart share one mix and one tempo factor (2005-02-11 and 2005-02-15 do not; 2010-02-11 and 2010-02-12 do).

Gate A, false alarms: in each of the three, the share of worlds with `p ≤ .05` is at most 6.5%, and with `p ≤ .01` at most 1.7%. Also report in how many worlds `S ≥ .90` (expected: none).

Worlds with something planted (2,000 each):

4. a voice difference: whale 5727's tempo multiplied by exp(0.15). Prototype: mean `S` about 0.84.
5. a voice difference of exp(0.12). Prototype: mean `S` about 0.75.
6. a difference in the mix of types only: base mixes (.49, .01, .25, .25) and (.01, .49, .25, .25). Prototype: mean `S` about 0.73.
7. a large difference: exp(0.30) and the mixes of world 6 together.

Gate B, power: world 4 reaches `p ≤ .01` in at least 80% of worlds (prototype 90%); worlds 5 and 6 reach `p ≤ .05` in at least 80% (prototype 86% and 93%); world 7 meets the "claim stands" rule in at least 90%.

Also in world 1, score a random split of codas (10 folds, no regard to date) beside `S`, to show that the simulation contains the leak under test. Report both means.

If a gate fails, do not score the real names. Report the failure, change the design in a dated note, and rerun every gate.

## 12. Decision rules, fixed now

`p` is from section 10. `S_best` is from section 10.

| Outcome | Verdict |
| --- | --- |
| `p ≤ .01` and `S_best ≥ .90` | **The claim stands.** The two whales are told apart on days the method never saw, about as well as printed. |
| `p ≤ .01` and `S_best < .90` | **The conclusion stands, the number does not.** The whales differ in a way that carries to new days, and the accuracy on new days is `S_best`, not 99.4%. |
| `p > .05` | **The claim fails as evidence.** On new days the whales are not told apart better than with shuffled names. With gate B passed, an accuracy on new days of about 0.75 or more would have been found four times in five. |
| `.01 < p ≤ .05` | **Cannot tell.** |

Add the word **fragile** if leaving out any single date moves the result to another row.
Whatever the row, report step 9c: it says whether the printed way of scoring could have shown anything.

## 13. Secondary checks

Few, each with one number, none able to change the verdict of section 12.

1. **Click count alone (R3).** Same blocks, same left-out dates, same `S`, but the prediction is the whale that made more codas with that number of clicks on the other dates (tie or unseen count: half credit). Report `S_count` beside `S`. If `S_count ≥ S − .05`, say that the timing inside the coda adds nothing visible beyond the number of clicks.
2. **Inside one coda type (R3 against C).** As the primary test, but a coda's neighbours must also carry the same `CodaType`. A coda is scored only if each whale has at least 5 codas of that type on other dates. Blocks need 3 scored codas. **Abstain** if either whale has fewer than 40 scored codas or fewer than 4 scored blocks, and print the counts. Otherwise give `S_type` and its enumerated `p`.
3. **Was the published pair special?** The program removed whale 5560 by hand. It is in the same unit F (285 codas, 14 dates). Run the primary statistic for the pairs 5560 with 5722 and 5560 with 5727, with the shuffle rebuilt for each pair's own shared and single dates. Report the three `S` and `p` side by side. No verdict.
4. **Size of the leak.** For the real data, the 5-neighbour rule scored on a random split of codas (10 folds, 20 repeats, seeds 0 to 19), mean share of codas right, beside the share of codas right on left-out dates.

A note for later, not part of this plan: the clan result of the same paper (95.3%, 96.8% on a random tenth). The program takes the **first** 949 EC1 rows of the file, not a random 949. Those rows are units F (340), D (336) and A (273) on 28 dates. EC2 is 949 rows on 6 dates from units K, P and ZZZ. A random tenth shares every date with the fitted part. That deserves its own plan.

## 14. What has already been seen

By the architect, on the real table:

- Row counts, column names, date spellings, `IDN` spellings.
- The block table of section 7 (dates and counts per whale).
- **The number of clicks per whale, pooled over all dates.** 5722: 170 codas of 4 clicks, 98 of 7, 18 of 6, 8 of 8, 6 of 5. 5727: 170 of 5 clicks, 19 of 6, 13 of 8, 7 of 7, 5 of 9, 2 of 10. So a rule fitted and scored on the same 516 codas that sees only the click count is right on 477 of 516 (92.4%). This is an outcome, and it favours R3 for the pooled table. It says nothing yet about new days: it was not broken down by date.
- Counts of codas, units and dates for whales 5586, 5151, 5560; the composition of the first 949 EC1 rows; the six EC2 dates.
- The results of #1275, #1201 and #1195 on the same catalogue (individual cues inside a type are weak or fragile).

Not seen: any interval of these two whales, any coda type by whale, any click count by date, any accuracy of any classifier on real names, the network's output.

Because of the click counts, the secondary check 1 is partly foreseen. The primary test is not.

## 15. What the result would not show

- It concerns two whales of one family, chosen by the authors. It says nothing about whales in general, nor about the 73 to 83% of Gero et al. 2016.
- The names in the table were given by the field team (photographs, bearing, pulse intervals). If a name was given more easily on days when a whale made a certain call, the table itself ties whale to call type. No analysis of this table can undo that.
- If the claim stands, it shows that timing told two whales apart on these days. It does not show that whales use it, nor that the difference is a voice and not a habit of using certain calls (check 2 addresses this only if it does not abstain).
- If the claim fails, it shows that this table cannot support the sentence. It does not show that sperm whales lack individual cues.
- Dates are not fully independent encounters. Two of the 18 dates are consecutive (2010-02-11, 2010-02-12). World 3 checks that case in simulation only.
- Nothing here moves the progress bar.

## 16. Additions by the executing agent, before the gates

Written after reading the plan above and before any program touched the real names.

**A. Year as a rival (R4).** On the thirteen single-whale dates, 5727 has only 2005 dates, and 5722 has all of 2009 and 2010. If the family changed its calls between years, codas of near years resemble each other and names could be guessed from the year. The shuffle of section 10 mixes years and does not guard against this.

- Second null, `p_year`: as in section 10, but single-whale dates trade names only inside one calendar year. In 2005 four dates have 5722 only and five have 5727 only (126 ways). The dates of 2009 and 2010 keep their name. With the 32 swaps of shared dates that is **4,032 arrangements**, all enumerated.
- World 8, nothing planted: all blocks of one calendar year share one mix (Dirichlet, 4 × base) and one tempo factor (Normal(0, 0.12) in the exponent). On top each block has its own tempo factor (0.06) and each interval its noise (0.04).
- Gate A applies to `p_year` in worlds 1, 2, 3 and 8. For `p`, world 8 is reported and not a gate: it is there to show whether `p` alone can be fooled by years.
- Power of `p_year` is reported for worlds 4 to 7. It is not a gate, because fewer arrangements must cost power.
- Rule added to section 12: if `p ≤ .01` but `p_year > .05`, the verdict is **"told apart, but whale and year are not separated"**, in place of the first two rows. If the power of `p_year` in world 4 is below 80%, say so beside it.

**B. Another near result.** The open [#2510](https://github.com/DenisSergeevitch/whales2human/pull/2510) (`experiments/id-contextpairs.md`, @alitsvin) compares pairs of names inside one coda type, from one date to a later one. While checking for overlap we saw its row for our two whales: type 1+1+3, three date pairs, 96 comparisons as printed, shape right in 78% and duration in 86%. So we know that inside one type these two names are often told apart across 2008 and 2010. This is an outcome seen before scoring. It bears on secondary check 2 and favours the paper. It concerns three dates; the primary test uses all 18.

**C. Fixed while coding.**

- Squared distances are rounded to 12 decimals before ties are broken by the smaller `codaNUM2018`.
- Templates of the invented codas, in seconds: 4 clicks .20 .20 .20; 5 clicks .30 .30 .10 .10; 6 clicks .15 five times; 7 clicks .12 six times. In worlds 1 to 5 and 8 the base mix is .25 each.
- In world 3 all blocks of dates in one group share the mix and the tempo factor, both whales included. In worlds 1, 2 and 4 to 7 every block draws its own.
- World 7 multiplies the tempo of 5727 by exp(0.30) and uses the mixes of world 6.
- On invented data `p` uses 1,000 random restricted shuffles and counts the real arrangement: (1 + hits) / 1,001. `p_year` does the same with its own shuffles.
- Two scores count as equal when they differ by less than 1e-9.
- The network is rebuilt in Keras of TensorFlow 2.22.1, not in the authors' 2019 version. Defaults may differ, so its scores are ours and not a rerun of theirs. "Seed" sets Python, NumPy and TensorFlow seeds.
- The dates left out of the base network in `S_net` are removed for **all** whales, not only for these two.
- The network with shuffled names (step 9c) uses the restricted shuffle of section 10.

**D. Order of work.** Gates first, then the replication, then the score. A second program without shared code recounts `S`, `p` and `p_year`.

## 17. Notes after the score

**E. A fault of ours, found after the score.** `scores` worked in single precision, so the real arrangement could miss itself by a rounding step. One line of the first printed table shows it: p = 0 without 2008-02-23, which is impossible when the real arrangement is counted. The function now works in double precision. The gates and the score were both run again, and the first gate output stays in the history (commit 6bcfb6faf).

**F. Added after the score, so post hoc.** The primary test came out in the paper's favour. Then we read in Gero, Whitehead and Rendell 2016 that 5722 ("Fingers") made the four-click coda 4D "more frequently and consistently" than the other females of the unit. So the next question is whether such a score is usual for two named whales or belongs to this whale. Written before the scores of any pair other than the three of check 3 were seen:

- Whales: every single numeric `IDN` other than `0` with at least five blocks of three or more codas.
- Every pair of them inside one unit, scored as in section 8. Pairs from two units are left out, because units have their own dialects.
- `p` over all arrangements if there are at most 50,000, otherwise over 20,000 random restricted shuffles (seed 0) with the real one counted.
- Report every pair, and the median `S` of pairs with 5722 beside the median of pairs without it. We expect the second to be below .80. No verdict changes.

**G. After an independent review, post hoc.** A separate Claude Fable 5.2 agent recounted the finished result before publication and found no error in the count. It asked whether 5722 is still recognised when a coda's neighbours may come only from other **years**. That is stricter than `p_year`, which only limits the shuffle. Its answer was known to us when `years.py` was written: 170 of 300 codas of 5722, against 285 with other dates allowed. It also pointed out that 5727 was a juvenile male, which this plan does not mention. Everything it found is on the result page.
