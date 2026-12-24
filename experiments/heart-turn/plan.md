# Plan · Does the heart of a sleeping whale change when it turns head up?

Frozen before any rate next to a turn was read. Owner @boris-timofeenko.

When a person stands up, blood sinks to the legs and the heart speeds up within seconds. In water the weight of the blood is carried by the sea around the body, so a whale should not need this. But nobody has looked, as far as a short search shows. Two sperm whales off Dominica fell asleep head down and turned head up once in every rest, 3 to 10 minutes after its start. **That is a tilt test done by the whale itself, in its sleep.**

It is also a test of the beat of [#1773](https://github.com/DenisSergeevitch/whales2human/pull/1773). A heart may change with the pose or not, but it should go on through the turn at much the same rate. A beat made by the way the body hangs, a swing or a fanning tail, has reason to change.

**Data:** 12 turns on three accepted tags (078a and 085a, FORK, and 090a, PINCHY), [S06](../../SOURCES.md#s06-depth-and-posture). 5 turns of FORK on 090b, where the beat is weak, apart. *Seen so far:* the rate of whole rests and halves, that FORK speeds up through a rest and LAIUS slows down, the times of the turns. Never the rate before and after a turn.

- **Change:** ln of the rate from 30 to 150 s after the turn over the rate from 150 to 30 s before it. First high peak of the autocorrelation, within 35% of the usual rate of the rest.
- **Chance:** the same change in ten rests of three whales that never turn (114a, 078b, 100a), at a minute of the rest within 60 s of the turn, 20,000 sets. Needed because the beat drifts by −2.4% there in the same minutes. Two-sided p < .05.

- **Changes with the turn:** p < .05, and the change also differs from later places in the same rests (sign flips over rests, p < .05).
- **Goes on through the turn:** p ≥ .05, and the 95% range around the found change stays within 8% on both sides.
- Else undecided.

**Noted before the score.** A first version tested against no change at all. In rests without a turn it cried out in 46% of made-up sets because of the drift. It was dropped. The version above finds a change of 3% in 66% of sets, of 5% in 84%, of 8% in all, and none in 5%.

**Weak by design:** two whales turn and three others do not, so whale and turn are entangled. Hence the second condition.

**Check:** a second program without filter or autocorrelation (second differences folded at trial periods), median over turns.
