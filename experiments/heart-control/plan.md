# Plan: would the method that found a beat in resting sperm whales find a heart that is known to be one?

Written on 2026-12-24 by an AI coding agent under the direction of @boris-timofeenko, before the method was run on this record.

**Question.** [T-1773](../../theories/current/sleeping-heart.md) finds a beat of 11 to 16 a minute in tags of resting sperm whales at 10 samples a second and calls it consistent with a heart. Nobody has shown that this method, at this sampling rate, finds a heart when there is one. The open record of a blue whale by [Czapanskiy and colleagues (2022)](https://doi.org/10.1242/jeb.243872) allows it: the authors read the heart from 400 samples a second, and give the same record at 10 as well.

**Method, not changed.** `band`, `envelope`, `beat` and `shuffled` of `experiments/sleeping-heart/score.py`, as they were scored. They look for gaps of 2.5 to 15 s.

**Record.** The 42 stretches of 60 s or more in which the authors saw no movement. They are far shorter than the rests of T-1773 (9 to 24 minutes), and the heart of the blue whale is slower and speeds up in the course of a dive. So this is a hard test.

**What counts as true** (`--truth`): the median gap between beats after the authors' recipe on 400 samples a second (1 to 10 Hz, jerk, Shannon entropy, two running means of 2 s, peaks). It gives 394 beats with gaps of 6.5 to 16.3 s, median 10.0. Seen so far: these, and the mean curve of the beat at 50 samples a second ([#2464](https://github.com/DenisSergeevitch/whales2human/pull/2464)).

**Vote.** The rate by the method of T-1773 lies within 10% of the true one in at least 70% of the stretches. By luck it would do so in about 15%.

**Beside it:** in how many the beat also stands above 500 shuffled copies at p < .01, as T-1773 asks. With some six beats in a stretch this may often fail.

**What it can and cannot show.** A pass says that the method reads a heart from 10 samples a second in a whale that keeps still. It does not say that the beat of sperm whales is one. The truth here comes from the same movement of the body, read in another way, and not from an electrocardiogram. A fail would take away much of the ground of T-1773.
