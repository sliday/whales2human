# Two checks after the first score

24 December 2026. The [plan](plan.md) stands. The first calculation
at `ec15081af` gave 219 pairs, 91.89% by date against 58.74% for
choosing the larger interval and 54.87% for the generic reference.
The independent table check agreed. In the stereo subset loudness got
30 of 31 measurable assignments and pulse proximity got 25½. This
raises two questions about the reading. No additional data, new
decision threshold or change to the verdict.

* Could the fixed comparator simply be a poor choice? Give a single
  constant reference **all the answers**. On the same 219 pairs,
  maximize the equal-date score over every fixed value in ms. The
  choice changes only at a midpoint between the two readings.
  Test every distinct midpoint, each adjacent open interval (its
  centre), and both exterior regions (extreme midpoint ±1 ms). Keep
  half credit on equality. This is an in-sample upper bound only for
  nearest-to-one-constant rules. Also show the original comparison
  limited to dates with ≥5 pairs, keeping the donor pool fixed.
* How do these pairs relate to the 120 in [#2616](https://github.com/Serouce/whales2human/blob/090b12cbcd3da8f01fafb786e1697d539a1a4182/experiments/join-pulse-clock/plan.md)?
  Recount its 159 starts by the same T-737 windows, accepting any cue
  whose measured whole-call median differs by >0.10 ms from the
  median over **all** unflagged complete measured wearer calls on
  the tag. For the 120 require the same cue to have a measured first
  pulse interval >0.10 ms from the earlier reference, A+20 ms < t,
  E−60 s ≥ on, t < off. Match those starts to the original 262 by B's
  CSV line. Report losses by reason and how often B itself is within
  0.10 ms inclusive in the retained intersection. Conditioning on the
  whole-call comparison and A's difference favors an easy assignment.
  Never replace the primary denominator with this subset.
