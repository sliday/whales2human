# Method for the outside author and the recounter

Written 2026-12-24. Write your own program from this text and the data file alone. Nothing here says what we found or expect.

**Please do not open** any other file of this run, any program or page about T-1171, or anyone else's code or notes on these tracks. If the text allows two readings, do not guess from elsewhere: name both, choose one, and report what the other gives if that is cheap.

There are two separate jobs. Do only the one you were given.

| Job | Sections | You report |
| --- | --- | --- |
| **A. Kept share** | 1 to 4 | counts and kept shares |
| **B. Planted sets** | 1, 2, 3 and 5 | one row per planted set |

**Never compute any statistic of two whales at the same real time.** In both jobs, one whale of every pair is moved by 2 to 10 minutes.

## 1. Data

`experiments/beat-pace-trains.txt`, made by @lemonleks from NOAA PIFSC's towed-array recordings of 2017 (source S08 of this repository).
SHA-256 `50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398`. Check it first.

One line is one followed whale ("track"): date, track number, time of the first click, the times from each click to the next, then `|`, the first 10-s bin, and one direction per bin.

- Click times are in units of 10 microseconds since the start of that encounter. Add them up as whole numbers, then divide by 100,000 for seconds.
- Directions are in units of 0.05 microseconds. Divide by 20,000 for ms. `-` means no direction in that bin.
- 10-s bin b covers 10b to 10(b + 1) seconds. Minute w holds bins 6w to 6w + 5, so a click at time t is in minute floor(t / 60).
- Each date is one encounter. Tracks: 705 (16 July), 837 (18 September), 2,020 (28 October).
- "File order" is the order of the lines.

## 2. The score

All medians average the two middle values if the count is even. All inequalities are strict unless written otherwise. In every pair, A is the whale whose clicks give the phase and B is the whale whose intervals are studied.

### Exact ties

Recorded clicks and directions are whole numbers of small units, so exact ties happen. Without a rule, the rounding of the computer decides them. **Two values that differ by at most 1e-9, in the unit of the comparison (seconds, ms, or a plain ratio), count as equal.** This holds in every section:

| Comparison | If equal | Written out |
| --- | --- | --- |
| B's click 15 ms from a click of A | too close, the click is dropped | keep it only if the distance is above 0.015 + 1e-9 s |
| Gap in direction of 0.5 ms | it counts | the gap is at least 0.5 - 1e-9 ms |
| Two smallest gaps | a tie, the first in the file wins | the first A whose gap counts and is at most 1e-9 ms above the smallest gap that counts |
| A's last click at or before s | a click at s is "at or before" | A's last click at or before s + 1e-9 s, wherever a phase is taken, also in the filled copy |
| Whether a pair exists | touching is not overlap, no pair | A's first click + 10M < B's last click - 1e-9 s, and A's last click + 10M > B's first click + 1e-9 s |
| Minute of a click | a click on the boundary is in the later minute | floor((t + 1e-9) / 60) |
| Regular interval | not regular | \|x_k / m_k - 1\| < 0.25 - 1e-9, and 0.3 + 1e-9 < m_k < 2 - 1e-9 |
| Filling, 15% | not filled | \|x_k / (n m_k) - 1\| < 0.15 - 1e-9, with the same limits for m_k |
| Filling, rounding x_k / m_k | an exact half goes to the even number | within 1e-9 of a half counts as a half |

There is no margin for the spread v, the clipping, or the published values +9.1166 and +12.1248. These compare sums of logarithms and cosines, where an exact tie is not to be expected.

### The steps

**Regular intervals.** Interval x_k runs from click k to click k+1. m_k is the median of intervals k-5 to k+5, using those that exist at the ends of a track. x_k is regular if |x_k / m_k - 1| < 0.25 and 0.3 s < m_k < 2 s.

**Changes.** For each click k of B with x_(k-1) and x_k both regular, the change is ln(x_k / x_(k-1)). It belongs to the minute of click k.

