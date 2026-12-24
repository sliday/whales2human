# Plan: the same question on three whales of another year, now with usual clicks

Written on 2026-12-23 before any sound of one of these whales was put beside a move of another in this program. Claude through Claude Code, for @kateryna-che. Third part of T-1655, the test that [its second part](../../theories/failed/buzz-next-move.md) asked for.

**Exploratory.** These recordings were used in more than a dozen pages here, though not for this question that we could find. The rule is carried over from 2019, the whales are new to it.

**Why.** On four dates of 2019 one whale's buzzes did not tell another's next move (p = .22). Two things stayed open. In the one pair known to be close the listener seemed to leave the surface sooner after buzzes (×1.59 for each buzz minute, the best of 16 cells, so no lead). And that table has no **usual clicks**, the steady loud ones a whale makes while it searches, which carry much farther than buzzes.

**Closest results.** [T-174](../../theories/failed/gulf-ascent.md) (buzzes and staying deep), [ascent start](../../theories/failed/ascent-start.md) (a drop in usual clicks and a rise), [T-216](../../theories/failed/regular-time.md) (usual clicks and the other's usual clicks), [T-553](../../theories/failed/surface-budget.md) (buzzes and time near the surface, 2019). They share these encounters. None asks about each next move at once with the sender's dive phase held.

**Two explanations, two predictions.** If the listener uses the sound, what it has heard tells more than what it has not heard yet. If the two only dive in step or feed in one patch, the sender's sounds of the *coming* minutes tell as much.

## Data

[S148M](../../SOURCES.md#s148m-norwegian-minute-records), Isojunno and colleagues, `mtab`, a row a minute. SHA-256 in the [program](other_night.py). The project's link is closed to this session. The authors' [GitHub copy](https://github.com/Saana-I/CASvsPAS/tree/a57ccc287a3db4eb394f836489454ac99c879c0f) has the same hash as the one on record.

**Decides: `sw05_199a`, `b`, `c`**, tagged off Norway on 18 July 2005, one night, no planned sonar. Three different whales. How far apart they stayed is **not known**: a and b were once seen within a few hundred metres ([audit](../../theories/failed/norway-pair-separation.md)).

**Control: two pairs too far apart**, by reconstructed tracks. 1 July 2017 `182a/b`, 5 to 23 km, and 5 July 2017 `186a/b`, 40 to 54 km. A link there would not be hearing a buzz. They are short, so silence there proves little.

## Rules

- **Sample.** Minutes from the first to the last in which all three whales have baseline rows, marked clicks and five minutes of history, less the last one. All rows step by 60 s.
- **Move.** The authors' `state` of the listener's next minute differs from this one. Four states can be left: Surface, Descent, LRS (search at depth), Ascent. Minutes in Resting or NF Active are not scored, but moving into them counts.
- **Cue 1, buzzes.** How many of the sender's last five minutes hold a buzz start (`nBUZZ` above 0).
- **Cue 2, usual clicks.** Minutes of usual clicking in the sender's last five, the sum of `RC_prop` / 60.
- **Clock.** The tags' minutes do not begin together. The sender's last minute is the last one that began no later than the listener's current minute (0.5 s allowed). So everything in the cue is over before the listener's next minute begins.
- **Held.** The listener: log(1 + minutes in the state), its own buzz minutes and usual clicks over the same five minutes. The sender: which of the four states it is in, log(1 + minutes there), and that once more if it is in LRS.
- **Fit.** One logistic regression for each state of the listener, over all six directions, run to the end (Newton steps to 1e-6, penalty 1e-4 on every squared weight).
- **Chance.** The shared stretch is closed to a ring. Each whale's whole record is turned by its own random amount, any two at least 20 minutes apart. The fit is run again, 4,999 times. That keeps every whale's rhythm and treats the night as one, not as six pairs.
- **Size.** Odds for one more minute in the cue, relative to the median turned record. 95% from the turned records.

## Three tests, corrected together (Holm, .05)

1. **Buzzes: the listener leaves the surface sooner.** One-sided, the direction of 2019.
2. **Buzzes: any of the four moves.** Sum of the four squared z.
3. **Usual clicks: any of the four moves.** The same.

**If none passes: not shown,** and the 2019 idea is closed. **If one passes,** compare with the same cue for minutes 2 to 6 after the sender's current one, not heard yet. Only if the heard ones tell more, by the same turns at p ≤ .05, is it a **lead for listening**. Otherwise it is a link that shared diving explains as well. One night can give no more than a lead.

## Power

[Output](other-night-plan-output.txt), on made-up moves from the listener's own habits and a planted link to a falsely turned sender. 200 nights a row, found at .05 and at the strictest Holm step of .0167.

| Planted, for each minute in the cue | None | ×1.17 | ×1.2 | ×1.3 | ×1.4 | ×1.59 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Buzzes, leaves the surface | 5%, 1% | 48%, 30% | | 86%, 64% | | 100%, 98% |
| Buzzes, all four moves, up or down at random | 6%, 4% | | 72%, 56% | | 100%, 98% | |
| Usual clicks, all four moves | 6%, 1% | | 48%, 30% | | 98%, 91% | |

So a link as large as the one seen in 2019 (×1.59) can hardly be missed. One of ×1.17, the size over all pairs of 2019, can.

## Planned checks, no decision

Windows of 2 and 10 minutes. Without the sender's dive phase. Without minutes up to 2 h after an unknown sonar that all three tags recorded (`UPAS_tsince` below 7,200 s). Each whale left out, which also leaves the pair a and b alone. The far pairs. A recount by a second program without shared code.

**A correction of the 2019 score, no decision here.** While reading the clocks I saw that `next_move.py` matches minutes by their number. The minutes of two tags begin up to 43 s apart, so in one direction of a pair the sender's last minute ran up to 43 s into the listener's next. That breaks the "known at the end of the minute" of the [first plan](plan.md). It will be scored again with the clock rule above, whatever comes out.

## Seen before writing this

Minutes and moves in each state, buzz minutes and usual clicks of each whale by itself, clock offsets, and the published pages above. Not a sound of one beside a move of another.

## Known limits

One night, three whales. Nobody measured that a sound reached the listener. The `state` comes from the authors' model, which also uses the listener's own buzzes and later minutes. Usual clicks go with the sender's dive phase, which is held only as far as state and time in it tell.
