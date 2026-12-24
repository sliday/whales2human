# Does one extra descent survive a five-minute restart flag?

2026-12-23 · @ormeilu · exploratory calibration and reproduction, before scoring

Closest is [T-1667](../../theories/current/listener-map.md) on **the same six Dominica dates below**. If the deep recipient moves 10 m once when a companion resumes clicking, the five-minute flag should detect fewer such responses than when every flagged minute gets an extra 10 m, even on identical time shifts. [T-891](../../theories/current/injected-response.md) injected turns and activity on overlapping tags. Here the suspected mismatch is between a sustained change in forecast errors and a single change of depth. Neither the [simultaneous bounds check](https://github.com/DenisSergeevitch/whales2human/pull/1667#issuecomment-7964709033) nor the published power table tested that distinction.

## Fixed replay

Use the [corrected map](../listener-map/gap.py), [data](../listener-map/data.py), [score](../listener-map/listener_map.py) and [input hashes](../listener-map/inputs.sha256) at 9eb22dc6a. All dates spent, including S01 aliases, other tags and reannotations. No reservation, no outside or partial dates. Already read the published results including −2.2 m for the five-minute flag and 100% detection in the original plan. Do not test departures or turns.

| Date | S06 tags in order | Seconds added to local time |
| --- | --- | --- |
| 2014-04-29 | 119a,b | 0,1870.17 |
| 2015-03-02 | 061b,c | 0,3833.84 |
| 2015-03-19 | 078a,b,c | 0,1224.22,2466.84 |
| 2015-03-31 | 090a,b | 0,1449.72 |
| 2015-04-01 | 091a,b | 0,2011.47 |
| 2016-05-12 | 133a,b | 0,109.28 |

Every ordered pair within date. A has an [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) list, B has [S06](../../SOURCES.md#s06-depth-and-posture) pressure. 133b only B. Verify [S19A](../../SOURCES.md#s19a-retagged-deployment) for parent loader only. Use seconds from file origin, add 11.23 s after local 6432 on 091a before adding offsets. Crop 078c pressure to first floor(16346 fs) samples. Sample p at nearest index s fs for integer s from zero below floor((length−1)/fs), round mapped seconds to nearest even on ties, hold last through missing seconds. Same archive as parent, no new attachment check. Depth at ≥200 m supports submergence. No waveform, direct arrival, identity, drift bounds or complete click coverage assumed. A restart is a **list** event. No order inference about hearing.

Sort unique sss per tag on common clock. A restart is first mark or gap ≥120 s. For each same-date pair screen runs of five consecutive marks starting at b in [a−3,a+3) with all four gaps on alphabetically first tag >0.2 s and corresponding gaps differing by <0.002 s. Flag both first marks across all such matches. This retrospective attribution screen can use later marks. Preserve it for audit only.

B dives are maximal ≥10 m runs [a,b) with a>60, b before record end and peak ≥200. Take t=a+300 then every 10 s below b−60 with B depth ≥200. Outcome depth(t+60) minus depth(t), positive down. Exclude missing outcome or predictors. Fit once per held date to all other dates' B rows before pairing, squared error plus unit ridge on all coefficients. Use intercept, trailing speeds over 10,30,60,180 s and their absolute values, depth/500 and its square, running maximum since a minus depth divided by 100, log(t−a) and its square, previous qualifying dive missing and (previous maximum minus depth)/500 (zero if missing). Add B list missing and six flags (all zero if absent). At t use age of last click ≤10, age of last restart ≤60 and ≤300, then click age in (30,90], (30,330], (5,30] each requiring ≥100 clicks in the 300 s ending at last click (open left). Weight w inverse training mean squared residual. Hold forecasts fixed throughout.

Read A at common t plus slide, k seconds from A's rounded first second. Require 330≤k<length, finite movement and no flagged A mark in last 330 s inclusive. At that time use restart age u. Primary X=1[u≤300], secondary 1[u≤60] and max(0,1−u/60), zero if no restart. Last one forecasts the fraction of a one-minute response still to come from past marks alone. For each, remove A movement by weighted regression of X and separately of B forecast error on intercept, A depth/500, 10 s trailing speed, depth <10, depth ≥10 within 120 s of last <10 with speed >0.3, depth ≥200. Ridge 1e−6 throughout. U=sum w times product of residuals, V=sum w times squared X residual. Standardize U/sqrt(V+1e−9) by mean and population SD across 999 parent slides (NumPy default_rng([1,i]), i=0..998, A in table order including 133b, choice of −1,+1 times integer 600..2400 inclusive). Zero variance or absent support means inconclusive. Report true timing z, estimate and SE in metres (centered score and slide SD divided by sqrt(V+1e−9)), descriptive ±1.96 SE and two-sided rank (1+absolute exceedances including ties)/1000. These are associations.

## Change only the added movement

Use [parent power](../listener-map/power.py) draws [2,i], i=0..199. Compare on each identical slide with zero addition and +10 m per flagged forecast (each binary flag separately). For one response add 10 times the fraction of [t,t+60] overlapping [restart,restart+60] for **every** mapped A restart. Include windows starting before it. This is equivalent to one extra 10 m linear descent over 60 s then holding the offset. Apply per ordered pair, including other A marks outside the paired eligibility mask. Future marks enter synthetic outcomes only. No new track simulation or feedback into history. Also test −10 m once and a +10 m ramp delayed by 10 s as challenges. Opposite signs share the same baseline. Count |z|>1.96 as detection as in parent, report wrong signs separately.

Primary prediction is <160/200 detections for one +10 m descent under the five-minute flag while the repeated addition reaches ≥160. Otherwise reject that contrast. Require corrected five-minute real estimate and interval to reproduce to printed precision and zero false alarms ≤20/200 for interpretation. Show paired misses, Wilson 95% simulation intervals and repeat dropping each date from pairs and slides with fits frozen. Tabulate real opportunities, distinct restarts represented and pre-cue windows by date. Verify key counts separately by replaying the parent score with direct overlap arithmetic. No new biological claim or threshold search. Next test would require synchronized new pairs with verified arrivals and one trajectory per B.

Run from root with Python, NumPy and SciPy as for T-1667. Pass a directory containing S06/, clall.txt and retag.csv to `python3 -I experiments/restart-dose/audit.py DIRECTORY`.

### Implementation note, 2026-12-23 before scoring

Restart times are the exact shifted common seconds including fractions. Count distinct (A, restart) as the latest restart at one or more eligible five-minute rows, pooling B tags. Count pre-cue rows if the next restart is strictly inside the forecast minute. For detection, the zero check refers to the primary flag. Report 95% Wilson intervals using 1.96 and zero-null ranks with ties. For the fractional score the repeated comparator uses +10 times the fraction remaining (a diagnostic). Full-sample and omitted-day comparisons use the same slides. Keep the uncorrected plan power as historical context only.
