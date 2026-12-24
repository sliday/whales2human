# Which sound could travel in time?

[Question and results](../theories/current/prefix-tracks.md) · [Verification](prefix_mirror.py) · [Rival paths](prefix_echo.py) · all fits and challenges here are retrospective. Clocks in each comparison are those of this one recorder.

## Same receiver, moving listener

A cue emitted at s induces a reply reaching a moving phone at t. At t, the distance from the original source position to the phone is at most c(t−s)+D by the triangle inequality. The broken path uses propagation at c, listener motion slower than c, and at most D between hearing and emitting points. If the cue reaches that same phone directly at t+G with G positive, its distance at t was at least c(t+G−s)−UG for phone speed bounded by U. Therefore

    (c−U)G ≤ D.

At c≥1,450 m/s, U≤10 m/s and D≤15 m the reversal cannot exceed 10.417 ms. At .25 ms per pick, overturning the two start comparisons requires an additional hidden cue lead exceeding 159.74 or 212.54 ms respectively. Delaying the selected reply peak only worsens the conflict.

## What was matched

Use the [other-phone check](prefix-phones-plan.md) on the final 23 s, with phone numbers starting at one. Use the same highest absolute sample u on phone 6. Reuse the selected 6→1 match within ±750 samples. Add 4 and 5 relative to 6 and 2 and 3 relative to 1 within ±160 samples of the linear delay projection. For channel separation x in metres multiply the reported 3 minus 4 delay in samples by x/(−36.56) and round to nearest, ties to even. Use the same 300-sample signed similarity, earliest maximizer, with no new score cut on these extra matches. All ten narrower 1→2 picks equal the earlier ±400-sample choices. Assemble all lags relative to 6, adding the chosen 1 minus 6 delay for 2 and 3. This reuses the initial detector channels.

**A lower limit on fit error.** On B's first three clicks, the direct 2 minus 1 matches give 518, 506, 526 µs. A rigid array translating at constant velocity v, |v|≤10 m/s, cannot match all three within 6 µs if the middle emission lies strictly between the others on a straight track in the array frame. Speed along that track can vary.

For source coordinate x at emission and fixed array coordinates Pⱼ, flight time satisfies cτⱼ=‖x−Pⱼ−vτⱼ‖. Put W=c²−|v|² and choose H with ‖Hz‖²=‖z‖²+(v·z)²/W. Taking the positive root and subtracting gives

    τ₂−τ₁ = (‖H(x−P₂)‖−‖H(x−P₁)‖)/√W + v·(P₂−P₁)/W.

The additive term is below 4.67 µs in magnitude at .98 m spacing. Thus a lag ≥512 µs is equivalent to r₂−r₁≥k for some fixed positive k with rⱼ=‖H(x−Pⱼ)‖. Rewrite as r₂²−r₁²≥k²+2kr₁. The left side is affine in x and the right side convex. At ±6 µs the first mark satisfies this weakly and the third strictly, so the middle must satisfy it strictly, contradicting its upper bound. Even a fixed differential clock bias of up to 500 µs leaves k positive. This concerns individual 2 minus 1 differences. Curving motion, array shape changes or waveform-dependent peak shifts can evade it.

## Same acoustic times, opposite hearing order

Take a five-segment array of lengths .98, 1, 36.56, .96 and 1 m, all in the xy plane. Segment directions are ((1−t²)/(1+t²),2t/(1+t²),0) for successive values

    −.082492626365   −.073390625942   0   .071438929229   .080405038026