**Minutes of B.** A minute counts if it has at least 15 changes and its spread v = 1.4826 x median|change - median change| is above 0.004. Then

- e_k = (change - median change) / v, clipped to [-4, 4]
- u = 1000 x v x (median of x_k over those clicks), in ms

The recorded tracks have 560, 523 and 1,167 such minutes.

**Moves.** A is moved by M ten-second bins: M is 12 to 60 or -12 to -60, one value per encounter. An ordered pair (A, B) of different tracks of one encounter exists if A's first click + 10M is before B's last click and A's last click + 10M is after B's first click. Then B "hears" A.

**Gap in direction, per pair and minute.** Over the bins b of B's minute in which B has a direction at b and A has one at b - M: the absolute value of the mean of (A's direction - B's direction). The pair-minute counts only if at least one such bin exists and the gap is **at least 0.5 ms**.

**Phase.** At time s, take A's last click at or before s. If the interval that starts there is regular, the phase is 2 pi x (time since that click) / interval. Otherwise, or outside the track, there is none.

**Clicks used.** Of the changes in B's minute, keep click k if A has a phase at t_k - 10M, and if each of B's clicks k-1, k and k+1, taken 10M earlier, is more than 15 ms (0.015 s) from the nearest click of A. At least 15 must remain, or the pair-minute is dropped. This uses A's clicks as recorded, never the filled copy of section 3.

**Sums per pair-minute.** c and s are the cosines and sines of A's phase at the kept clicks, each minus its mean over them. P_ij = c_i c_j + s_i s_j. All sums run over all ordered i, j, with i = j included.

- S = sum of P_ij e_i e_j
- E = sum of P_ij r(|k_i - k_j|), with r = 0 beyond 6 clicks
- I = sum of P_ij squared

r(g), for g = 0 to 6, is one value per encounter: the mean of e_i e_j over all pairs of changes of one whale in one counted minute whose clicks are g apart (g = 0: the mean of e squared). It uses all changes of all counted minutes, before any pair is formed, and the same tracks that are being scored.

**Pooled beat = 2 x sum(S / u^2 - E / u^2) / sum(I / u^4)**, in ms squared, over all pair-minutes of the three encounters together.

**Nearest-only beat:** the same, but for each minute of each B only the scored pair-minute with the smallest gap. Ties go to the first A in the file.

## 3. The filled copy of A

A second copy of each A, used **only as the source of pushes**.

- Regular intervals stay.
- For any other interval, n = x_k / m_k rounded to the nearest whole number (ties: section 2). If 2 <= n <= 6, |x_k / (n m_k) - 1| < 0.15 and 0.3 s < m_k < 2 s, cut it into n equal parts and treat them as regular.
- Any other interval stays a gap with no phase.

"Phase in the filled copy" is the phase of section 2 with these clicks and these regular intervals. m is not computed again.

## 4. Job A: the share of a push that is kept

No noise and no random numbers. Use the recorded tracks and **all 98 moves** in every encounter. Delays L: 0, 0.25, 0.5, 1, 1.5, 2, 3, 4 s.

For each pair-minute and its kept clicks (section 2), let t'_k = t_k - 10M and let f(t) be A's phase at t in the source:

- yc_k = cos f(t'_k - L) - cos f(t'_(k-1) - L)
- ys_k = sin f(t'_k - L) - sin f(t'_(k-1) - L)
- a term without a phase is 0
- N = (sum c_k yc_k)^2 + (sum s_k yc_k)^2 + (sum c_k ys_k)^2 + (sum s_k ys_k)^2
- kept(L) = sum(N / u^4) / sum(I / u^4), over all pair-minutes, moves and encounters
- **relative kept share = kept(L) / kept(0)**, with the same version in both

c, s, u and I are those of section 2. Click k-1 is B's previous click, whether or not it is itself kept.

