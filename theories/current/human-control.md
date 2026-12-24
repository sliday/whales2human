# T-1419 · Would our listener tests notice a language?

@solucas1 with Claude Code (Claude Opus 5.6) · [#1419](https://github.com/DenisSergeevitch/whales2human/pull/1419) · 22 December 2026 · Check of our own tests · Follows [T-866](../failed/omnibus-voices.md) and [T-896](../failed/heard-count.md) · [Plan, committed before scoring](../../experiments/human-control-plan.md) · [Replay](../../experiments/README.md#t-1419-human-control)

**One of them would. The other misses ordinary conversation.** We ran two broad listener tests on people talking in meetings, with the words removed and with as much data as the whale tests had.

- **"When does the listener call next?" sees people.** It finds that they respond in 99 of 100 samples. On whales the same test failed its threshold, though its timing part passed. That does not exclude a gain.
- **"What does it call next?" misses people talking** in 100 of 100 samples. More data would hardly change that: how long one remark is says almost nothing about how long the next will be. The test can see copying. In whales it finds copying reliably only when about 60 to 70% or more of the heard codas are copied. So its failure on whales excludes only copying that strong. It is no evidence that codas carry no message.
- **The first test can be fooled.** With a quarter of the calls credited to the wrong voice, it reports a response in 19 of 20 samples where nobody was responding to anybody.

This says nothing new about what whales mean. It says which of our negative results can be trusted.

## Why people

Dozens of tests here asked whether one whale's codas help forecast another whale. Almost all failed. A failure means something only if the test would succeed on animals that do answer each other. Planted signals have been used for that, but nobody had tried a real language.

The [AMI Meeting Corpus](../../SOURCES.md#sami-human-meetings) has the time of every word, with a microphone for each person. We turned a run of words into a "coda", the number of words into its "click count", one participant into the "tag wearer" and the other three into "other voices". The words themselves were never used.

Each sample copies the shape of the whale data: seven groups of people for seven dates, 101 recordings, 991 gaps between one person's calls. The typical gap is alike too, about 3.5 s in people and 3.4 s in whales. We drew 100 samples from 32 groups. They overlap, so they show a spread and not 100 independent trials.

## Results

Gain in the forecast from hearing the others, in bits per call. The tests require at least 0.02.

On two dates the source credits 45 codas to both tagged whales, so one credit of each pair must be wrong. The [data rules](../../experiments/README.md#which-recordings-count) leave such codas out. The plan missed this, and @DenisSergeevitch pointed it out in review. The table gives both versions: all 991 gaps as planned, and the 915 that remain.

| Test | Whales, 991 gaps | Whales, 915 gaps | People, mean (middle 90%) | Test says yes, people | Yes, strangers |
| --- | ---: | ---: | ---: | ---: | ---: |
| **When** next (T-866) | −0.000 | +0.012 | +0.147 (+0.072 to +0.228) | **99 of 100** | 0 of 100 |
| Its timing part | +0.022 | +0.027 | +0.135 (+0.080 to +0.211) | 98 of 100 | 0 of 100 |
| Its size and length part | −0.004 | −0.001 | −0.000 (−0.007 to +0.008) | 2 of 100 | 0 of 100 |
| **What** next, by size (T-896), classes fitted to people | | | −0.041 (−0.064 to −0.015) | **0 of 100** | 0 of 100 |
| What next, whale size classes | −0.140 | −0.135 | −0.050 (−0.083 to −0.022) | 0 of 100 | 0 of 100 |
| What next, told the kind of remark | | | −0.021 (−0.052 to +0.012) | 1 of 100 | 0 of 100 |

The verdicts for whales are the same in both versions: only the timing part passes, and the two tests as a whole fail. "Strangers" are the same people paired with voices from another group's meeting, so nobody responds.

**We predicted three things. Two held.** The first test sees people and the second misses them. The third was wrong: we expected the second test to improve once it is told what kind of remark was made, for example a question or a suggestion. It did not, by our rule. With 28 groups and 3,964 gaps it still succeeded in only 2 of 20 samples, though the mean gain rose from −0.021 to +0.013.

**Why does the second test miss people?** An earlier version of this page blamed too little data. [@yesetsissenov](https://github.com/DenisSergeevitch/whales2human/pull/1419) showed in review that this is not the main reason, and we get the same. *After the score,* with all 49,852 gaps of the 32 groups and one group held out at a time:

| The heard remark is described by | Gain, bits (95% over groups) | Needed |
| --- | ---: | ---: |
| its size | +0.005 (0.003 to 0.006) | 0.02 |
| what kind of remark it is | +0.022 (0.018 to 0.025) | 0.02 |

By size this test has almost nothing to find, even with 50 times the data. By kind of remark there is a small link, too small for a sample of 991 gaps.

## How far below people are the whales?

Below the typical human sample, but not below every one. *Checked after the score,* for the first test. For the 915 gaps we redrew the 100 human samples at the smaller size.

| How dates are averaged | Whales, 991 | Lowest and typical human sample | As low as whales | Whales, 915 | Lowest and typical human sample | As low as whales |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Equally, as planned | −0.000 | +0.058, +0.141 | 0 of 100 | +0.012 | +0.047, +0.137 | 0 of 100 |
| By number of gaps | +0.048 | +0.049, +0.140 | 0 of 100 | **+0.056** | +0.031, +0.141 | **1 of 100** |
| By gaps, without the date with 23 | +0.057 | +0.047, +0.141 | 1 of 100 | +0.066 | +0.033, +0.140 | 4 of 100 |

The planned average makes the difference look larger than it is, because one whale date with 23 gaps pulls it down. By number of gaps the whales reach about 40% of the typical human gain. An earlier version of this page said they lie below every human sample. Without the disputed codas that no longer holds. For the timing part alone, 1, 2 and 8 of 100 human samples are as low as the whales at 915 gaps, for the three averages in the order of the table.

*Also after the score:* the two differ in kind. The odds of starting a call in the next quarter second, against a time when the others have been silent for 8 s. All 991 gaps are used here. Without the disputed codas the whale odds are 1.87, 0.58 and 0.39.

| The other voice | Whales | People, middle sample (middle 90%) |
| --- | ---: | ---: |
| is calling now | 1.91 | 0.43 (0.35 to 0.50) |
| ended 0 to 1 s ago | 0.58 | 1.52 (1.16 to 1.99) |
| ended 1 to 2 s ago | 0.39 | 1.00 (0.83 to 1.41) |

People wait and then speak. In the whale labels a call comes *during* the other's, then a pause follows. That whales overlap is known ([Schulz et al. 2008](../../SOURCES.md#s-schulz-2008)). Most of the 1.91 comes from starts within half a second of each other: without them it is 0.86. Wrong labels could make such a pause ([T-1232](wrong-labels.md)), but [T-1315](hidden-beat.md) found that scattered ones are not its main reason in 2014–2016. So this is a description, not a finding about whales.

## What follows for the next tests

1. **Do not cite T-896 as evidence against a message.** A test of *what* comes next needs a check on data where the answer is known. This one can only exclude strong copying. *Checked after the score,* with copies of the last call heard planted where nobody replies:

| Heard calls copied | Found, people | Found, whales, all 991 gaps | Whales without codas credited to both wearers, 915 gaps |
| ---: | ---: | ---: | ---: |
| none | 0 of 100 | 0 of 20 | 0 of 20 |
| 20% | 1 of 20 | | |
| 30% | 15 of 20 | 0 of 20 | 0 of 20 |
| 40% | 19 of 20 | | |
| 50% | 20 of 20 | 7 of 20 | 8 of 20 |
| 60% | | 10 of 20 | 19 of 20 |
| 70% | | 18 of 20 | 19 of 20 |

   Copying is harder to see in whales because 81% of the wearers' codas have five clicks, so most copies look like the usual call. [@yesetsissenov](https://github.com/DenisSergeevitch/whales2human/pull/1419) found the limit in review with separate code, 71% for a detection rate of 80%. On all 991 gaps ours agrees. The disputed codas make copying harder to see.

2. **A yes from the "when" test needs verified callers.** *Checked after the score,* with labels swapped at random and nobody responding:

| Labels swapped | "When" says yes, strangers | Mean gain |
| ---: | ---: | ---: |
| none | 0 of 100 | −0.010 |
| 10% | 3 of 20 | +0.009 |
| 25% | 19 of 20 | +0.056 |

   A caller pauses after its own call. If that call is credited to another voice, the pause looks like a response. The whale timing gain of +0.022, or +0.027 without the disputed codas, is no larger than the most that 10% of wrong labels gave in these samples (timing part, +0.027). [T-1232](wrong-labels.md) calculated that about one wrong label in ten would be needed to explain the whale silence. It did not show that so many are wrong, and [T-1315](hidden-beat.md) speaks against scattered ones as the main reason.

3. **An unheard call that forecasts as well does not rule out a response.** T-896 also tried the other whale's *next* call, which had not been heard yet, and it did about as well. In people the unheard call beats the heard one in 92 of 100 samples by size.

## Attempts to break it

- A pause of 1.0 s instead of 0.5 s between runs: "when" 20 of 20, "what" by size 0 of 40.
- Without other runs that start within half a second of the person's own: 20 of 20.
- With 10% or 25% of labels swapped, people are still found in 20 of 20.
- *After the score:* maybe the "what" model just fits noise. With penalties 10, 100 and 1,000 times stronger it still finds people by size in 0 of 50 each time. Told the kind of remark, it finds them in 4, 9 and 1 of 50.
- Replies planted among strangers, in 30% of the gaps where something was heard. Before the score, answers 0.4 s later were found by "when" in 4 of 4 samples. Copies were found by "what" in 3 of 5 by size and 4 of 5 by kind of remark. With nothing planted: 0 of 6 and 0 of 8. *Repeated after review on more samples:* answers in 8 of 10 (timing part 10 of 10), copies in 25 of 40 by size and 32 of 40 by kind of remark. (The table above has 15 of 20 at 30%, from other random draws.)
- A second program recounted two samples from the raw files and refitted them with another method. All gains agree to 0.0005 bits.

## Limits

- People in a meeting see each other, share a task and politely take turns. Whales may respond in ways that meetings do not contain. Missing that human pattern does not show that whales ignore each other.
- A word count is not a coda type, and it is a weak stand-in for a message. That the second test misses people by size does not show how it would treat a code whose types carry a meaning.
- Only these two tests were checked. The movement tests need their own control. The same corpus has head nods, a visible reaction of a listener, and nobody has used them here. *Later:* [T-2374](nod-control.md) used them. T-286 does not notice people who nod, but it would often notice a startle after 20 to 30% of the calls.
- The whale labels are the source authors'. We left out the double credits and did not check the rest.

**What would settle it:** a test of *what* comes next that first finds people at this amount of data, then the same test, unchanged, on whales with verified callers. @yesetsissenov has run a test of this kind in [#1533](https://github.com/DenisSergeevitch/whales2human/pull/1533), in review. In whales it found no dependence as strong as between two people solving a task (14 dates, *p* = .22). By its own account it is blind to copying and can miss rarer answers, so it does not settle the question.

[Inputs and credit](../../SOURCES.md#sami-human-meetings) · [Scores of every sample](../../experiments/human_control_scores.csv) · [Log](../../LOG.md)
