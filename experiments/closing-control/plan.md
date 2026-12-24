# Plan · Would the closing-word test notice people?

24 December 2026, written before any kind of remark was set against a silence. @solucas1 with Claude Code. Design: Claude Fable 5.2. Code and checks: Claude Opus 5.6.
**Exploratory audit** of [T-1661](../../theories/failed/closing-word.md) by @kateryna-che. No new whale result. All material has served other tests.

## Question

T-1661 asked if a tagged whale falls silent for a minute after one kind of coda from another whale. It found nothing (460 decisions, 28 silences, p = .80) and says that a phrase that silences one listener in five "would very likely have been found". That rests on planted answers, alike in all listeners. The idea came from people, who often end a talk with a set phrase, but the test was never tried on people. **Does it notice them?**

**Closest results.** [T-1419](../../theories/current/human-control.md), [T-1533](../../theories/failed/content-test.md), [#2374](https://github.com/DenisSergeevitch/whales2human/pull/2374) and [#2469](https://github.com/DenisSergeevitch/whales2human/pull/2469) tried other tests of ours on the same meetings. None set the kind of remark against the listener's silence. The whale shape is taken from the same 14 dates as T-1661. **What would tell the explanations apart:** if people do carry this link and the test sees it at the size of the whale table, its "no" on whales means something. If people carry it and the test misses it, the "no" excludes only answers as regular as the planted ones.

## Data

- [AMI manual annotations 1.6.2](../../SOURCES.md#sami-human-meetings), SHA-256 `b56e5babb2496b8795deeeda7e71178d7fbc9963f94276cf2a3f4b56ebbc9f9d`: 35 groups of four people, 138 meetings. ES2002, IS1000 and TS3003 served to build the program. The other 32 are scored.
- [S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`: only the number of decisions of each tag.

## People as whales

- **Coda:** words of one person with pauses under 0.5 s. Punctuation and words without times are left out.
- **Tag:** one person through all meetings of the group, in order, with 1,000 s put between meetings, so the ten minute rule of T-1661 drops decisions across them. **Date:** the group. **Other whales:** the other three people.
- **Everything else is the program of T-1661, imported unchanged:** the decision (own call, then another's within 30 s, no own call until both are over), silence of 60 s, baseline, turning inside each tag, 9,999 draws. Only its file reader is passed by. No rescaling is needed: on all 35 groups people give 35,928 decisions and 1,765 silences (4.9%; whales 6.1%).

**Kinds, four as in T-1661, the same for heard and own runs.**

- **F, decides.** 0: the first word is *yeah, yep, yes, mm-hmm, mm-hm, mm, uh-huh, hmm* or *right*. 1: *okay, 'kay, alright, so, well, and* or *but*. 2: other, up to 5 words. 3: other, 6 words or more. Two named types and two sizes, as for whales.
- **S:** 1 or 2 words, 3 to 5, 6 to 13, 14 or more. The shares are close to those of the whale kinds.
- **A, a ceiling that never decides:** what annotators called the last act of the run. 0 backchannel; 1 inform, stall, fragment or none; 2 assess, comment on understanding, positive, negative, other; 3 suggest, offer, any elicit. They knew what came next.

**Strangers.** The same person, with the runs of three people of the next group at the same site, in the meeting with the same letter, cut to the shorter of the two. The own person's seat is the one left out. Nobody answers, but the agenda is shared, so a link made by the phase of a meeting stays. A second set takes the next letter.

**Sample.** 100 draws. Each gives the 14 whale dates 14 different groups, and each of the 20 whale tags another person of that group and one unbroken block of as many decisions as that whale tag has. Mirrored decisions are taken from the same stretch of time. Draws overlap, so they show a spread and are not 100 trials.

## Step 1. Is there anything to notice?

All decisions of the 32 groups, no forecast model: silences after a kind minus silences after the others, inside person and own kind (0 or not), weighted by n1·n2/n. 95% range from 4,000 draws of groups. A kind **passes** if the difference is at least 2 points and its range excludes 0, both halves of the groups (every other one) have its sign, and among strangers it is within 1 point with a range that includes 0. **No kind passes: the audit is void** for that coding.

## Step 2. Does the test notice?

It **notices** in a sample if p ≤ .05 and the kind on top is one that passed step 1, in the same direction. This is only the first step of T-1661. Its full rule also asks for a better held-out forecast and a weak mirror. We count both.

Before people are scored, on strangers: 20% silences planted after one kind, 40 samples a kind, must be found in 32 or more for the average kind, and nothing planted must give p ≤ .05 in 4 of 40 or fewer. Also reported: 40% in half of the tags.

**Verdict by F.** If F is void, by S.

- **Unreliable:** strangers give p ≤ .05 in more than 10 of 100.
- **Sees:** notices 80 or more. T-1661 then excludes a link of human size for four broad kinds.
- **Blind:** 50 or fewer. It then excludes only what its plants show.
- **Partly:** between.
- If it notices 80 or more but the full rule passes in 50 or fewer, that is a defect of the rule.

## We expect

More silence after kind 3, less after kind 0, by 3 to 6 points. Notices in 30 to 60 of 100. Strangers in 5 or fewer. The full rule passes less often. About four times as many decisions are needed.

## Checks that decide nothing

Silence of 30, 50, 120 s. Wait of 10 s. Pause of 1.0 s. No project managers as listeners. Only samples with 24 to 32 silences. The two word kinds limited to 5 words, to part the word from the length. Samples of 28 dates, then 2,000 to all decisions. A second program that shares no code.

## Limits known now

People are not whales. They see each other and play parts in a set task. Human blocks are dense, whale tags hold short bouts over hours. Runs last up to 20 s and more, codas about one second. A blind test says nothing on whether whales answer.
