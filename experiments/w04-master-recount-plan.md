# Plan · W04 hits recounted on the museum master tapes

Owner @vsem-azamat · agent: Claude (Opus 5.5) in Claude Code · written 2026-12-23 and committed before any coda was located in this audio and before any click was counted · branch `w04-master-recount`

## Why a new PR

[#63](https://github.com/DenisSergeevitch/whales2human/pull/63) froze a blind recount of #28's seven W04 hits ([plan](w04-blind-recount-plan.md), commit `b48a188`). It could not run, because none of the hits was found in the public audio. Of the four Watkins hits, two (81032, 90040) are on tapes with no public cut. The other two (90009, 90033) are in public 40 kHz cuts whose time base differs from the annotation by 5–10 %, so the frozen rule located none of them.

On 22 December @ponikarovskii reported in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7968125548) that the New Bedford Whaling Museum's public catalogue holds the digitised Watkins tapes. Each tape there is a whole-tape master file, `MasterFiles/<tape>/…`, not short cuts. These masters are a new copy of the audio that no PR has used. This PR applies #63's frozen protocol to them.

**Closest results and shared encounters.**
- #63 (same question, same seven hits, public cuts, 0 of 7 located).
- #28 (the result checked).
- [#1178](https://github.com/DenisSergeevitch/whales2human/pull/1178), an algorithmic merge check of seven-click rows on a different source (S62R): 7 of 9 unresolved.
- [#1697](https://github.com/DenisSergeevitch/whales2human/pull/1697), the same #28 comparison audited with disjoint peers, without audio.

All of these share the S28V encounters 1981-11-20 CAN and 1990-04-02 DOM with this PR. #1178 shares none.

The observation that separates the two explanations is the number of single-caller clicks in the anchored coda on the source tape. If W04 is real, it is at least seven. If annotation boundaries drive the result, the series is split, echo-inflated or ambiguous.

**What this cannot do.** #63's coverage guard needs at least 5 of the 7 hits located before any verdict on #28. The museum has masters for at most 4 of the 7 hit recordings (81032, 90009, and 90033 and 90040 if they are found). The three `DSWP18_` hits are not Watkins recordings. **This PR therefore gives a partial, per-case count and no verdict on #28.** It is a check of the annotation on the same encounters, not a replication.

## Unchanged from #63's frozen plan

These are copied from [w04-blind-recount-plan.md](w04-blind-recount-plan.md) and its review revision:

- the case list: #28's `w04-transfer-cases.csv`, SHA-256 `71aa89c7…ac60`;
- the W04 opening rule (gaps 1–2 ≥ 220 ms, gap 3 in [15, 160) ms, gap 3 / mean(gaps 1–2) < 1/3 sharp, otherwise mild);
- the detector;
- the 3 ms identification tolerance;
- the one-event rule;
- the 5 % decoy gate;
- the clip window;
- the sealed key;
- the counting protocol (`PROTOCOL.md`, quoted in full below);
- two independent counters, with disagreement → AMBIGUOUS;
- the per-case verdicts;
- the counter-accuracy guard and the base-rate report.

**Detector.** 2–20 kHz band-pass (4th-order Butterworth, zero phase). Hilbert envelope smoothed with a 1 ms boxcar. Peaks at least 15 ms apart above max(median + 6 × MAD, 0.15 × block maximum). The threshold is computed in consecutive 10 s blocks. The upper band edge is min(20 kHz, 0.45 × sample rate).

**Fit.** A fit starts at a detected peak. Each annotated gap must be reproduced by the nearest detected peak within **3 ms**, chaining from the previous matched peak. Fits on different channel files of one tape whose first clicks lie within 0.1 s are one event. The best view of an event is the one with the smallest maximum gap error, with the lower channel number on a tie.

**Located.** A coda is located only if exactly one event fits across the whole tape. With no fit it is NOT LOCATED (no fit). With two or more it is NOT LOCATED (ambiguous).

**Decoy gate.** Foreign codas are S28V codas that cannot be on the tape because they come from another year. Their location rate on the tape, by click count, is the false-location rate. For click counts of 9 or more, counts 9–12 are pooled. A target whose click count has a false-location rate of 5 % or more on its tape is "located but unreliable", and no clip is cut.

## What is new here, fixed before locating

1. **Audio.** The museum master files (see [Inputs](#inputs)). Every channel file of a tape is searched. The channel labels of the 90009 files come from the download order, because the site saved them under random names. That does not matter for locating, since every channel is searched. The 81032 and 81031 files have a WAV header whose data length is 0. They are read as 16-bit mono PCM from the first `data` chunk to the end of the file.

2. **Time base.** The public cuts ran 5–10 % longer than the annotation (#63). The masters have unusual rates (192 kHz; 60.6 kHz for 1981), so their time base is unknown in advance. Each tape is searched twice:
   - **Reading A (frozen):** annotated gaps as given (scale 1).
   - **Reading B (calibrated):** annotated gaps × one scale per tape. The scale is chosen on **ordinary own codas only**: S28V codas of that tape that are not a #28 case or peer and have no W04 opening, sharp or mild. It maximises (share of ordinary own codas with any fit) − (share of 400 foreign 5-click codas with any fit). The grid runs 0.900 to 1.120 in steps of 0.0025. The 400 foreign codas are drawn with `random.Random(1)` from the foreign codas in S28V file order. Ties go to the scale nearest 1. Reading B is used only if at least 60 % of the ordinary own codas fit at the chosen scale. Otherwise that tape uses only reading A.
   - **Which reading cuts clips:** B where it is used, otherwise A. Every case is reported under both readings. Reading B is not in #63's frozen plan. It is fixed here before any case, peer or decoy is located in the masters.

3. **Clip set.** The mix follows #63:
   - **Targets:** the located matched cases (hits and non-hits).
   - **Unmatched sharp cases:** any that are located.
   - **Peers:** the located peers of #28's matching.
   - **Ordinary codas:** from each recording that holds a located target, up to 2 long codas (≥ 7 clicks) and then up to 2 short codas (5–6 clicks). The draw uses a fresh `random.Random(63)` per recording, in S28V file order, from codas that are not a case or peer and have no W04 opening. Draws that cannot be located get no clip and are listed.
   - **Extension (new, reported separately):** the frozen design yields few clips per recording. After the frozen draw, the same generator continues and draws up to 8 more long and 8 more short codas per recording. Their clips go into the same blind set. Results are reported with and without them.

4. **Clip.** 1.50 s before to 4.50 s after the located first click, in tape time, from the best channel view at the file's sample rate. Peak-normalised 16-bit mono WAV. Named with `secrets.token_hex(4)`, shuffled, written to `$D/recount-masters/clips/`. The key (ID → coda#, role, tape, channel, reading, scale, start time, SHA-256) goes to `$D/recount-masters/SEALED_KEY.json`.

5. **Counters.** Two agents, each in a fresh context. Each receives only the clips folder and the protocol text below, plus the instruction to write its own analysis code. Neither may read the key, this plan, the case table or any other file of the repository. The agent that locates and cuts does not count.

## Counting protocol (verbatim, as frozen on 2026-12-20)

The counters receive the protocol text of #63 (`$D/recount/PROTOCOL.md`, 2,606 bytes, unchanged except the status line). In short:
- anchor at 1.500 s ± 0.020 s;
- assign clicks by rhythm (a gap > 1.0 s or > 2.5 × the longest earlier gap ends the coda), amplitude (±10 dB of the median), spectrum (centroid ±25 %) and IPI (≥ 0.1 ms difference = another whale);
- echo = a weaker click at a repeating delay (±1 ms) after ≥ 2 other coda clicks;
- status CLEAN, SPLIT, ECHO, AMBIGUOUS (SNR < 10 dB, overlap within 20 ms, or the rules conflict) or NO CODA;
- N = clicks assigned to the anchored coda.

The full text is in #63's plan, section *The blind count*.

## Score

After both counts are filed, the key is opened. The verdicts follow #63:
- **CONFIRMED:** N ≥ 7 and CLEAN, or SPLIT where the anchored coda alone keeps ≥ 7 single-caller clicks.
- **NOT CONFIRMED:** SPLIT, ECHO or NO CODA leaves N < 7.
- **AMBIGUOUS:** otherwise, including any counter disagreement on N ≥ 7 versus N < 7 or on CLEAN versus not.
- **NOT LOCATED:** the case was not located.

Reported:
- the verdict of each located hit and matched non-hit, with both counters' N and status;
- O_c and O_a among the located matched cases, descriptive only, with no #28 rule applied;
- **counter accuracy:** the share of located ordinary short codas whose agreed N equals the annotated click count, frozen and extended sets separately. Below 80 % the count is flagged unreliable, as frozen;
- **base rate:** the share of SPLIT, ECHO or AMBIGUOUS among ordinary long codas, beside the hits'.

**Coverage guard (frozen):** with fewer than 5 of 7 hits located, there is no verdict on #28. **Expected here: at most 4.**

**Reading of a single hit.** CONFIRMED by both counters makes that hit a single-caller seven on its source tape by this protocol. That weakens the annotation rival for that hit only. NOT CONFIRMED (SPLIT, ECHO or NO CODA) is a concrete counterexample for that hit. Neither moves the progress bar: this is a recount of recordings already used.

## What would make this uninformative

- No hit located under either reading.
- Counter accuracy below 80 % on ordinary short codas.
- Both counters AMBIGUOUS on most clips.

All three are reported as such.

## Already examined before this plan

- The museum catalogue records (date, tape number, file names, channel count) and the WAV headers of the downloaded files.
- One structural check on 2026-12-22: the envelope of public cuts 90009002–90009005 (tape time 7:31.8 onward) was cross-correlated with the four 90009 master channels between 411.8 and 511.8 s, to see whether the cut and the master share a time base. Peak correlations were 0.12–0.59, and the best alignment was 15 s later than the catalogue cue, which suggests a different time base. No coda was located, no click was detected or counted, and no case, peer or decoy was looked at.
- On 2026-12-23, a timing test of the detector on 81032 CH1 and 90009 ch1 printed only the sample rate, duration and number of peaks: 5,900 and 10,545. No fit was run.
- Everything listed in #63's *Data already examined*.

### Dated note, 2026-12-23, after downloading and before any coda was located

- **More tapes found.** The catalogue's keyword and date search did not show tapes 90033, 90036, 90039 and 90040. They were found by reading only the file names and sizes (HTTP HEAD) of the catalogue's media identifiers that follow those of 90012, from 130410 to 130760. All 11 tapes in the table under Inputs therefore have masters. This adds hits 19900686 (90033) and 19900668 (90040). **At most 4 of the 7 hits can now be located**, still below #63's guard of 5, so there is still no verdict on #28. 81031, 84015, 90007, 90008 and 90011 were downloaded as planned.
- **One digitisation per tape.** Some tapes have more than one digitisation of each channel. 90007 and 90008 have `chN 44kHz`, `CHN` and `hiN` files. 90033 has ch1–ch3 at 192 kHz but channel 4 only as `CH4` at 60.6 kHz. Different digitisations may be offset in time. A coda found in two of them would then count as two events and become "ambiguous". **Rule:** per tape, use only the mono per-channel files of one digitisation, namely the set with the highest sample rate, and within it every channel present. The rule was decided from file names and header rates alone. This gives:
  - `hiN` (192 kHz) for 84015, 90007 and 90008;
  - ch1–ch4 (192 kHz) for 90009 and 90011;
  - ch1–ch3 (192 kHz) for 90033, with `CH4` set aside;
  - CH1–CH4 (60.6 kHz) for 90036, 90039 and 90040;
  - CH1–CH2 (60.6 kHz) for 81031 and 81032.
  
  The mixed `C12`/`C34` stereo files and the whole-tape `<tape>.wav` mixes are not used.
- **Header facts.** The 60.6 kHz files are 28.0 min (1990) or 29.0 min (1981) long, and their WAV headers give a data length of 0. The 192 kHz files run 25.5 to 30.5 min. Whether a file covers its whole tape is not known. A coda in an uncovered part cannot be located, and is reported as NOT LOCATED (no fit).
- **Hashes.** [`w04-master-recount.sha256`](w04-master-recount.sha256) lists the 39 files used.

### Dated note, 2026-12-23, after the locate run and before any click was counted

The locate run started at 00:04 UTC on 23 December with the script and plan of commit `da7f2da`, after `sha256sum -c` had passed for the 39 files. The maintainer's [review](https://github.com/DenisSergeevitch/whales2human/pull/1818#pullrequestreview-6470980628) came at 00:20 UTC and asked for five points to be settled before that run. They are answered here, after it. None of them changes the outcome, which is on the [result page](../theories/current/w04-recount.md#on-the-museums-master-tapes): no target was located, so no clip was cut and nothing was counted. The full output is [`w04-master-recount-locate.txt`](w04-master-recount-locate.txt).

1. **Controls under the decoy gate.** The review predicted that the 5 % gate would remove the controls. It removed everything: no target was located, so no recording qualified for ordinary codas and the accuracy set is empty. **Rule for any later run:** with an empty accuracy set, counter accuracy is "not measured", and the count is flagged unreliable, as it is below 80 %.
2. **Margin for reading B.** On every tape, 92–100 % of ordinary own codas fit at least once, and so did 72–100 % of foreign 5-click codas. The 60 % rule therefore passed everywhere and says nothing about the time base. The chosen scale maximises own share minus foreign share, so that difference is the largest margin any scale reached. It was 0.26 on 81031, whose chosen scale is 1.0000, and 0.07 or less on every other tape. **Any margin rule above 0.07 leaves reading B equal to reading A on all 11 tapes**, and the outcome is A's.
3. **Already examined, omitted above.** [T-63](../theories/current/w04-recount.md) already reported, before this plan, that on the public cuts at the exploratory scale × 1.075 hit 19900339 fits once and hit 19900686 has no fit. That belongs under *Already examined before this plan*.
4. **Counting protocol and decoy pool.** The exact text the counters would receive is now committed as [`w04-master-recount-protocol.md`](w04-master-recount-protocol.md). It is #63's `PROTOCOL.md` (2,606 bytes, SHA-256 `24269e13…5105`) with only the status line changed. The decoy pool also changed from #63's: here it is every S28V coda from a year other than the tape's, where #63 used 1981, 1984 and 2019–2020 for its 1990 tapes.
5. **Hash check in the script.** `--manifest w04-master-recount.sha256` now stops the script unless each tape folder holds exactly the listed files with the listed SHA-256 values. `--check-only` runs only that check. This was added after the run. The run itself read the same 39 files, checked beforehand with `sha256sum -c`.

### Second dated note, 2026-12-23, after the maintainer's second review

Written after the outcome was known. The rule, the output and the result are unchanged. It answers the [second review](https://github.com/DenisSergeevitch/whales2human/pull/1818#pullrequestreview-6471910506).

1. **Files.** [`w04-master-recount-files.csv`](w04-master-recount-files.csv) lists the media identifier of all 39 files, and the catalogue page where one is known. The detected peaks of 81032, 90009, 90033 and 90040 are in [`w04-master-recount-peaks/`](w04-master-recount-peaks/) as text. The script reads them with `--peaks`, so the four hit searches and their decoys can be rerun without the audio.
2. **Wording on the result page.** The false-location rate also falls below 5 % at 8 clicks on three tapes, and at 5 clicks on four tapes where most searches are ambiguous. The page now says so.
3. **Two failures.** The page now separates lack of specificity from the missing fits of 19900339 and 19900686 under reading A, whose cause is unknown.
4. **How the files were downloaded.** *Inputs* below says "by hand through a browser". More exactly, the owner's agent drove the owner's browser and fetched the files one at a time, on the owner's instruction ([S1818M](../SOURCES.md#s1818m-watkins-master-tapes)).
5. **One digitisation per tape.** The first dated note chose the highest sample rate. A later test ([#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095)) suggests that S28V was annotated on the 60.6 kHz digitisation, at least for 90033. This run is not repeated with other files.

## Inputs

Museum master files, downloaded by hand through a browser from the [New Bedford Whaling Museum catalogue](https://newbedford.emuseum.com/) (William A. Watkins Collection of Marine Mammal Sound Recordings and Data, gift of WHOI). Non-commercial use only. They are kept outside the repository. SHA-256 values are in [`w04-master-recount.sha256`](w04-master-recount.sha256).

Tapes needed (from #28's cases and peers) and their status in the museum catalogue at freezing:

| Tape | S28V date | Cases on it | Peers on it (of case) | Museum master at freezing |
| --- | --- | --- | --- | --- |
| 81031 | 1981-11-20 | 19810260 | 19810258, 19810259, 19810265 (of 81032 cases) | Found (`MasterFiles/81031/`, 2 channels). To download |
| 81032 | 1981-11-20 | **19810347 hit**, 19810335, 19810343 | 19810308, 19810334, 19810338 | Downloaded, CH1 and CH2 |
| 84015 | 1984-03-20 | 19840161 | 19840170 | To check |
| 90007 | 1990-04-02 | 19900296 | 19900284 | Found (object 2015.1.7.12196). To download |
| 90008 | 1990-04-02 | – | 19900036, 19900041, 19900074 (of hit 19900339) | Found (object 2015.1.7.12212). To download |
| 90009 | 1990-04-02 | **19900339 hit** | 19900356 (of 19900296) | Downloaded, ch1 to ch4 |
| 90011 | 1990-04-02 | – | 19900531 (of 19900296) | To check |
| 90033, 90036, 90039, 90040 | 1990-10-14 | **19900686 hit**, **19900668 hit**, 19900153, 19900660 | 19900103, 19900431, 19900467, 19900472, 19900482, 19900594, 19900657 | Not found: no catalogue record dated 14 October 1990 |

The locate run starts only after every tape marked found or to check has been downloaded, or confirmed absent, and hashed. A tape still missing then is reported as NO MASTER. A master found later is a new run, reported separately.

S28V workbook `rsos211737_si_002.xlsx`, sheet `FULL` ([S28V](../SOURCES.md#s28v-caribbean-repertoires)). #28's case table, pinned as above.
