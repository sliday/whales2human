# Plan: do some forms of a dolphin's name whistle hand the turn to another dolphin?

Written on 24 December 2026, before the score. Owner @NikitaZhidkov with Claude (Opus 5.6) through Claude Code. The program is [handover.py](handover.py). It has been run on made-up animals only ([output](calibration.txt)).

## The claim

Bottlenose dolphins have signature whistles: a tune of their own that works like a name. [Mustun and others (2024)](https://doi.org/10.1101/2024.10.15.618471), a preprint, recorded five dolphins at the Dolphin Reef in Eilat with one hydrophone. A program sorted 8,566 whistles by name, and each name into several **forms**, small variations of the same tune. The abstract says that certain forms "were used for turn-taking between the main whistle categories", and that dolphins "engage in 'dialogue-like' acoustic interactions". The text compares such forms to the word "over" on the radio.

**Their number (figure 6b).** For each form: how often does the next whistle, within 5.94 s, carry another name? For Neo and Luna nearly every form stays below one half. For Yosefa, Nikita and Nana some forms lie above it. Within one name the forms differ much, for Nikita from about 0.75 to 0.2 (read from the figure).

**Why it matters here.** This project asks whether a particular sound tells what another animal does next, beyond what was going on already. A form that hands over the turn would be exactly that, in a relative of the sperm whale.

## What could make the same picture without any handing over

1. **Rarely used names.** If a name is rarely called, the next whistle is nearly always somebody else's, whatever the form. And with 10 to 30 whistles per form, some forms end up high by luck.
2. **The paper's chance model.** It deals the forms anew over all whistles of a recording. That destroys the rows in which one name is repeated, so it cannot test this.
3. **End of one's own row.** A form may be the last piece of a repeated whistle. Then the same name stops, and *if* anything follows it is another name. Nobody was given the turn.
4. **Busy moments.** A form may be used when others are whistling already. Then other names are as common *before* it as after it.
5. **Damage.** Another sound that touches the whistle can distort the traced tune, which then counts as another form.

## Closest results

In this repository: [T-2381](https://github.com/DenisSergeevitch/whales2human/pull/2381), published turns of dwarf sperm whales; [T-2526](https://github.com/DenisSergeevitch/whales2human/pull/2526), male dolphins that pop in turn; [T-1805](https://github.com/DenisSergeevitch/whales2human/pull/1805), order of sperm whale calls. None uses these recordings. **We share no encounters with any of them.** What separates the explanations here is whether the form still matters when only whistles of the *same name in the same recording* are compared, and whether it matters more after the whistle than before.

## Data

[OpenWhistle](https://huggingface.co/datasets/dolphinteam/OpenWhistle-Classification-Finetuning), Mustun and others (2026), CC BY 4.0, revision `1026daf811f1f134d98a977e0cdd1e1129692497`, part `unbalanced`. It is the same hydrophone, the same five months and nearly the same whistles as the preprint, released later by the same team. [fetch.py](fetch.py) reads only names, forms and times, about 1 MB, no sound. SHA-256 of the table it writes: `723122c88c2e96fc27e5574f066faa32b2cc93942beb9a2e2248af29347f4a93`.

The table on the server named in the preprint could not be reached (the connection timed out on 24 December 2026). In the release the forms were sorted again: 90 forms instead of 86, with other numbers for most names. So we rebuild the *picture* of figure 6b, not each bar.

| | Count |
| --- | ---: |
| Whistles | 8,354 |
| Recordings of about an hour | 261 |
| **Days, our unit** | **72** |
| Names: five living dolphins, two that belong to dead mothers, three tunes that are no names | 10 |
| Forms | 90 |
| Whistles followed by another within 5.94 s (share that meets the paper's condition) | 5,049 (60%) |
| Whistles usable for test B | 7,684 |
| Left out of B because another name lies within 0.25 s | 642 |
| Left out of B because the 5.94 s before or after are not recorded | the rest, 28 |

**What was seen before this plan.** The published figure. Counts of whistles, days, forms and gaps. With forms borrowed from other moments (below) we saw how often each *name* is followed by another name, which the paper shows as well: Neo 0.19, Luna 0.16, Yosefa 0.65, Nikita 0.40, Nana 0.40. **We have not looked at what follows any real form.**

## Method

The day comes from the file name. The one file with another name, `13-11-19-1221`, is 13 November 2019. Time between whistles runs from the end of one to the start of the next. A next whistle that starts before the first has ended counts as following, as its gap is below 5.94 s.

**Outcomes for each whistle**

- **A, the paper's measure.** Among whistles followed by another within 5.94 s: does the next one carry another name?
- **B, a reply.** Does any whistle of another name start in the 5.94 s after its end? All whistles count, also those followed by silence. Left out are whistles with another name closer than 0.25 s on either side, since one sound cut in two would look like that, and whistles whose 5.94 s before or after are not recorded.
- **M, after minus before.** B minus its mirror in time: did a whistle of another name end in the 5.94 s before its start?

**Test.** Everything is compared inside one name in one recording: the average of that group is taken off. Each form gets a score from all *other* days, namely its average difference, shrunk by adding 20 whistles of zero to its count. On the day itself we ask whether forms with a high score are again followed by another name more often. Each day gives one sum of score times outcome. Its sign is flipped at random 20,000 times for the chance level, one-sided. For M the scores come from B. As effect size we give the difference between forms with a score above zero and the other forms of the same name in the same recording, with an interval from leaving out one day at a time.

A test **holds** if p ≤ .025, and p ≤ .05 both without the day that carries most and without the name that carries most.

| Verdict | Condition |
| --- | --- |
| **Hands over** | A and B hold and M has p ≤ .025 |
| **Form matters, handover not shown** | A or B holds, but not all three |
| **Not beyond the name** | neither holds, and for both the 95% one-sided upper limit of the effect is below 10 points |
| **Undecided** | anything else |

We expect "form matters, handover not shown" or "not beyond the name".

**Reported next to it, without a vote:** the picture of figure 6b, and how often it appears when each name keeps its times but takes its row of forms from another moment, at least 50 whistles away. "Picture" means: no form of Neo or Luna above 0.55, and at least one form above 0.5 for each of Yosefa, Nikita and Nana, counting forms with 10 or more whistles.

## Does the rule work?

1,000 sets of made-up animals per row. They keep every real time and name, so bouts, company and busy minutes are real. Only the forms are borrowed from another moment. Then a random third of the forms of each name is moved towards certain whistles. dA is the resulting difference in A.

| Built in | dA | Hands over | Form matters | Not beyond the name |
| --- | ---: | ---: | ---: | ---: |
| nothing | 0 | **0.0%** | 3.9% | 96.1% |
| handing over | +6 points | 24% | 64% | 12% |
| handing over | +9 | **74%** | 26% | 0% |
| handing over | +14 | **97%** | 3% | 0% |
| end of own row | +8 / +15 | 0.9% / 1.8% | 55% / 97% | 44% / 2% |
| busy moments | +7 / +10 | 2.5% / 2.8% | 90% / 97% | 7% / 0% |
| damage by a touching sound | +4 / +8 | 0.2% / 0.5% | 16% / 42% | 83% / 57% |

So a false "hands over" comes in under 3% of trials, and any false yes in 3.9% when nothing is there. An effect of 9 points is found in 74%. The differences in the figure are larger, 20 points and more.

**The published picture alone tells nothing about forms:** it appears in 75% of the sets in which forms mean nothing. It does tell something about *names*. If each name's whole row of whistles is moved to another time in the recording, so that nobody hears anybody, it appears in 1%, because then names seldom come close together. So the dolphins do whistle in the same moments. That may be an exchange or only company, and it is not our question.

The first version of the rule used p ≤ .05. On made-up animals it said "form matters" in 7% and "hands over" in up to 7% for busy moments, so the limits were tightened before the score. Leaving out touching sounds was also added at that stage.

## What this cannot show

- **A name is not a caller.** The authors know the caller for 402 whistles. Neo made his own name in only 53.5% of his. Another name next may be the same dolphin.
- One hydrophone, one group of five animals, one place. Days are independent, dolphins are not.
- The forms come from a program and were sorted again for the release.
- A "form matters" result can still come from sorting faults that depend on what follows.
- A "not beyond the name" result does not exclude a difference below 10 points.
- Hubs, bridges, communities, whistles of dead mothers and all other results of the preprint are not tested. The authors have not been asked.

## Replay

```sh
python3 -I experiments/handover-whistle/fetch.py whistles.csv        # needs pyarrow
python3 -I experiments/handover-whistle/handover.py whistles.csv calibrate 1000
python3 -I experiments/handover-whistle/handover.py whistles.csv score
```