| Version | Source | Clicks used |
| --- | --- | --- |
| 1 | filled copy | as in section 2 |
| 2 | recorded clicks | as in section 2 |
| 3 | recorded clicks | only the kept clicks that have a phase at t'_k - L and at t'_(k-1) - L for **all eight** delays; at least 15 again; c, s and I worked out again from these clicks |

**Report**

1. The number of intervals, of intervals that are not regular, and of intervals filled for n = 2, 3, 4, 5 and 6.
2. For each version, the number of pair-minutes and of clicks used, summed over the 294 encounter-moves.
3. For each version, kept(0) and the relative kept share at all eight delays: pooled, and for each encounter (sums over that encounter only, divided by its own kept(0)). Four decimals.

## 5. Job B: planted sets

**One planted set** has a cell, a number i, a push size in ms, a delay L in seconds and a rule for who pushes.

1. Draw the random numbers (below): one move M per encounter, and a phase a and a slide b for every whale that each B hears.
2. Rebuild every track B click by click. s_0 is its first click, and

   **s_(k+1) = s_k + x_k + (size / 1000) x sum over the pushing whales A of cos(f_A(s_k - 10M - L) + a + b s_k).**

   - f_A is the phase in the **filled copy** of A. A whale without a phase adds 0.
   - x_k is B's recorded interval. s_k is the already rebuilt click.
   - A is always taken as recorded, even though it is itself rebuilt when it plays B.
3. Work out regular intervals, changes, minutes, e, u and r again from the rebuilt tracks. Directions stay in their recorded bins. Minutes come from the rebuilt click times.
4. Score all pairs at move M with section 2: rebuilt B, recorded A. The score is not told L or who pushed. Pairs are those of the recorded tracks (first and last clicks as recorded).

**Who pushes**

- **Every whale:** all whales that B hears.
- **Nearest whale:** for each click k, take the minute of B's **recorded** click k. Only the whale with the smallest gap of at least 0.5 ms in that minute pushes. Ties go to the first in the file. If there is none, nobody pushes. The pusher of a minute is chosen by the gaps in that minute alone. All a and b are still drawn.

**Random numbers.** numpy `default_rng(1_000_000_000 + 10_000_000 * cell + i)`. Please use numpy, so that single sets can be compared. The order of the draws:

1. **All three moves first**, by date: `int(rng.integers(12, 61) * rng.choice([-1, 1]))` for 16 July, then 18 September, then 28 October.
2. Then the tracks: all tracks of 16 July in file order, then all of 18 September, then all of 28 October. For each track B: `2*pi*rng.uniform((0, -0.2/60), (1, 0.2/60), (H, 2))` for the H whales that B hears, in file order. The first column is a (radians), the second is b (radians per second). With H = 0 nothing is drawn.

**Cells to compute**, each with i = 0 to 99:

| Cell | Delay L | Push | Who pushes |
| ---: | ---: | ---: | --- |
| 4 | 1 s | 4.5 ms | every whale |
| 5 | 2 s | 4.5 ms | every whale |
| 7 | 0 | 4.5 ms | every whale |
| 8 | 0 | 5 ms | every whale |
| 23 | 0 | 4 ms | nearest whale |
| 24 | 0 | 5 ms | nearest whale |

**Report**

1. A CSV with one row per set: cell, i, the three moves, the pooled beat and the nearest-only beat, with at least 10 significant digits.
2. For each cell, the number of sets with a pooled beat at or below **+9.1166**, and the number that also have a nearest-only beat at or below **+12.1248**. These two values were published for the real pairs, without a delay and without the tie rule. Use them as they are.
3. Any set in which a rebuilt click lands on the edge of a 1e-9 margin, so that rounding could decide it, if you notice one.

After your report is in, you will get our table of single sets and count the same two numbers in all of its rows.

## 6. With either report

Give the program, the versions of Python and its packages, the commands, the running time, and every place where this text was unclear or allowed two readings.
