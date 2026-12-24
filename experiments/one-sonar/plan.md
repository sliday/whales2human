# Plan · Does a hunting whale fall silent while a companion clicks?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · 22 December 2026 · committed before the score. How the silences of two whales lie against each other had not been computed. The commit is local and was not public at that time.

## Question

A hunting sperm whale clicks once or twice a second and listens for echoes. A companion close by hears those echoes too. **If whales use each other's sonar, one can rest its own while the other clicks. Then both should be silent at once less often than chance gives.** The next move here is to click or to stay silent, and the cue is whether the companion is clicking right now.

| Explanation | Seconds with both silent |
| --- | --- |
| One listens while the other clicks, or each keeps out of the other's way | Fewer than chance |
| Each minds its own hunt | As many as chance |
| Shared events silence both: prey met together, noise, a turn of the dive | More than chance |

## Closest work, shared recordings, and what is new

[T-1229](../../theories/current/companion-stop.md) and [T-1328](../../theories/current/silence-or-schedule.md) ask on the same tags whether a whale *ends its dive* after a companion falls silent. [T-1351](../../theories/current/hunt-together.md) finds that companions hunt in the same *minutes*. [T-1147](../../theories/failed/coda-1147.md) and its kin *forecast* later breaks from earlier ones. **The nearest is [T-1255](../../theories/failed/neighbour-clicks.md).** On untagged whales at Atlantic landers it counted pauses that *start within 10 s after* a neighbour's pause: 418 against 434 by chance, ratio 0.87 to 1.03. It read the run as inconclusive. We share no recording with it. New here are whales tagged together, each heard on its own tag, and the whole time with both silent, not only the starts. **That overlap tells taking turns from sharing events.** All nine near dates were used for other questions, so this is exploratory.

## Data

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), local analysis only. Clocks, dives and the rule for shared clicks are those of T-1229 by @Danikanik, unchanged ([code](../companion-stop/companion_stop.py)). On sw15_091a only times after 6,432 s are used, because its clock skips there.

- **Joint hunting**: both whales inside a dive of ten minutes or more at 200 m or deeper, together for at least ten minutes. 86 stretches, 39 hours, nine dates, 14 pairs of near tags.
- **Silent**: a second inside a gap of 5 s or more between two of the whale's own clicks.
- **Left out**: 10 s on either side of a click that both tags list, since its maker is unsure. 1 to 10% of a date.

**A silence is not always one.** Six of the nine dates list no fast clicks. There a gap may be a feeding buzz. By the rate of gaps on the 2018 tags about half may be. On 2018, 2019 and 2021 the lists hold buzzes, and a gap is a real silence. The reading needs these three to point the same way.

## Score

**Ratio** = seconds with both silent over seconds expected, as the mean over dates of its logarithm, with 60 s added to both. Expected: the second whale's record rolled inside each stretch by 60 to 300 s either way. That keeps each whale's own silences and roughly the phase of the dive, and loses the fine timing. 19,999 draws. Limits are the seen value ± 1.96 standard deviations of the draws.

| Reading | Condition |
| --- | --- |
| **One listens while the other clicks** | ratio low at p ≤ .025, below 1 without any one date, below 1 on the three dates with buzzes |
| **Silent together** | the same on the other side |
| **No turn-taking of 20% or more** | otherwise, if the lower limit is above 0.8 |
| **Undetermined** | anything else |

## Can it succeed?

100 worlds each, one record rolled away first. Then a share of one whale's silences that met one of the companion's is moved to a free place within two minutes.

| Moved | Median ratio | One listens | Silent together | No turn-taking of 20% | Undetermined |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0% | 0.98 | 0% | 2% | 98% | 0% |
| 20% | 0.86 | 86% | 0% | 14% | 0% |
| 40% | 0.72 | 96% | 0% | 0% | 4% |

Where half of the gaps are buzzes, 20% of gaps is about 40% of real silences.

## What could fool it

- **Lost clicks.** If a companion's loud clicks hide the whale's own, the list shows a false silence exactly while the companion clicks. That would imitate taking turns. A wearer's own clicks are far louder on its tag, and such gaps would be short. If the ratio is low, gaps of 10 s or more are scored apart.
- **Leaked clicks.** A companion's click that slipped into the list fills a real silence and pushes the ratio up. The rule for shared clicks needs five in a row and misses single ones.
- **Sonar.** sw19_241a/b were in a naval sonar experiment. It is one of the nine dates and has the same weight as the others.
- **Distance is unknown** and changes within a dive. Pairs 5 to 54 km apart are reported as a control. They have one and twelve stretches.

## Order of work

Plan and scorer are committed, then `--score` runs once. A second agent recounts from this plan without the code. Every result is reported.
