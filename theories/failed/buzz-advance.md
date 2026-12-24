# T01 · Did feeding clicks predict an earlier burst on the other tag?

**Retire the five-point adjustment.** It made the forecast worse in three
of four separate Norwegian encounters. The only improvement came on
the smallest pair. This tests timing within two minutes, extending
[#1230](../current/buzz-history.md) and [#339](buzz-copy.md).

@AlexandrYZ with OpenAI Codex · [#1746](https://github.com/DenisSergeevitch/whales2human/pull/1746)
· [Plan before scoring](../../experiments/buzz-advance-plan.md)
· [Parent](../current/dive-intention.md)

At a minute boundary on B, score +1 for a marked feeding buzz start
only in the next minute, −1 only in the minute after that, zero for
both or neither. A shared hunting patch might raise activity throughout.
A short-lived response could instead favor the first minute.
We added 0.05 to a forecast based on both whales' prior feeding flags
and depths when A's last complete minute had a marked start. The stale
control used A's preceding minute instead. No future flags enter forecasts.
Eligibility uses retrospective coverage, including future outcomes.

## Four held-out encounters

[Wensveen et al. (2025) and the 3S crews, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
assigned separate tag wearers and annotated their feeding clicks from
sound and spectrograms independently of our timing test. For each row,
fit on the other three pairs only. Both directions, overnight recordings
and all overlapping windows stay together. These 2019 encounters are
independent of [our Dominica test](third-pull.md). The Norwegian records
have prior analyses and individual independence across dates is uncertain.
This is exploratory. No external tags or partial dates entered.

Mean squared error, lower is better. Counts in each triple give
second only / tied / first only on B.

| Pair | Windows | A unmarked | A marked | B history | Both histories | + current | + stale |
|---|---:|---|---|---:|---:|---:|---:|
| Aug 29–30 241a/b |1962|146/1135/145|75/387/74|.2238342|.2241150|.2246434|.2239353|
| Sep 1–3 244a/245a |587|58/351/59|12/98/9|.2351611|.2364888|.2373798|.2384471|
| Sep 12–13 255b/c |938|54/517/53|19/275/20|.1554030|.1556784|.1564768|.1569134|
| Sep 16–17 259a/b |475|30/222/19|35/124/45|.2721526|.2717760|.2712178|.2723403|
| Equal pair mean |3962|||.2216377|.2220145|.2224295|.2229090|
| Without 241, no refit |2000|||.2209056|.2213144|.2216915|.2225669|

The change in error versus both histories ranged from −.0005582
to +.0008910 across just four groups. Overlapping windows cannot supply
thousands of independent trials. At B = 241b, Unix second 1567096816.2,
the cue pushed +.083 to +.133, yet only the second minute was marked.
The scorer prints the largest extra loss per encounter.

Of 8,774 B boundaries, 3,438 lacked the required grid overlap or history
length, 1,343 failed earlier coverage or measurement checks, and 31 lost
follow-up (11 marked A, 20 unmarked). In 1,173 marked versus 2,789
unmarked windows the pooled target means were +.0060 versus −.0043.
The earlier B contrast was already +.0153 versus −.0086. Its second
minute can overlap A's cue minute, so this is a diagnostic of earlier
imbalance, not a clean pre-arrival control.

Both one-second clock shifts left counts and scores unchanged. The first
run used the last complete grid slot, requiring 60 ≤ t−s < 120 seconds.
The plan's “latest A start” can also carry the final available row after
A's grid ends. Checking this ambiguity after scoring added 74 marked
241 windows and gave .2232736 versus .2228553 for shared history on
4,036 windows, still worse on three pairs. No other variants.

The baseline mask can include post-exposure periods. No marked start
does not establish silence. Only [241](norway-pair-separation.md) has
strong sustained proximity evidence. These minute summaries cannot
verify attachment throughout, direct paths, echoes, masking, competing
peaks, clock drift, filtering or travel time. We cannot order reception
and movement or infer hearing. A decisive next test needs fresh nearby
pairs with verified arrivals, individual start times and prey measurements.

## Replay

Python 3.12.13. No manual steps after download. The article is CC BY 4.0.
The dataset has no separate license identified. Link only.

```sh
d=$(mktemp -d)
python3.12 -m venv "$d/env"
"$d/env/bin/pip" install rdata==1.1.0 numpy==2.5.5 pandas==3.1.2 xarray==2026.12.0
curl -fsSL https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata > "$d/source.Rdata"
"$d/env/bin/python" -I experiments/buzz_advance.py "$d/source.Rdata"
"$d/env/bin/python" -I experiments/buzz_advance.py "$d/source.Rdata" --carry
```

The script verifies the ledger SHA-256. A separate timestamp dictionary
join checks all six cell counts per pair against the row arithmetic,
sharing the parsed tag arrays. Both counts agreed under both readings.
