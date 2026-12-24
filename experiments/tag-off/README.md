# Sixteen tags that came off at depth look like whales on their way up

[Correction in T-1493](../../theories/current/woken.md) · [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) · made after all scores

Sixteen of the 27 tag records of [S06](../../SOURCES.md#s06-depth-and-posture) run on after the tag had left the whale 130 to 610 m deep. The tag then floated up for 7 to 45 minutes at 0.22 to 0.29 m/s with a fixed posture. In the depth alone this passes for a slow ascent. Six of the moments were used before, in [T-298](../../theories/failed/other-count.md). `find.py` finds these six and ten more. Nine of the ten were already used as tags off the whale in [T-1773](../sleeping-heart/offwhale.py), but no list of them was given for others. Only sw15_061c is new. It looks for at least four minutes in a row, below 10 m, in which the posture stands still while the tag rises ([output](results/find.txt)).

For the ten the time is 100 s before the first still minute, since the six of T-298 lie 30 to 100 s before it.

| Tag | Off the whale from, s | Known from | Own calls in S19A after it |
| --- | ---: | --- | ---: |
| sw14_106a | 30,625 | T-298 | **25 of 50** |
| sw14_114b | 23,360 | T-298 | 0 of 28 |
| sw14_119a | 33,440 | T-298 | 0 of 59 |
| sw15_061b | 26,800 | T-298 | 0 of 407 |
| sw15_078a | 35,570 | T-298 | 0 of 70 |
| sw15_085a | 34,230 | T-298 | 0 of 199 |
| sw14_106b | 32,120 | find.py | 0 of 35 |
| sw14_119b | 31,580 | find.py | 0 of 54 |
| sw15_090b | 32,480 | find.py | 0 of 40 |
| sw15_090c | 30,140 | find.py | not in S19A |
| sw15_091a | 31,520 | find.py | 0 of 56 |
| sw15_091b | 29,540 | find.py | 0 of 54 |
| sw15_097a | 23,060 | find.py | 0 of 15 |
| sw15_100b | 33,920 | find.py | 0 of 55 |
| sw16_133a | 22,280 | find.py | 0 of 31 |
| sw15_061c | 21,860 | find.py | not in S19A |

**Nine more, found by @sergey-nechaev in review.** The table [deployments.csv](../behaviour-labels/deployments.csv) of T-1632 already had off times for 25 of the 27 records, and ours agree with it within two minutes. I had not known of it. It adds nine:

| Tag | Off the whale from, s | Where |
| --- | ---: | --- |
| sw14_114a | 27,988 | surface |
| sw15_078c | 36,143 | surface |
| sw15_090a | 36,851 | surface |
| sw15_100a | 20,510, by eye | surface |
| sw16_103a | 22,118 | surface |
| sw16_115a | 16,776 | surface |
| sw16_115b | 2,908 or 3,220 | about 25 m |
| sw16_133b | 16,260 | about 135 m |
| sw16_134a | 13,194 or 13,510 | about 80 m |

`find.py` marked sw16_133b from 16,380 s, but I left it uncut because the record "goes down to 291 m again". That dive is a fault of its pressure sensor ([#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927)). `find.py` cannot see a tag that comes off at the surface. Where two times are given, the second is from the recount of @sergey-nechaev. `replay.py` uses the first, which cuts more. The times at which a recorder got onto its whale are in the same table and are not used here.

So for calls only sw14_106a matters. For depth, posture and quiet moments all of them do.

## Does it change my earlier results?

`replay.py` cuts the sixteen records and the call table at these moments and runs a program unchanged.

| Result | As published | Cut |
| --- | --- | --- |
| Before its own call a whale moves more ([T-1493](../../theories/current/woken.md), second plan) | slow push +4.9, p .20, 57 calls | +6.4, p .099, 55 calls |
| Silent listener ([T-1493](../../theories/current/woken.md)) | +6.3, p .20, 34 starts | +8.0, p .11, 33 starts |
| Depth change before the call of another, surface included ([T-1487](../../theories/current/deaf-surface.md), first plan) | +17.6, p .0001 | +18.1, p .0001 |
| Calls lost at the surface ([T-1487](../../theories/current/deaf-surface.md), second plan) | +40 points, p .0002 | +39 points, p .0002 |
| Rolling onto the back by the left ([T-1838](../../theories/current/left-roll.md)) | 62.3%, 16 of 18, 1,769 rolls | 62.3%, 16 of 18, 1,768 rolls. By dates 13 of 14, as before |
| Beat of resting whales ([T-1773](../../theories/current/sleeping-heart.md)), planned tests | 28 of 28 | the same output, line for line |
| Side and swing of the nose ([#1993](https://github.com/DenisSergeevitch/whales2human/pull/1993), open) | sideways ×1.29, p .0001. Up and down ×0.84, one-sided p .0496 | ×1.28, p .0001. **×0.85, p .056** |
| Turning and speed ([#1990](https://github.com/DenisSergeevitch/whales2human/pull/1990), open) | on the gap −0.43 | −0.43 |
| Clicks of rolled whales ([#1908](https://github.com/DenisSergeevitch/whales2human/pull/1908), open) | gap when rolled −2.70%, p by dates .0067 | −2.74%, p .0068 |

**No main verdict changes.** One side result does: that a whale on its side swings the nose less up and down no longer passes 5% in the first program. In the second program of #1993 nothing changes (p .014), since it never used these stretches. The third row was already explained by the surface on its page.

Fifteen more programs of mine on S06 were run in the same way ([output with the cut](results/cut-more.txt)). Seven give the same output: `asleep/stir`, `covered`, `heart-turn`, `heart-wake`, `sleepers-face`, `sleep-spin` ([#1900](https://github.com/DenisSergeevitch/whales2human/pull/1900)) and `dreams` ([#1817](https://github.com/DenisSergeevitch/whales2human/pull/1817)). Eight move a little and keep their verdicts:

| Program | As published | Cut |
| --- | --- | --- |
| `scan-step/score` ([T-1894](../../theories/current/scan-step.md)) | slope −0.51, p .0020 | −0.51, p .0020 |
| `scan-step/sideways` | −0.99, 19 of 20 tags | −0.99, 19 of 20 |
| `corkscrew` | way up +0.01 turns, p .84 | +0.01, p .84 |
| `pressure-tempo` | slope +0.025, p .60 | −0.002, p .98 |
| `ending-change`, reset | +0.264, p .32 | +0.282, p .29 |
| `cold-head`, after a deep dive | +0.14%, p .66, 5 tags | −0.10%, p .70, 4 tags |
| `which-ear`, calls of others | −0.28 degrees, p .67 | −0.32, p .64 |
| `swim-rhythm`, own calls | 0.661, p .015 | 0.663, p .012 |

**With the nine added** all 26 programs were run again ([output](results/cut-25.txt)). Twenty-two give what they gave with sixteen. Four move in the third digit and keep their verdicts: `corkscrew` on the way up +0.02 turns, p .78, `swim-rhythm` own calls 0.663, p .014, `which-ear` −0.34 degrees, p .62, and the calls lost at the surface +38 points, p .0002.

**One result sits on the limit** (count by @sergey-nechaev, [#2403](https://github.com/DenisSergeevitch/whales2human/pull/2403)). It was not among the 26: the second plan of T-1894, `scan-step/sideways.py --held`. Uncut its slope is −0.57, p .003, and it holds. Cut at the times of T-1632 it is −0.38, p .043, between holding and not. Cut where the tag starts to rise, about a minute later, it is −0.52, p .007, and holds. All of the change comes from 3 of 508 windows on sw14_106b, the whale that carries this result anyway. So a minute more or less matters where few windows decide.

*A first version of this page knew six tags and said that no roll falls after them. With sixteen, one of 1,769 does.*

```sh
python3 -I experiments/tag-off/replay.py PROGRAM.py ARGUMENTS          # with the cut
python3 -I experiments/tag-off/replay.py --uncut PROGRAM.py ARGUMENTS  # for comparison
```

It works for programs that read tags with `scipy.io.loadmat` and S19A with `pandas.read_csv`. A program that reads S19A with `csv` needs its own cut. I have not checked the pages of others.
