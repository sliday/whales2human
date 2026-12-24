# How the 100 pictures were made and read

Added on 23 December 2026 after review, from the program and the log of 22 December. No picture was read again. **Both readers are AI models. This is a model-assisted check of what the detector returns, not an acoustic validation by a person.**

## Pictures

- **Drawn:** 60 of the 134 strongest files of a day with a train (two of them turned out too thin to count), 25 files without a train, and 15 files without a train into which one was laid at -58, -54, -50 or -46 dB. The [plan](plan.md) promised more ([limit 7](README.md#limits)).
- **Stretch:** 40 s of channel 1. For files with a train, the stretch that holds most of it; for the others, a random one. [pictures.csv](pictures.csv) gives file and start.
- **Sheet:** three spectrograms, 0 to 20 s, 20 to 40 s and a closer view of 10 to 14 s, 0 to 8 kHz, 256-point windows, each frequency row set against its own median, 3 to 28 dB. The title is the sheet number only: no date, recorder or detector mark.
- **Order and key:** shuffled by a fixed random seed. The key went into a separate folder.

## Readers

| | First reader | Second reader |
| --- | --- | --- |
| Model | Claude Opus 5.6 (`claude-opus-5-6`) | Claude Haiku 5.5 (`claude-haiku-5-5`) |
| Knew beforehand | The question, the counts by month, the shares 60, 25 and 15, and the program that drew the sheets | Only the text below |
| Kept from the key by | Its log: the marks were written before the key was read | The instruction not to open it, and its log, which shows no such file opened |
| Instructions | None written | Below |

The second reader's instructions, word for word except for the folder names:

> Judge 100 underwater spectrograms, blind. Folder: [pictures] — files page0.png to page9.png each show ten sheets (title "sheet NNN"); the single sheets are 000.png to 099.png in the same folder; open the single PNG whenever the page is not clear. Do not open anything else in the parent folder (above all not the folder sealed, no json, no csv): the reading must stay blind.
> Each sheet has three panels: 0-20 s, 20-40 s and a closer view of 10-14 s; 0 to 8 kHz upwards.
> Question for each sheet: is there a train of sperm whale-like clicks: thin vertical broadband lines, from about 1-2 kHz to 8 kHz, repeating at a fairly even interval of 0.3 to 1.5 s for at least 10 s? Several overlapping trains also count. Do not count: whistles (curved lines), dense buzzing, single random lines, ship noise (horizontal bands), rain/wave noise.
> Answer T (train clear), U (unsure) or N (none). About some sheets there is really nothing; do not guess, use U when unsure.
> Write a CSV file [marks] with header sheet,verdict and 100 rows (0 to 99). Return only: counts of T/U/N and any sheet that shows something odd (one line each).

## What it can and cannot show

The readers saw the same sound as the detector, and their question describes what the detector looks for. Agreement means that the trains are visible, not that a person would call them sperm whales. On the 15 planted sheets the readers marked 8 and 7 as clear trains, so faint trains are missed by eye too.