The array translates at U=(−5.36,0,0) m/s. Its end span is about 40.453 m. Take y downward and set phone 1 well below the surface. [S1090S](../SOURCES.md#s1090s-samos-ship-track) motivates the speed only. It gives no measurement of cable bend or speed through water.

Each source begins at X relative to phone 1 at its own first emission, with velocity v relative to the array. Water velocity is w=v+U. The illustrative 1,450 m/s example uses these values in metres and seconds.

| Source | X | v |
| --- | --- | --- |
| A | 123.17379555, 88.90109956, 206.78987270 | 2.22220931, −1.85967308, 1.83845487 |
| B | −56.35614953, 52.72129682, 34.79453371 | 2.91356638, −1.44400919, −3.22959586 |

Solve for each emission e to give exactly its observed phone 6 time relative to that train's first mark. Bracket other arrivals by rational bisection. The largest of 50 lag errors is 8.336 µs rounded up, or 16.138 µs allowing differences between any pair. Reflect B's third coordinate and velocity across the array plane. Every modeled travel time to every receiver is unchanged. For first click to first click, allowing up to 15 m between B's ear and source leaves at least 7.483 ms early versus 7.559 ms late. For A2 to B3 the limits are 9.109 and 5.181 ms. Fits use timings alone. No waveform or amplitude agreement is implied.

### Refitting at every constant speed

A second family keeps the array fixed and refits X and v as affine functions of z=(c−1490)/40. The two strings in `family` contain the intercepts and slopes, ordered as X and v for A then B. We initialized from fits at three speeds, then penalized large errors over eleven speeds, short hearing margins and high velocities. This search used the same data. The following verification of the supplied coefficients does not depend on optimization or a dense grid.

In each train's time frame define

    Dⱼ(e,t) = c²(t−e)² − ‖X+we−Pⱼ−Ut‖².

For t>e, D is positive exactly when the wave has passed. Increasing t or decreasing e preserves passage because every speed of motion is below c. Approximate the first flight to receiver 6 by F. Check D₆(0,F±f) has sign ± with f=.1 ns. For each later click set t=F plus its measured phone 6 difference from mark one. An approximate emission E encloses the emission within h=1 ns if D₆(E−h,t−f)>0 and D₆(E+h,t+f)<0. Check strict emission order. For lag ℓ at receiver j and ε=8.26 µs, require Dⱼ(E−h,t+ℓ−ε+f)<0 and Dⱼ(E+h,t+ℓ+ε−f)>0.

B starts T=.105462+F_A−F_B seconds after A, within 2f. For lead g compare X_A+w_A e_A and X_B+UT+w_B(e_B−g). At g=2 ms require distance plus 15 m below c(T+e_B−g−e_A), taking T low, e_A high and e_B low. In the mirror at g=−2 ms require distance minus 15 m above the wave radius, reversing those choices. Other choices strengthen the inequalities since all speeds are subsonic. An expanding wave that has yet to reach the nearest point of B's moving 15 m ball could not have reached it earlier.

Interpolate rounded proposals for F and E at nine speeds with polynomials of degree eight. Check the signs above exactly over −1≤z≤1, including positive lengths and water speeds below 4.4 m/s. A constant coefficient exceeding the sum of absolute nonconstant coefficients proves positivity. Otherwise check both rescaled half intervals recursively or fail. The bracket widths control proof arithmetic only. This yields opposite signs by over 2 ms even allowing 15 m. The 8.26 µs bound concerns differences with phone 6. It allows up to 16.52 µs between other phones. No refraction, calibration uncertainty or physiological latency has been modeled.

## A test that also allows unpaired echoes

**Suppose the array ends were within 2.24 m of the same depth.** A3 and B4 cannot both come from a single emitter on direct rays or any sequence of reflections in parallel horizontal planes. They need not be the same emission. This allows independent motion of each endpoint, arbitrary tow depth, emission gaps, missing clicks and turns. It requires speeds bounded by 10 m/s for source and phones, c≥1,450 m/s constant, simultaneous end span ≤40.5 m, pick error ≤5 ms and the same image on both phones for each individual mark. This last condition can fail if different rays dominate each phone. There is no measurement of the actual end depths here.

Here is the bound for any family of parallel planes. Freeze both endpoints at the midpoint T between A3's two picked arrival times. For each emission take the image appropriate to that mark, including the actual emitter if direct. Let R be its mean range to the two frozen endpoints. Phone 1 minus 6 lags are +11.754 and −21.272 ms. Phone 6 receives B4 28.400 ms after A3. Each endpoint can move by at most 10 times the time from T to its true reception in seconds. Therefore at the frozen positions the two range differences have opposite signs and magnitudes at least

    A = (1450−10)(.011754−2e)
    B = 1450(.021272−2e) − 10(.023774+2e)

for error e in seconds. Indeed T stays between the true A arrivals. B's two measured times lie .001251 and .022523 seconds after T. At 5 ms, A≥2.52576 m and B≥16.00666 m.

Write p for the frozen vector from phone 1 to 6 and m for its midpoint. For image Y, the difference of squared ranges gives p·(Y−m)=(r₁−r₆)R. Also ‖Y−m‖≤R. If the component of p normal to the planes has magnitude at most H, its contribution is at most HR. Reflection preserves positions parallel to the planes. Thus for true source locations X,

    (A−H)R_A + (B−H)R_B ≤ 40.5 ‖X_A−X_B‖.

The mean receipt times differ by at most .011887+2e seconds. Replacing the two moving mean ranges by frozen ones costs at most 5(.011754+.023774+4e) m in total. Subtract the travel times to bound the absolute emission gap and apply the source speed limit. At 5 ms this gives

    ‖X_A−X_B‖ ≤ .221 + (R_A+R_B)/145.

At H=2.24, even dropping the positive coefficient of R_A after substitution would require (16.00666−2.24−40.5/145)R_B ≤ 40.5·.221. This contradicts R_B≥16.00666/2. [Exact arithmetic](prefix_echo.py) also excludes H through 13.76 m at 1 ms and 15.92 m at .25 ms. All span constraints refer to the same epoch T. The argument does not need a range estimate. It does need a bound on the array's orientation relative to the putative reflectors.

## A steep reflector changes the result

Allow one direct and one reflected path in a fixed plane of unknown inclination. Assume each of the ten marks has six valid picks on a single path, at most one mark per path per emission. The speed limits above bound each receipt gap for an emission interval P between 72P/73 and 73P/72. Thus even after errors, gaps across phones for two marks on one path must agree within a factor (73/72)². Join marks that fail this test in both orders. At ±.25, 1 and 5 ms per pick, 24, 24 and 20 edges respectively force the same two classes up to swapping. In each case all edges cross rows, and the graph is connected.

Enumerate every order-preserving matching in either direction. A direct arrival must precede its own echo on each phone. For every two matched emissions require the same gap condition simultaneously across all twelve receipts. At .25 or 1 ms at most two matches remain. At 5 ms at most three remain. The corresponding minima **six, six and four unpaired marks** follow by subtracting twice the matches from ten.

[Explicit constructions](prefix_echo.py) attain these minima. Each keeps the same bent, moving array and uses sound speed 1,450 m/s and fits all 60 picks. The fixed plane bisects a source and its image at time zero. Reflect its velocity across this plane. Check that receiver and source stay on the same side, then bound all arrivals by exact inequalities at both ends of each tolerance interval. The surface may be placed above the entire construction. A height coordinate is downward here.

| Shared emissions | Error sufficient per pick | Plane inclination from horizontal |
| --- | ---: | ---: |
| A1 with B4, A3 with B6 | 180 µs | 88.94° |
| A1 with B4, A2 with B5, A3 with B6 | 4,700 µs | 90° |
| A1 with B1, A2 with B3 | 510 µs | 88.25° |

The last row tests the specific short-delay account behind the [partner search](prefix-checks.md). Its feasibility at .25 ms remains unresolved here. The other fits achieve their optima at different delays. No field evidence for a steep reflector, received levels, pulse shapes or unmarked arrivals is supplied. The count concerns missing partners in these two selected rows. It cannot count acoustic losses in the water.
