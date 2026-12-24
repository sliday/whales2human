# Packet 03 after seeing the masked counts

Given afterwards: 2003-09-10 15, 2018-05-20 11, 2019-08-29 16, 2021-08-03 4, total 46 hunts of 8 listeners.
My blind reading gave 14, 11, 16, 4, total 45 of 8. The gap is one hunt on 2003-09-10. choices.md, calc.py and result.json are unchanged.

## Answer

Yes, one reading: **choice 12, from (a) to (c)**. For "the companion hunted for at least 10 of the 20 minutes", count every hunting dive of the
companion, also one whose start is not seen. That gives 15, 11, 16, 4.

- **The hunt it adds:** the first hunt of sw03_253a. During its first 20 minutes sw03_253b was in a hunting dive all the time, but that dive
  began 148 s into b's record, so its start counts as unseen. I scored that as 0 minutes of companion hunting.
- **Why the text supports it:** parent.md defines a hunting dive by length and depth only. A seen start belongs to *complete*, and the plan asks for
  "whole hunts" of the listener, not of the companion. The seen start was my addition, made because the usual rate needs a phase.
- **What it leaves open:** the phase of a dive with an unseen start. I counted it from the first listed click, which the text does not say.

I would not have found this without the numbers. choices.md names (c) as a reading, but I took (a), and I did not run (c) in the first round
or say so in the first report.

## The counts do not single out this reading

Of 27 changes tried, three give 15, 11, 16, 4: (c); (c) with the ten minutes measured to the decision minus 5 s, which is the same change;
and dropping the seen-start rule for the listener. The last adds a different hunt, the first of sw03_253b.
I reject it because "both ends seen" is written in the plan. The choice between them rests on the text, not on the counts.

## Effect on the result

The verdict stays *not supported* under every reading below. Seed 1, 9,999 draws. The first line repeats calc.py.
The plan prints a cue spread of 1.54 and a stay spread of 3.3 min, without a formula. The spreads below use n - 1 and do not settle the matter.

```
calc.py reading: [14, 11, 16, 4] = 45, slope 0.114, p 0.3895, next 20 min 0.257 (35), without a date {'2003-09-10': 0.04, '2018-05-20': 0.35, '2019-08-29': -0.41, '2021-08-03': 0.13}, spread cue 1.48 stay 3.11 (n-1)
(c), unseen-start hunts also in usual rate: [15, 11, 16, 4] = 46, slope 0.278, p 0.2284, next 20 min 0.199 (36), without a date {'2003-09-10': 0.04, '2018-05-20': 0.49, '2019-08-29': 0.11, '2021-08-03': 0.3}, spread cue 1.60 stay 3.33 (n-1)
(c), usual rate from seen-start hunts only: [15, 11, 16, 4] = 46, slope 0.250, p 0.2503, next 20 min 0.268 (36), without a date {'2003-09-10': 0.04, '2018-05-20': 0.46, '2019-08-29': 0.05, '2021-08-03': 0.27}, spread cue 1.59 stay 3.33 (n-1)
no start rule for the listener: [15, 11, 16, 4] = 46, slope 0.132, p 0.3678, next 20 min 0.280 (36), without a date {'2003-09-10': 0.04, '2018-05-20': 0.37, '2019-08-29': -0.4, '2021-08-03': 0.14}, spread cue 1.48 stay 3.08 (n-1)
```

## Counts by date under each reading tried

One change at a time from calc.py unless two are named. Order: 2003-09-10, 2018-05-20, 2019-08-29, 2021-08-03.

```
as in calc.py                                                      [14, 11, 16, 4] total 45, 8 listeners
--- companion hunting (choice 12, 11)
(c) all hunting dives, also with unseen start                      [15, 11, 16, 4] total 46, 8 listeners
companion: both ends seen                                          [13, 10, 16, 4] total 43, 8 listeners
(b) both ends seen, <= 70 min                                      [13, 10, 12, 4] total 39, 8 listeners
10 of 20 min measured to decision - 5 s                            [14, 11, 16, 4] total 45, 8 listeners
(c) and measured to decision - 5 s                                 [15, 11, 16, 4] total 46, 8 listeners
--- seen starts and ends (choice 3)
no start rule for listener, companion as before                    [15, 11, 16, 4] total 46, 8 listeners
no start rule for listener or companion                            [16, 11, 16, 4] total 47, 8 listeners
record starts at first listed click                                [14, 10, 16, 3] total 43, 8 listeners
record starts at first listed click, companion all                 [14, 10, 16, 3] total 43, 8 listeners
--- clicks on both tags (choice 5)
(b) only 2018 and 2021                                             [16, 11, 20, 4] total 51, 8 listeners
only first click of the five                                       [14, 11, 16, 4] total 45, 8 listeners
2018, 2021 and 2003                                                [14, 11, 20, 4] total 49, 8 listeners
2018, 2021 and 2019                                                [16, 11, 16, 4] total 47, 8 listeners
start also not beside                                              [14, 7, 10, 4] total 35, 7 listeners
end within 30 s                                                    [16, 12, 18, 4] total 50, 8 listeners
end within 45 s                                                    [15, 12, 17, 4] total 48, 8 listeners
end within 90 s                                                    [14, 11, 15, 3] total 43, 8 listeners
end within 120 s                                                   [14, 8, 14, 3] total 39, 7 listeners
shared clicks with {'strict': True}                                [14, 11, 16, 4] total 45, 8 listeners
shared clicks with {'start': 1.0}                                  [14, 11, 18, 4] total 47, 8 listeners
shared clicks with {'start': 5.0}                                  [14, 11, 16, 4] total 45, 8 listeners
shared clicks with {'nclick': 4}                                   [14, 7, 15, 4] total 40, 7 listeners
shared clicks with {'nclick': 6}                                   [14, 12, 16, 4] total 46, 8 listeners
shared clicks with {'tol': 0.001}                                  [14, 12, 16, 4] total 46, 8 listeners
--- others
no minimum of three per listener                                   [14, 11, 16, 6] total 47, 9 listeners
(c) and no minimum of three                                        [15, 11, 16, 6] total 48, 9 listeners
(c) and shared rule only 2018, 2021                                [17, 11, 20, 4] total 52, 8 listeners
```

Programs: variants.py (counts), variants_score.py (slopes). Both load the functions of calc.py.
