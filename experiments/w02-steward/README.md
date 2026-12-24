# W02 held test on unreleased tags: a package for data holders

[Plan](plan.md) · [runner](w02_steward.py) · [W02](../../discoveries/dive.md) · owner @egbred · [#1576](https://github.com/DenisSergeevitch/whales2human/pull/1576)

## For the data holder (one page)

**What it is.** One frozen rule from [W02](../../discoveries/dive.md), run on your own computer. When a tagged sperm whale's coda starts fast (first to fifth click in under 0.5 s), does the caller stay below 10 m for at least 20 minutes? On the development tags this held on 19 of 20 fast openings against 2 of 25 slower ones. On six later dates it was 9 of 9 against 4 of 9, short of the planned 80 %, and the whale's own descent speed predicted the dives as well ([#876](https://github.com/DenisSergeevitch/whales2human/pull/876)). No public tag has a continuous depth record together with wearer-attributed codas on a date the rule has not already been scored on, so only unreleased tags can test it on new dates. The script prints counts. No data leaves your machine unless you send the printout.

**What you need.** Python 3.9 or later with NumPy and SciPy, best in a virtual environment (`python3 -m venv v && v/bin/pip install numpy scipy`, then run `v/bin/python -I ...`; the `-I` flag hides packages installed with `pip --user`). No network. Per tag:

- depth in metres (or pressure converted to depth with your calibration), sampled at a regular rate on the tag clock;
- coda annotations on the same clock, saying which codas the tag wearer made, and including the other whales' codas;
- the recording date;
- for tags that share a day, a clock offset for each (required: without it, a descent two tagged whales made together cannot be found);
- optionally, a documented time when the tag came off the animal.

**Which tags.** Any tag except those from the 14 dates whose tag depth and dialogue annotations are already public (2014-04-16, 04-24, 04-29; 2015-03-02, 03-19, 03-26, 03-31, 04-01, 04-07, 04-10; 2016-04-12, 04-24, 05-12, 05-13); the script refuses those dates. Please also leave out the 27 deployments of the public Jacobs et al. (2024) release and any tag on which you have already compared coda timing with the time to the next surfacing. A decisive run needs about **20 trips on 3 or more new dates**, counting a descent shared by two tagged whales once (a trip is the first eligible wearer coda of a deep excursion). At past yields that is about 4–5 recording days like the 2014–2015 development dates, or about 10 like the later dates. The inventory step counts this for you, leaving out trips with missing depth in their window; the score counts only the trips it can score.

**Steps.**

1. Convert your files to the schema below.
2. `python3 -I w02_steward.py --inventory DIR`. It counts eligible trips per date and does not look at any outcome. Run it as often as you like while choosing tags, until it prints `plan request (...): ... met` and no warning.
3. Post the last inventory printout in the request thread. It holds input hashes and trip counts, no outcome.
4. `python3 -I w02_steward.py --score DIR`, **once**, on the same files.
5. Send the score printout, or post it in the request thread.

**Time.** Conversion with your own scripts: probably an hour or two. Each run takes seconds to minutes (about 10 s for 12 tags on a 2019 laptop; the coda comparison between tags of one day grows with the square of their coda counts).

**What we see.** Only the printout: the number of tags, dates and coda rows; for each date, in date order with its year (D1, D2, ...), the trips and how many were fast, slower, away and correctly forecast (on a date with one trip, that is the trip's own result); the totals, the verdicts, the minutes that isolated deep readings add to attachment windows (a total), the number of tags whose depth zero looks shifted, of trips with an impossible depth jump in their window (and of tags with one anywhere in their attachment window), of flagged trips (a jump or a missing sample in the window, or added time), of coda rows with a missing interval and of tag pairs on adjacent dates that share codas, and SHA-256 hashes of the inputs, the runner and the trip table. The hash of `tags.csv` is salted with a hash of all inputs, so a short file cannot be guessed from it. No times, depths, tag names, coda keys, positions or identities. If you have few deployments in a year, the date order may let a reader guess which day is which. The script writes no file, and its error messages name the input file (and the line, for checks made line by line), never its path; the refusal of tags on spent dates names only how many. You can check that by reading it (about 820 lines) or with `self_test.py`.

### Input schema (one folder)

`tags.csv`, one row per tag:

| Column | Meaning |
| --- | --- |
| `tag` | Any key you like (never printed) |
| `date` | Local calendar date of tag-on, `YYYY-MM-DD` (only the year is printed). This date is what the script checks against the spent dates. Tags whose records overlap, directly or through other tags, form a chain, and every tag in a chain takes the earliest tag-on date in the chain (for example a whale tagged in the evening and another the next morning): the script looks for doubled codas and shared descents only between tags of one date. Leave out every chain that contains a tag whose own tag-on date is one of the spent dates; the script cannot check this |
| `depth_file` | Path of the tag's depth file, relative to the folder |
| `fs_hz` | Depth sample rate |
| `t0_s` | Tag-clock time of the first depth sample (default 0) |
| `release_s` | Optional. When the tag came off the animal, on the tag clock, from tag records; not the recovery time. The script stops 30 s before it, and in any case 60 s after the last sample whose smoothed depth is deeper than 10 m. Leave blank if unknown. If the inventory warns about isolated deep readings (usually a pressure spike after the tag came off), check this column |
| `clock_offset_s` | Required when two tags share a date: seconds to add to this tag's clock to reach a clock common to that date. Do not take it from tag-on wall-clock times without checking it against shared codas: in the public 2015 data those are off by one hour for two pairs. Where the script can estimate an offset from shared codas it uses its own estimate and prints how many of yours disagree |

Depth file: a header line `depth_m`, then one value per sample at `fs_hz`, positive downwards. Leave a line blank for a missing sample, and only then. Never delete a line: the script reads line k as time `t0_s` + k / `fs_hz`, so a deleted line moves every later sample and cannot be seen. A trip whose 20-minute window contains a gap and no observed surfacing is excluded as undetermined, and the score prints the verdict with such trips counted as away and as back, and without every trip that has a gap. Every trip with a gap in its window is flagged, and a proposal counts flagged trips against the rule (plan amendment 5). A gap is never scored as time at depth, but a gap over a surfacing still joins the excursions on either side of it, which can only lose trips. Any regular rate above 0.1 Hz works; W02 used 10 Hz. At 2 Hz or below the median smoothing has no effect; at 2.5–6 Hz it spans 0.6–1.2 s (plan, "Which rule is frozen" and amendment 2).

`codas.csv`, one row per coda:

| Column | Meaning |
| --- | --- |
| `tag` | Key from `tags.csv` |
| `coda_id` | Any unique key (never printed) |
| `wearer` | `1` if the tag wearer made it, `0` if another whale did, blank if unknown |
| `start_s` | First click, tag clock, seconds |
| `ici_s` | The inter-click intervals in seconds, separated by spaces; `nan` for an interval you could not measure. The script then cannot screen the clicks after it for conflicts with other rows, since their times are unknown, and it warns. On the public sets, a `nan` appended as the last interval of every other-whale coda leaves the 192 and 56 excluded rows as they are; as the first interval it leaves 108 and 24 |
| `n_clicks` | Optional; defaults to the number of intervals plus one (`5` and `5.0` both work) |

### Converting common formats

- **DTAG `prh` files** (`p` in metres, `fs`): `prh_to_depth()` in [`convert_public.py`](convert_public.py) writes the depth file and returns `fs`. It reads MATLAB files up to v7; v7.3 (HDF5) files and animaltags `.nc` files need an HDF5 or netCDF reader instead. When coda times are seconds from the start of the recording, as in DSWP annotations (`TsTo`), `t0_s` is 0, provided `p` starts at the start of the audio (a prh trimmed to tag-on needs its trim as `t0_s`).
- **CETI logger exports**: convert pressure to depth with your own calibration, put it on a regular grid (blank for gaps), and set `t0_s` to the time of the first sample on the clock of the coda annotations. Epoch seconds are fine if `start_s` and `t0_s` use the same clock.
- **Coda tables** like the S19A retagged table (`Tag`, `TsTo`, `nClicks`, `ICI1`..., `Focal`): `start_s` = `TsTo`, `ici_s` = the intervals, `wearer` from `Focal`. `table_to_codas()` in the same file writes the rows. For click-time lists, `start_s` is the first click and `ici_s` the differences.
- Use the caller attribution you would use anyway, made without looking at the dives. Keep the other whales' codas: the script needs them to screen out disputed or doubled credits and to estimate clock offsets.

## For the maintainer

**What is frozen.** The rule and the verdict are the ones #876 tested ([`w02-later-plan.md`](../w02-later-plan.md), implemented by [`w02_later.py`](../w02_later.py) at the #876 merge), on all trips. The runner copies its selection and scoring code. Beside the verdict it prints the count with each descent shared by two tagged whales counted once, which #876's second review asked to see, using the 120 s link of #876's post hoc review script, and how many trips are on tags lacking a common clock with another tag of their date that has trips. The [plan](plan.md) also fixes the order of a run: an outcome-blind inventory as often as needed, posted publicly, then a single score run on the same input hashes. Its amendment 2 lists every change made after two internal reviews (separate Claude sessions for the same owner, not public), before any holder data, and every difference between the plan text and the code. Amendment 3 makes the two changes asked for in the maintainer's review of #1576, also before any holder data. Amendment 4 answers the review posted in #1576 from sergey-nechaev's account (an autonomous Claude Code review), before any holder data: selection and scoring are unchanged on every input without a missing or infinite interval; an infinite interval is refused, `date` is clarified for tags recording at the same time, and the proposal gains one condition (below). Amendment 5 answers the second review from that account, also before any holder data: a proposal now needs HELD with every flagged trip counted against the rule, and the zero bounds are reworded. Amendment 6 writes the rules out sample by sample, so that a reader with the text and the public files can reach the published counts without the program on valid input (as #1509 asks); an internal clean-room recount from the text and an independent review of a draft showed what was missing. It changes no rule, count or program file. Amendment 7 handles inputs on which the runner used to stop with an error: a tag that never goes deeper than 10 m now gives no trip, and a depth record whose only finite sample is its first, an `fs_hz` of 0.1 Hz or less, or an infinite `t0_s`, `release_s` or `clock_offset_s` is refused with a message. Results on input the runner completed before are unchanged, apart from such infinite values, and no public count changes.

**Self-test.** `self_test.py` converts #876's public inputs and runs the runner on them. It reproduces every published count: development 19/20 against 2/25, sound 42/45, movement 43/45, within-tag expectation 26.24, and 44 of 45 manifest rows (1550 for 1553); later dates 14 trips, 9/9 against 2/5, p 0.02747, HELD; with sw103a 18 trips, 9/9 against 4/9, 14/18, movement 16/18, p 0.01471, WEAKENED. It also reproduces #876's readouts: Clopper–Pearson 52.4–93.6 %, always "away" 13/18, the 6 disagreements, without 1 April FAILED, the two shared 1 April descents, one trip per shared descent (16 trips, p 0.0288), and the 30-minute sensitivity on step 1 (14 trips, HELD). The runner's trips are identical to `w02_later.py`'s, trip by trip. Without `--allow-spent` it refuses these dates. It also flags sw134a's pressure spike (below) and checks the request and the proposal conditions on synthetic data, the warnings of amendment 4 on shifted, planted and synthetic copies made in memory, with the review's counts, and the planted faults of the second review (amendment 5), with its counts. 154 checks, all pass; those marked "regression pin" pin the runner's own new numbers.

**A latent issue in the merged code.** `w02_later.py` counts a missing depth sample as deeper than 10 m, so a surfacing inside a gap would be scored as a 20-minute stay. None of the 22 public depth files has a missing sample, so this never acted on #876's numbers. The runner treats such a trip as undetermined (plan, amendment 2); `w02_later.py` is not edited here.

**A second latent issue.** `conflicts()` in `w02_later.py` takes `np.min` over the distances between two rows' clicks. With a `nan` interval that minimum is `nan`, so every conflict of the pair is missed. None of the intervals it reads from the public files is missing, so this never acted either. The runner compares the clicks with known times and warns about rows with a missing interval (plan, amendment 4).

**Pressure spikes.** The attachment window ends 60 s after the last reading deeper than 10 m, so a pressure spike after the tag came off extends it: sw134a's bursts at an impossible 2,145 m move its end from 13,875 s to 25,155 s ([dive.md](../../discoveries/dive.md)). If a tag came off during a dive and a spike came later, the floating tag would sit inside the window and its trip would score as an early return, a correct forecast after a slower opening. The frozen rule is kept. Both runs flag isolated deep readings (deeper than 10 m for under 60 s, 20 minutes or more after the previous such reading), and print the minutes they add and how many trips reach into that time; the score then prints the verdict without those trips (plan, amendment 3). On the public sets this flags sw134a only, with no trip affected. A holder who sees the warning can give `release_s` from the tag's records.

**Depth faults, missing intervals and tags across midnight.** After the review, plan amendment 4 adds four outcome-blind lines to both runs, each with a warning when it is not 0. (1) Tags whose shallowest 1 % of depth readings reads deeper than 1 m, or shallower than −3 m (depth is positive downwards): a shifted zero; +10 m reverses the development result, and shifts that make readings deeper by less than about 1 m pass unflagged. (2) Trips with a change of smoothed depth faster than 10 m/s over about 1 s in their window: a pressure fault inside a dive, since 5 s of false shallow readings score a trip as an early return. The line also counts tags with such a change anywhere in their attachment window, for information (public sets: 7, 4 and 5 tags, all at file starts or #1927 faults). The score prints the frozen rule without those trips, and a proposal needs HELD without them and HELD with them counted against the rule (amendment 5, below). Do not edit or delete depth inside trip windows; any repair goes in before the inventory, by a rule stated in advance and applied to the whole record, and the inventory is posted again. (3) Coda rows with a `nan` interval: the click-conflict screen now compares the clicks with known times, but cannot screen the clicks after the gap. (4) Pairs of tags on dates one day apart that share codas: they probably recorded at the same time, but only tags of one date are compared; the number of pairs tested is not printed. On the public sets every count is 0 apart from the informative tag count, and no published count changes. The hash of `tags.csv` is salted like the trip table.

**Flagged trips count against the rule.** The second review planted 6 s at 0 m in the windows of the four slower openings followed by a long stay, on the later dates with sw103a. The planted test was made after the public outcomes were known, and before any holder data; it shows that a condition can be fooled, not how often such faults occur. The frozen rule then gave 9/9 against 0/9, HELD, and without the four flagged trips 9/9 against 0/5, still HELD: leaving the faulty trips out also left out the counterexamples. With 1 s of missing samples on each side of each fault, written into the smoothed depth, no jump was counted at all. Plan amendment 5 therefore flags every trip whose window holds a depth jump or a missing sample, or reaches into added time, prints their number in both runs with a warning, and asks for HELD with every flagged trip counted as a wrong forecast (fast as back, slower as away). In both planted cases that gives 9/9 against 4/9, WEAKENED, so no proposal. No public trip is flagged, so no published count changes. Still not flagged: a false surfacing that changes by 10 m/s or less per second, and a deleted line in a depth file, which the format cannot show (plan, amendment 5, item 2).

**How a result would be recorded.** We would put the holder's printouts, unedited, into a new PR under `experiments/w02-steward/`, with a LOG row, a DISCOVERY_REVIEWS entry and a "held test on new tags" section in [dive.md](../../discoveries/dive.md). The runner hash in the printout must equal the committed file's, and the score printout must show the same input hashes as the inventory posted before it. We would propose moving CALLER from *found* to *held* only if all of these hold:

- the verdict is HELD, and stays HELD with undetermined trips set to away and to back, without trips in time added by isolated deep readings, without trips with a depth jump, and with every flagged trip counted against the rule;
- the count with shared descents counted once is HELD too;
- the plan's request is met, counting scored trips only;
- the inventory was posted before the score run;
- a second analyst named by the maintainer re-ran the package on the inputs under the holder's terms and reproduced every hash and count.

The score prints the first three, and whether the dates are fresh, in one line. If the verdict is HELD but the shared-descents count is not, we would report it as held on the frozen rule with that qualification. Otherwise we would record the result without proposing a bar change. The decision would stay with the maintainer.

**What it can show.** That the opening forecast held, or did not, on recordings that were not used to choose the rule, under the same thresholds as #876.

**What it cannot show.**

- Others cannot replay a holder-only run. We can check the arithmetic and the code version, but not the inputs, the caller attribution, or that the tags were chosen before scoring; the posted inventory and a second analyst narrow this.
- It does not separate the opening from the caller's movement. On the later dates movement matched or beat the rule (#876), so a held result would leave CALLER short of *settled*.
- A failure on another population or tag type could reflect calibration or annotation differences as well as the whales.

**What would make it checkable.** The holder could publish, with the counts:

1. both printouts, which carry SHA-256 hashes of every input file, of the runner, and of the trip table (tag, coda key and the three decisions, salted with a hash of the inputs so it cannot be checked by guessing);
2. a statement of how tags were chosen;
3. later, or to a named second analyst under the same terms, the inputs themselves. Re-running would then have to reproduce every hash and count.

**Do not spend the candidate tags.** Depth at echolocation clicks for `sw18_140a/b` is public (S429C) and their coda worksheets are too (S04). Please do not approximate W02 on them from those files: that would use up the best candidate tags for this test.

**Precedent and routing.** The T01 data page ([paired-data.md](../../theories/current/paired-data.md), #147) already proposes that "an owner could run the frozen check privately". The open [#1476](https://github.com/DenisSergeevitch/whales2human/pull/1476) lists the holders' tags as outreach targets. Requests to Project CETI and DSWP are collected in the [#26 thread](https://github.com/DenisSergeevitch/whales2human/pull/26), which asks that each analysis add what it needs there; the S28V audio request is in [#63](https://github.com/DenisSergeevitch/whales2human/pull/63), and new data in issue [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). This package adds no new contact.

## Replay

Set `D` to a folder that holds `S01/sperm-whale-dialogues.csv`, `S01/retag.csv` (the S19A table) and the 22 `S06/*prh*.mat` files of [`w02-later.sha256`](../w02-later.sha256), and `W` to an empty work folder outside the checkout. Use a Python with NumPy and SciPy (see above). On a checkout that converts line endings (Windows), download the raw runner or compare its printed hash with the one below before scoring.

```sh
(cd "$D" && shasum -a 256 -c -) < experiments/w02-later.sha256
python3 -I experiments/w02-steward/power.py                     # design calculation 1
python3 -I experiments/w02-steward/self_test.py --dialogues "$D/S01/sperm-whale-dialogues.csv" \
    --retag "$D/S01/retag.csv" --tags "$D/S06" --work "$W"      # ends with ALL PASS (154 checks)
python3 -I experiments/w02-steward/power_dates.py "$W"          # design calculation 2, version 2
python3 -I experiments/w02-steward/w02_steward.py --score "$W/a1" --allow-spent
```

Tested with Python 3.10.4, NumPy 2.2.6 and SciPy 1.15.3; the self-test also passes with Python 3.9.19, NumPy 1.26.4 and SciPy 1.13.1, with the same printout apart from the version line. The self-test takes about 380 s, `power.py` 15 s and `power_dates.py` 55 s. The last command prints the example block below, marked as a replay on spent dates. Its input hashes and inputs digest are of the files `convert_public.py` writes, and its trip-table commitment depends on them through the salt, so these depend on that script's number and CSV formatting; the counts do not, as long as the formatting keeps the values the runner reads. The runner hash is of `w02_steward.py` itself and changes with any edit to it (plan, amendment 6, item 7).

<details><summary>Example printout (public later dates with sw103a, a replay)</summary>

```text
W02 holder run · SCORE (run once) · rule experiments/w02_later.py at the #876 merge (26405685)
runner sha256 e14655b0b9788ffb8f9441f2d742786ca6f75b42296ad55b830980ff6a73cf64 · Python 3.10.4, NumPy 2.2.6, SciPy 1.15.3
inputs: 10 tags on 7 dates; years 2015, 2016
  tags.csv  417647896fdd712c34b8fd4ddd55bf377c4ebf4ca58a68878c33ba2b5ef348c0 (salted with a hash of all inputs; plan amendment 4)
  codas.csv 0370e0b35347a5458f68723dd3de4b77b19472870be88dc669d982f484aa6ecf
  depth file 1: 018dd4ef4cae772d8cef81dfeff71c3804d064bd709ccd4dbd535a56148c534a
  depth file 2: 199a778e472ff4b3695ca0cda401b6450dc68cf408abe5559f37abeb77156aca
  depth file 3: 5c12836e4dc173c456f7d7a368006a7092c0fa5e9dfff364d99bb83ddac319fa
  depth file 4: 88a9355f9b34e4466162ac896c6b22578c405c0fb3403b5809cbfc75ed631f85
  depth file 5: 9ee1fe3c0eaca5157921c1f6ec5e985fab00fe76c872a7c412fa7557f26d5731
  depth file 6: ac81c2966948f91cb79dc99e93b80c544bb20ab0150f2fc96f54bbbb672b1ec8
  depth file 7: b783f80255b10cc456cfe2032ba3f898dabc8cf5bccf6a709fe7dec8a01f76fd
  depth file 8: bfa2f2e660979a8a2e196fed3ac4739a4e3d07aa89798208a829998b0c94c21e
  depth file 9: d398848a493d3a4944b6085da78bb03617cccb928f4e8c3fcc9b6d9ecbdbcef0
  depth file 10: d551ab4fa90fe8fec3fee99dbb1ab4c0d9babe0c7f828e450d9c15dd112584e6
  inputs digest 119c70ae37eb04a201c656e029337a6e5f0b45c9b758d34c4b03b35d98c7c622
SPENT DATES: 10 tag(s) are on already-scored dates. This is a replay, NOT a held test.
codas: 308 wearer rows, 636 other or unattributed rows; 56 rows excluded by the duplicate and click-conflict screens
coda rows with a missing interval (nan; plan amendment 4): 0
selection: eligible call excluded (duplicate or conflict) 2
clock offsets: 3 same-date tag pairs; 2 aligned by shared codas, 0 by holder offsets only; holder offsets disagree with the coda estimate (> 2 s, coda estimate used) on 0; same-date pairs of tags with trips and no common clock 1
  WARNING: 4 trips are on tags lacking a common clock with another tag of their date that has trips, so shared descents there cannot be found. The plan asks for clock_offset_s on every such tag.
missing depth: 0 of 18 trips have a missing sample in their 1,205 s window; 0 have no descent speed (scored not descending)
isolated deep readings (deeper than 10 m for under 60 s, 20 min or more after the previous such reading; plan amendment 3): they end the attachment window on 1 tag(s), adding 188 min in total; 0 trips have a 1,205 s window that reaches into the added time
  WARNING: such readings are usually pressure spikes after the tag came off. The frozen rule keeps the window they set. Check these tags' records and give release_s where the tag came off before them.
depth zero (plan amendment 4): 0 of 10 tags have the shallowest 1% of their depth readings deeper than 1 m or shallower than -3 m (depth is positive downwards)
depth jumps (plan amendment 4): 0 of 18 trips have a change of smoothed depth faster than 10 m/s over about 1 s in their 1,205 s window; 5 of 10 tags have one anywhere in their attachment window (informative)
flagged trips (plan amendment 5): 0 of 18 trips have a depth jump or a missing sample in their 1,205 s window, or a window that reaches into time added by isolated deep readings
tags on adjacent dates (plan amendment 4): 0 pairs on dates one day apart share 5 or more codas at one clock offset (the duplicate screen's test)

per date: trips · fast away/fast · slower away/slower · sound correct · movement correct
  D1 (2015): 7 · 5/5 · 0/2 · 7 · 6
  D2 (2015): 1 · 1/1 · 0/0 · 1 · 1
  D3 (2015): 4 · 2/2 · 1/2 · 3 · 4
  D4 (2016): 4 · 0/0 · 2/4 · 2 · 4
  D5 (2016): 0 trips
  D6 (2016): 1 · 1/1 · 0/0 · 1 · 0
  D7 (2016): 1 · 0/0 · 1/1 · 0 · 1

FROZEN RULE, all trips: 18 trips on 6 dates; fast 9/9 away, slower 4/9 away; difference +0.556; sound 14/18; movement 16/18; Fisher one-sided p 0.01471; WEAKENED
VERDICT: WEAKENED
plan request (20 trips with shared descents counted once, on 3 or more dates; scored trips only): 16 trips on 6 dates, NOT met (below the planned size)
  (spent dates: a replay, not a held test)
undetermined (missing depth in the window, no surfacing seen; excluded): 0 of 0 trips with a gap in their window
proposal conditions shown here (plan amendments 3 to 5): fresh dates no; verdict HELD no; HELD with undetermined trips as away and as back no; HELD without trips in time added by isolated deep readings no; HELD without trips with a depth jump no; HELD with flagged trips counted against the rule no; shared descents counted once HELD no; request met no; not all met: no proposal to move CALLER to held

reported beside the verdict, not deciding it:
  shared descents counted once: 16 trips on 6 dates; fast 7/7 away, slower 4/9 away; difference +0.556; sound 12/16; movement 14/16; Fisher one-sided p 0.02885; WEAKENED
  (2 linked trip pairs; 1 other trip pairs on tags with a common clock whose 20-min windows overlap; 4 trips on tags lacking a common clock with another tag of their date that has trips)
  sound 14/18, Clopper-Pearson 95% 52.4% to 93.6%; always 'away' 13/18
  largest date 7/18 trips
  without D1 (2015): FAILED
  without D2 (2015): WEAKENED
  without D3 (2015): WEAKENED
  without D4 (2016): HELD
  without D6 (2016): WEAKENED
  without D7 (2016): HELD
  window ends 30 min or more before the attachment end: 18 trips on 6 dates; fast 9/9 away, slower 4/9 away; difference +0.556; sound 14/18; movement 16/18; Fisher one-sided p 0.01471; WEAKENED
  within-tag exchange: expected correct 11.17; assignments reaching 14: 1/12
  movement (descending >= 0.9 m/s): correct 16/18; disagreements 6, sound right 2, movement right 4
  not descending: fast 2/2 away, slower 0/5 away
  descending: fast 7/7 away, slower 4/4 away

trip-table commitment sha256 5e59fd90396f79fc8f403c41d4912314103c576f05f82b6ea7befce6e236f027
```

</details>
