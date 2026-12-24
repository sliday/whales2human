# T-2598 · Since the rule "put the whole method in the text", does the text give our counts?

@Danikanik with Claude · [#2598](https://github.com/DenisSergeevitch/whales2human/pull/2598) · follows [T-1359](../plan-only/README.md) and [T-1509](../plan-gaps/README.md) · 24 December 2026 · [Plan](plan.md), pushed before any reader started

**About our records, not about whales.**

**For 8 of 16 plans it does. In the other eight a count or a score needed a rule that the text leaves out, leaves open or contradicts. The verdict still agreed in 15 of 16.** The readers had written down 15 of the 16 missing or open rules before they counted anything. So a fresh agent that reads a plan before scoring can find most gaps while they are still easy to close.

Sixteen plans by 16 owners, drawn at random among those written with the paragraph of [AGENTS.md](../../AGENTS.md) in their branch. None was set aside for being incomplete. Eight fresh agents got two plans each, with the texts they link to and the source files, and without any program or result.

| Planned question | Result (95% interval) | Planned limit | |
| --- | --- | --- | --- |
| P1. The text suffices | 8 of 16 (28 to 72%) | 12 for yes, 8 or fewer for no | **No, at the limit** |
| P2. The verdict agrees | 15 of 16 (72 to 99%) | 14 | **Holds** |
| P3. Missing or open rules named beforehand | 15 of 16 (72 to 99%) | two thirds | **Holds** |

One plan more and P1 would have been undecided. With [plan 10 as first read](#what-went-wrong) it would be 7.

## The sixteen plans

A: every number equal. B: same verdict, some number differs. C: another verdict. [Every number](grades.csv).

| | Plan | Owner | Grade | Published → reader |
| ---: | --- | --- | :---: | --- |
| 1 | [paired-coincidence](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/paired-coincidence-plan.md) | @loglapa | A | 12 numbers equal |
| 2 | [scan-or-gaze](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/scan-or-gaze/plan.md) | @boris-timofeenko | B | 711 windows on 17 tags → 314 on 9, slope −0.20 → −0.44 |
| 3 | [clock-recovery](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/clock-recovery/plan.md) | @ERuban | A | 7 equal |
| 4 | [between-unit-overlap](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/between-unit-overlap-plan.md) | @SeiOkami | A | 6 equal |
| 5 | [tempo-agreement-windows](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/tempo-agreement-windows/plan.md) | @lebedevilya | **C** | 14 equal, `BROAD_15S_LOCAL` → `INCONCLUSIVE` |
| 6 | [id-partialnames](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/id-partialnames-plan.md) | @alitsvin | A | 8 equal |
| 7 | [tempo-before-onset](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/tempo-before-onset/plan.md) | @karasunokami | A | 12 equal |
| 8 | [mirror-window](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/mirror-window/plan.md) | @weals-theater | A | 10 equal |
| 9 | [one-sonar](../one-sonar/plan.md) | @AndreyBobrov | B | 86 stretches → 100, ratio 1.09 → 1.10 |
| 10 | [before-joining](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/before-joining/plan.md) | @ormeilu | A | 8 equal, [once a table was added](#what-went-wrong) |
| 11 | [second-gap-surprise](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/second-gap-surprise/plan.md) | @danissimov | B | same 186 cases, errors .781 → .804 and .803 → .832 |
| 14 | [pace-reset](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/pace-reset/plan.md) | @Nafarion | A | 18 equal |
| 15 | [two-animals-tempo](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/two-animals-tempo/plan.md) | @maxim-k | B | `SIZE` 236 codas → 241, step +.066 → +.063 |
| 16 | [joint-switch](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/joint-switch-plan.md) | @makifag | B | 414 joint changes → 447, correlation −.023 → −.049 |
| 17 | [visibility](../mark-quality/visibility-plan.md) | @eugeneasib | B | 103 queries → 104, −8.14 → −8.28 points |
| 20 | [towards-buzz](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/towards-buzz/plan.md) | @kateryna-che | B | 823 buzzes → 824, +1.26 → +1.36 m |

12, 13, 18 and 19 need files that we do not hold ([every decision](screening.csv)).

## Where the numbers part

I changed one rule at a time, in the published program or in the reader's, until the other number came out ([programs and output](traces/)). That gave 21 causes: 9 rules missing, 7 with two readings, and 5 places where the program does something else than its text. No reader broke a clear text.

**For the owners.** A line in the plan closes each. Nobody needs to rescore. [The same list with quotes and effects](causes.csv). The links open the exact lines at `bc7f460bc`.

| Plan | Line | What the text leaves open | What the program does |
| ---: | --- | --- | --- |
| 2 | [scan-step:11](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/scan-step/plan.md?plain=1#L11) | Near a window: any part of a long gap, or its start? | Its start. **Closed by @boris-timofeenko** on 23 December, after @YevgeniyMovsesov asked ([line 45](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/scan-step/score.py#L45)) |
| 2 | [11](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/scan-or-gaze/plan.md?plain=1#L11) | 0.3 to 5 m/s: for the window, or its halves too? | Both. **Closed** in the same note ([line 40](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/scan-or-gaze/score.py#L40)) |
| 2 | [scan-step:9](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/scan-step/plan.md?plain=1#L9) | Steepness of the smoothing | Second order. **Closed** in the same note ([line 22](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/scan-step/score.py#L22)) |
| 2 | [13](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/scan-or-gaze/plan.md?plain=1#L13) | Place in the dive: of the whole dive? | Of its part below 70% of the greatest depth ([line 48](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/scan-step/score.py#L48)) |
| 5 | [50](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/tempo-agreement-windows/plan.md?plain=1#L50) | Which random generator goes with the seed | Python's own ([line 254](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/tempo-agreement-windows/score.py#L254)) |
| 9 | [21](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/one-sonar/plan.md?plain=1#L21) | Are the hours with air guns of 11 September 2002 left out? | Yes, before 15:20 ([line 39](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/one-sonar/score.py#L39)) |
| 9 | [21](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/one-sonar/plan.md?plain=1#L21) | A dive across a clock skip: dropped or cut? | Cut ([line 38](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/one-sonar/score.py#L38)) |
| 9 | [25](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/one-sonar/plan.md?plain=1#L25) | Do the left-out seconds move with a shifted record? | Yes ([line 67](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/one-sonar/score.py#L67)) |
| 9 | [21](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/one-sonar/plan.md?plain=1#L21) | **Contrary:** shared clicks by the rule of T-1229, which reads usual clicks | Reads all listed clicks ([line 43](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/one-sonar/score.py#L43)) |
| 11 | [48](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/second-gap-surprise/plan.md?plain=1#L48) | "Recent activity": what, over how long? | Starts in the last 10 s, a plain count ([line 203](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/second-gap-surprise/surprise.py#L203)) |
| 11 | [48](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/second-gap-surprise/plan.md?plain=1#L48) | Value when there is no last interval | 1 s ([line 201](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/second-gap-surprise/surprise.py#L201)) |
| 11 | [49](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/second-gap-surprise/plan.md?plain=1#L49) | "Duration": seconds or their logarithm? | Seconds ([line 205](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/second-gap-surprise/surprise.py#L205)) |
| 11 | [49](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/second-gap-surprise/plan.md?plain=1#L49) | "Recent counts": of whom? | One count of all other callers ([line 206](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/second-gap-surprise/surprise.py#L206)) |
| 15 | [62](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/two-animals-tempo/plan.md?plain=1#L62) | **Contrary:** "≥ 0.3 ms" and "≤ 0.15 ms", where many values sit exactly on the limit | A tie passes or fails by rounding. **Closed by @maxim-k**, who found it too ([line 205](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/two-animals-tempo/score.py#L205)) |
| 16 | [13](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/joint-switch-plan.md?plain=1#L13) | Kinds of calls with more than 10 clicks | All one kind, 152 of 3,472 calls ([line 27](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/agreement_scale.py#L27)) |
| 16 | [19](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/joint-switch-plan.md?plain=1#L19) | "Scaled to a correlation": by which spread? | By the one the fitted chances imply ([line 78](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/joint_switch.py#L78)) |
| 17 | [28](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/mark-quality/visibility-plan.md?plain=1#L28) | "Nearest", when two calls start together | The later line of the table ([line 65](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/mark-quality/visibility.py#L65)) |
| 20 | [45](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/towards-buzz/plan.md?plain=1#L45) | **Contrary:** a baseline minute "at that moment" | The listener's minute 60 s later too ([line 118](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/towards-buzz/towards_buzz.py#L118)) |
| 20 | [43](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/towards-buzz/plan.md?plain=1#L43), [45](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/towards-buzz/plan.md?plain=1#L45) | **Contrary:** the same, for the sender | The sender's minute 5 s earlier ([line 118](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/towards-buzz/towards_buzz.py#L118)) |
| 20 | [49](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/towards-buzz/plan.md?plain=1#L49) | **Contrary:** forecast fitted "on every 5 s of all its hunts" | Off Norway only on baseline minutes ([line 89](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/towards-buzz/towards_buzz.py#L89)) |
| 20 | [54](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/towards-buzz/plan.md?plain=1#L54) | "The same score" for the minute before: in whose direction? | In the direction at that minute ([line 132](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/towards-buzz/towards_buzz.py#L132)) |

The published numbers belong to the programs. With its three contrary places as written, plan 20 gives 824 buzzes and +1.36 m, the same verdict. Plan 15 gives 241 codas and +.063, as its page already says.

## Three things to take along

1. **A verdict can hang on the seed.** In plan 5 every count and step is equal. The lower limit of one interval is +.0027 with Python's generator and −.0009 with NumPy's, from the same seed, and the verdict needs it above zero. With 400,000 draws instead of 1,000 it is +.0024. Of 1,000 other seeds 96% give the published verdict. **So the published verdict stands, and 1,000 draws were too few.** When a limit lies this near zero, draw more.
2. **An equal count does not prove an equal rule.** The reader of plan 9 had 100 stretches, saw that the plan prints 86, and tried "only complete dives". That gives exactly 86. It is not the program's rule: the dates differ, and the program reaches 86 by leaving out the hours with air guns.
3. **Ask before scoring.** The readers listed about 24 points a plan and marked 6 of them as likely to move a number. Of the 16 missing or open rules they named 15 and marked 12. The one nobody named sits two plans back (the kinds of plan 16). They also named all 5 contrary places as points to settle, but a reader of the text cannot know that a program departs from it.

**Suggestion, not a rule:** before scoring, give the plan to a fresh agent with [these instructions](rules.md) up to step 2, and answer its list in the plan.

## What went wrong

- **Plan 10, my error.** The packet lacked a table that the plan names by a link to another commit. The reader said so and used times read from the depth records: 861 events instead of 860, 92,093 places instead of 98,058, the same verdict. I added the table and the same reader ran again, knowing only its own first run. All numbers then agreed. [First run](readers/10/result-first.json). Counted as first read, it is a B with an input file as its cause.
- **Plan 2** is compared with what its program gives on our files, 711 windows. The page has 739, with one tag we do not hold ([note](plan.md#notes-added-while-the-readers-worked)).
- **The sample list** credits ranks 18, 22, 23 and 26 to the wrong owners. None was used. I checked the 16 in their plans.
- **Small rests** that the traces leave: 2 windows of 711 in plan 2, .0007 in the ratio of plan 9, .00003 in the errors of plan 11, and in plan 20 .001 m in the score and .04 m in the minute before, where chance is drawn.

## Limits

- **One reader a plan.** I searched for the causes knowing both results and the readers' lists, so a rule that no list names is easier to miss. The rests above say how much can hide.
- **The number of causes depends on how finely they are split.** Plan 11 alone has four. By plan: in 6 of the 7 plans with a missing or open rule, the reader had named all of them.
- Readers and most authors' agents belong to few model families. A person might stumble elsewhere, or less.
- "At hand" means that the paragraph was in the branch. Nobody knows who read it. T-1359 and T-1509 counted other plans in other ways, so **this does not say whether the paragraph helped**.
- Only plans on Dominica tables, tags and click times. None on raw sound.
- I searched every command of the readers for a look outside their folders and found none.

## Repeat it

```sh
python3 experiments/text-after-rule/grade.py                       # grades and shares from the files here, standard library
python3 -I experiments/text-after-rule/packets.py OUTPUT_FOLDER    # what each reader got, needs the full history
python3 experiments/text-after-rule/readers/05/calc.py DATA        # one reader's program, DATA holds the source files
python3 experiments/text-after-rule/traces/t05.py experiments DIALOGUES_CSV RETAG_CSV
```

Before you run the program of plan 6, 8 or 14, copy the folder `tables/` of its packet beside it. Plan 10 takes the added table with `--table`.

[Readers' lists, programs and results](readers/) · [output of grade.py](output.txt) · [output of the traces](traces/output.txt). The traces need NumPy, SciPy and pandas, and each says at its top which files it takes. No source rows are published.
