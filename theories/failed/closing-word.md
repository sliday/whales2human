# T-1661 · Is there a coda after which the listener falls silent?

**Not supported.** People often end a talk with a set phrase. We looked for one in sperm whales. A tagged whale fell silent for a minute after 28 of 460 codas it heard from others, and the kind of coda it had heard did not tell when (p = .80). Adding the kind made held-out forecasts slightly worse. A set phrase that silences one listener in five would very likely have been found. One in ten could have been missed.

*Qualified on 24 December 2026.* [Run on people who say goodbye](../current/goodbye-control.md), this test notices it in 60 of 100 samples with as many decisions, and in 33 with as many silences too. A goodbye hidden in a broad kind is then noticed in 36, or 39 without the listener's own last kind in the model. Separately, other whales called on in 24 of the 28 silences below. So the result is about one listener dropping out and says little about how a whole exchange ends.

@kateryna-che · [#1661](https://github.com/DenisSergeevitch/whales2human/pull/1661) · 22 December 2026 · exploratory, on spent dates. Question, plan, scoring and recount by Claude through Claude Code
· [plan, public before the score](../../experiments/closing-word/plan.md) · [output](../../experiments/closing-word/output.txt) · [planned checks](../../experiments/closing-word/checks-output.txt) · [replay](../../experiments/README.md#closing-word)

## Why we asked

[T-1607](https://github.com/DenisSergeevitch/whales2human/pull/1607) found that the last coda of an exchange is no slower and no more often a *change* of type. It left open *which* type it is and what a known listener does next. [T-1317](unanswered.md) forecast the listener's silence from missing answers, not from the kind of coda heard.

## The test

A tagged whale calls, and another whale's coda begins within 30 s of the end of that call. When both are over, we forecast whether the tagged whale starts no coda in the next 60 s. The baseline knows its last pause, the calling of both sides in the last minute, how soon the other came in and the listener's own type. The kinds heard are then turned round inside each tag, 9,999 times.

| Heard from the other whale | Then silent | Against other kinds of the date, beyond the forecast | 95% range |
| --- | ---: | ---: | ---: |
| 1+1+3 | 12 of 225 (5.3%) | +0.2 points | −4.8 to +5.4 |
| 5R | 5 of 74 (6.8%) | +0.7 | −6.4 to +9.7 |
| other, up to 5 clicks | 6 of 104 (5.8%) | +1.4 | −5.2 to +6.9 |
| 6 clicks or more | 5 of 57 (8.8%) | −3.2 | −11.4 to +4.7 |

The largest of the four differences is ordinary, **p = .80**. The kind heard costs the forecast 0.008 nats a decision and helps on 4 of 14 dates. The ranges draw the 89 bouts again. They were added after the score.

## Trying to turn it round

- **Planned.** With silence of 30 or 120 s, a wait of 10 s, the coverage rule off, or any one date left out, p stays between .37 and .91, and the kind never helps the forecast.
- **The caller itself.** The listener's own last kind does not forecast its silence either (p = .54). The most silences came after its own 1+1+3, 22 of 307 against 6 of 153 after all others.
- **Separate recount.** A second program without shared code or forecast model compares inside date and own type. It gives the same 460 decisions and 28 silences, p = .86.

## A lead that did not survive

Read backwards in time, long codas of others (6 clicks or more) stood before the wearer's *first* coda after a silence more often: +9 points, p = .058, and +12 points, p = .012, with the coverage rule off. That could be an *opening* word. So after the score we asked it forwards: does a wearer that has been silent for a minute start to call after a long coda? In [six variants](../../experiments/closing-word/break-silence-output.txt) the smallest p is .18, the difference runs from −7 to +13 points, and the kind heard worsens the forecast in five of them. The backward excess is not a forecast of a listener.

## What this cannot say

- **Rare or weak words.** A silence added after 10% of the codas of one kind is found in 34 to 56% of tries, after 20% in 82 to 99%. The kinds are broad. A single rare type could hide in them.
- **Hearing.** The tag recorded the coda. Whether the whale heard it, and who called, is not known.
- **Silence** means no listed coda. We score only where the tag lists another coda within ten minutes and no bout number is missing. That leaves out 12 of 40 silences, possibly the longest ones. With them p = .46.
- **One table.** All 14 dates have served other tests, and 2 March 2015 holds 38% of the decisions. Without it p = .91.

## What would settle it

About 100 listener silences on new tags with continuous sound, with the types read without knowing what follows. Loudness and the slow fading of a call are not in this table and stay open.

Data: [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment), field recordings by the Dominica Sperm Whale Project. No source rows published.
