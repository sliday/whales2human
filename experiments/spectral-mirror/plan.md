# Plan: does a whale's sound move toward the whale it has just heard?

Exploratory until scored. Written and committed before the 2022–23 answer was computed.

**Question.** Whale B gives a coda (B1), another whale A gives one, then B gives its next (B2). Is the spectrum of B2 nearer to A than B1 was?

**Rivals.** *Copying*: B moves toward A. *Shared drift*: whales, depth or the recorder change for both. Drift looks the same played backwards, so on average B1 and B2 are equally near A. Copying does not.

**Measure.** 24 log bands, 1.5 to 12 kHz, 3 ms round the direct pulse of each marked click, noise subtracted, in dB, level removed, median over clicks. With m = (B1 + B2)/2, the share k = Σ (B2 − B1)·(A − m) / Σ |A − m|². It is 0 for any process that looks the same backwards. It is fitted together with a term for A standing nearer in time to one of the two. Every A between B1 and B2 counts, and each pair B1, B2 has weight 1.

**Callers.** By pulse interval from the audio, with the instrument of T-1056: B1 and B2 at most .05 ms apart, A at least .10 ms from both, nothing between that could be B. At least 4 clicks, 10 dB above noise, waits up to 15 s, no overlaps. This assigns callers without independent proof.

**Data.** Method fixed on the 27 May 2018 tag files (S04): k +.014 [−.045, +.114]. The score is on the 33 CETI 2022–23 recordings (S62R), one distant recorder each. Others have used them for timing and pulse intervals. We have seen their counts (194 triples, 110 pairs, 11 recordings) and the spread with the time order hidden, never k.

**Rule.** Resample recordings 4,999 times. MOVES TOWARD THE OTHER WHALE needs a 95% interval above 0 and p < .025 when the order of each pair is flipped at random. A SHIFT OF .2 EXCLUDED needs an upper end below .2. Anything else is INCONCLUSIVE.

**Power, with the order hidden** (`--power`): shift 0, false alarm .065 by the interval alone and .2 excluded in .96. Shift .2, found in .74. Shift .3, found in .915.

**Attacks fixed now.** The background noise put through the same formula. Without recordings 222 and 223. Recordings 213 and 222 to 225 as one day. Waits up to 5 s and 30 s. Each recording left out. A recount with separate code.

**Closest work.** T-1017, T-168 and T-445 ask this of human *a*/*i* labels on tags and had almost no informative cases. T-1017 asks for one common recorder, new dates and callers found independently. T-2332 asks it of tempo. What is new is a measured sound and a comparison that shared drift cannot pass.

**Limits.** A test of the caller's sound at a distant recorder also contains direction and distance. If B turns toward A each time, that would count as a shift. Copying slower than the next coda, or of rhythm, is not tested.
