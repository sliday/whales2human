# Who read the pictures, and how

Written on 23 December 2026 after a review asked for it, from the saved run logs of 22 December. Later that day the second reading was repeated by a stronger model, and the table now uses that one.

| | Reader 1 | Reader 2 | Earlier reader 2 |
| --- | --- | --- | --- |
| Model | Claude Opus 5.6 (`claude-opus-5-6`) in Claude Code | Claude Opus 5.6 (`claude-opus-5-6`) in Claude Code | Claude Haiku 5.5 (`claude-haiku-5-5`) in Claude Code, a smaller model |
| Runs | One, the same session that wrote the rule and the finders | One separate session, all 49 sheets | Three fresh sessions: 10 short sheets, the other 22 short sheets, 17 long sheets |
| When (UTC) | 22 December, 19:09 to 19:16, labels hashed before the notes were opened | 23 December, 02:42 to 02:49, labels hashed before any other marks were opened | 22 December, 19:09 to 19:18 |
| Settings | Defaults, no temperature set | Defaults, no temperature set | Defaults, no temperature set |
| Knew | The rule, the shares of planted and backward panels, and that tape 75011 was noted for codas | The text below, this file, the rule, how the panels were drawn, their kinds and shares, and that the earlier reader 2 was sure of 25 of 247 codas | Only the text below |
| Labels | [short](eye_short.txt), [long](eye_long.txt) | [short](eye_short_2.txt), [long](eye_long_2.txt) | [short](eye_short_2_haiku.txt), [long](eye_long_2_haiku.txt) |
| Had seen labels, key, notes or earlier Watkins work | One earlier note on tape 75011, no key and no catalogue note | No labels, key or notes | No |

The page first said only that both were AI models. The earlier second reader was not chosen: no model was named when it was started, and the default was the smaller one. It missed most planted codas, so its silence says little. That is why it was replaced.

**How they compare** (`check.py`):

| | Reader 1 | Reader 2 | Earlier reader 2 |
| --- | ---: | ---: | ---: |
| Planted codas marked, short cuts (of 60) | 54 | 55 | 26 |
| Planted codas marked, long cuts (of 40) | 30 | 32 | 7 |
| Click count right, of the 100 planted | 61 | 61 | 10 |
| Sure coda in a panel of under three clicks (of 60) | 1 | 0 | 0 |
| Of the 339 sure marks of reader 1 on real panels: sure / unsure / no mark | | 312 / 21 / 6 | 28 / 42 / 269 |
| Of the 257 counted codas: sure / unsure / no mark | | 234 / 18 / 5 | 26 / 39 / 192 |

**What the new reading does not show.** Reader 2 is the same model as reader 1, so close agreement shows that the marking can be repeated, not that it is right. It also knew more than the earlier one. It noticed that some panels were reversed or repeated versions of others and that planted codas often look sharper than real ones, so the planted scores may flatter both Opus readers. No person has read the panels blind.

The earlier reader's 25 is now 26: a coda seen in two overlapping windows now counts as marked if the reader marked it in either.

**Panels.** `sheets.py` drew them as pictures of 2,000 by 1,520 pixels, several panels to a sheet: a spectrogram from 0.3 to 14 kHz above a loudness curve. Real, planted, backward and few-click panels were put in one random order (seed 221 for short cuts, 222 for long ones) and numbered in it. Both readers opened whole sheets one after another and saw the numbers only.

**Reader 1** used the definitions in [RULE2.md](RULE2.md) ("Labels").

**Both second readers** used this text. The version for long cuts added "Several whales often click at once" and "Other, unlike clicks may fall between".

> You are a blind second reader of pictures of underwater sound. [Folder and number of sheets.] Open each with the Read tool, yourself, one after another. Do not open any other folder, script, key or note, and do not run signal analysis: this is a judgement by eye and it is worth nothing if you learn where the panels come from. Some panels are altered on purpose.
>
> Each sheet holds numbered panels (#n), one short recording each: above a spectrogram (0.3 to 14 kHz, dark = loud), below the loudness curve; time in seconds, small ticks every 0.5 s. Sperm whales make usual clicks (evenly spaced, about 0.4 to 1.2 s apart, long trains), buzzes (very fast trains) and codas.
>
> Label a coda when 3 or more clicks, alike in look and loudness, stand closer together than about 0.5 s and clearly closer than the usual clicks around them, as a group set apart on both sides, or cut by the end of the panel. Evenly spaced trains that fill a panel from end to end are not codas. Fast buzzes are not codas. Double pulses less than about 40 ms apart are one click with its echo. One panel may hold several codas.
>
> [One line per panel:] n: CLICKS@CENTRE_TIMEy (y = coda, u = unsure), several separated by spaces, plus "e" after the y or u if an end of the group is cut by the panel's edge; or "n: -" for none.
