# Plan, written 22 December 2026 before any new sound was opened

**Rule under test.** A row of kind coda with `likely` of 0.5 or more and without the flag `endfire` is a real coda. The rule was found after judging. Corrected basis (owner's review of #1539): 18 of 18 on encounters that no development detection belongs to, not 31 of 32.

**Known before opening sound** (file names, headers, metadata, committed tables only)
- NCEI holds one towed-array survey with sperm whales, the one we used (HICEAS 2017). Its only other towed set (DCLDE 2011) is dolphins.
- Encounters are joined as in #1415: same ship, under 6 h and under 100 km apart. 30 joined encounters, 22 already in a sample. The other 8 have no likely row without `endfire`. One of them, 236, has three hydrophones on one array and the program cannot run on it.
- So **test A, on recordings that NOAA marked as sperm whale, has 0 rows of the 60 needed. It is not possible, and no rule is loosened to make it possible.**

**Test B, a different and harder question.** Does the rule hold in sound that nobody marked as sperm whale? Minutes: six channels, 6 h or more from every sperm whale detection of the same ship (distance is not used, which is stricter), in an array period with a known wiring. NOAA's listeners heard no sperm whales there, so real codas should be rare. A failure of B says nothing against the rule inside marked encounters, and a pass of B is not test A.

1. **Supply first.** Ten-minute blocks in order of time, every sixth, first one drawn with seed 1062. Also every eligible minute within an hour of the sperm whales seen from the ship on 8 November 2017, 15:55 ship time (9 November, 01:55 UTC), which have no acoustic detection. The program of #1539 runs unchanged. Only counts are read.
2. Rows are grouped into places: same ship, gaps under 6 h. **If the count of likely rows without `endfire`, at most ten of one place, times six is below 60, stop: too few rows.** No judging, no verdict.
3. Otherwise run all other eligible minutes, then draw: 60 or more likely rows without `endfire`, at most ten of one place, at least six places; 20 likely rows with `endfire`; 20 hidden codas; 20 empty places; random order; two fresh judges, opposite orders, committed judge rule, no key.
4. **Guard.** The draw fails if a row lies in a joined encounter of any earlier sample or within 6 h of a sperm whale detection of the same ship.

**Reading of B.** Real = both judges say C or B. Judges are trusted if both accept 80% of hidden codas over 12 dB and reject 90% of empty places. Pass: 80% or more real and the lower 95% Wilson limit above 65%. Fail: anything less. Under 60 rows: no verdict.

**Wiring.** Taken from the nearest detection in time of the same array period (`same array`). It cannot be checked without loud clicks. A wrong wiring loses codas, so a low count is not proof of absence.

**Not computed.** Anything on how codas of different directions or whales relate.
