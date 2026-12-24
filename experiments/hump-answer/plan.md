# Plan: does a humpback whale answer the call of a companion?

Written on 2026-12-24 before the time from one whale's call to another's was looked at.

**Why here.** In our sperm whale tables one tag hears several whales and the caller is a guess from angles. Shearer, Parks and colleagues (Zenodo 10.5281/zenodo.18530673) put tags on every member of five feeding groups of humpbacks, two or three whales each. The caller of a call is the whale whose tag has it loudest. This is the plainest setting we know for the question of this project: does the sound of one whale tell what another does next, beyond its own rhythm?

**Seen so far:** numbers of calls and of runs per whale. The clocks of the tags were set against each other by the calls that both hold, to .1 s (`--clocks`). Nothing on order or delay.

**Units.** Calls of the hours in which all tags were on. A call on several tags within .4 s is one call. Its caller is the one tag marked "focal" or "possibly focal"; two such tags, or "unknown", give no caller. A run of a whale begins after 8 s without a call of its own. Five groups, 12 whales, 742 runs.

**Score.** Runs that begin 0 to 4 s after the end of a call of another tagged whale of the group.

**Chance.** The starts of each whale moved by 20 to 120 s, back or forth, against the calls of the others, 4,000 times. This keeps the runs, the rhythm of each whale and the busy and quiet minutes that they share.

**The trap.** If one call within a run of A is given to B by mistake, it looks like a prompt answer. So a run of B of one single call that stands between two calls of the same other whale, each less than 4 s away, is thrown out before the score. This throws out true short answers too and makes the test harder.

**Vote.** Two-sided p below .05 and the same direction in at least four of five groups. More starts than by chance: they answer. Fewer: they wait for each other to stop. Neither: no exchange at this scale.

**Also reported:** all runs with nothing thrown out; only the hours without other whales near ("Validation"), where the caller is most certain; the time from call to answer.

**Rivals if they answer.** Something that excites both whales within seconds, a lunge or a net of bubbles. If so, a companion's call should stand as often just after the start of a run as just before it. Callers mixed up in runs of two or more.

**Power** (`results/planted.txt`): if 5% of runs are begun as answers the vote passes in 96% of made-up sets, with none in 3%.

---

**Note of 2026-12-24, after the score.** The vote passed (104 of 742 runs, 44.6 by chance, p .0002, five of five groups). The trap of the plan was larger than we thought. We had guarded against single calls given to the wrong whale. The arrival times at two tags (`peaks.py`, `audit.py`, written after the vote) show that the marked caller changes within runs of one source. The claim is withdrawn.

**Note of 2026-12-24, after the reviews of #2573.** Nothing above is changed.

- **Verdict:** planned claim withdrawn, callers unresolved. The note before this one says that the marked caller changes "within runs of one source". That is too strong, since a kept lag can also come from two whales close together.
- **The fit of the clocks**, which "to .1 s" does not give: the differences between all calls of two tags, in bins of .5 s from -20,000 to 20,000 s. Start from the middle of the fullest bin. Three times, add the median of the differences that lie within .8 s of it. Every tag is set against the first of its group. The counts depend on it a little: with the clocks moved by .035 to .1 s the vote is 103 to 105 of 741 to 744.
- **Where the program differs from the words above.** It keeps all hours not marked "Separate", also where the notes of one tag have ended. It drops a wedged single call between two calls with the same mark, also when that mark is "unknown" or "no tagged whale". By the words of the plan: 92 of 591 in the shared span, 109 of 770 with the rule for wedged calls, both p .0002 (`recount.py`).
- **The rival check** promised above had not been reported: 72 runs with a companion's call just after their start, 45.4 by chance, against 104 and 44.6 just before it.
