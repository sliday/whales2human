# Method, in words. Write your own program from this page.

Question: does a whole exchange of sperm whale codas tell what the tagged whale is doing: going down, coming up or staying shallow?

## Inputs (folder in/)
- codas.csv: one row per coda. `Tag` (sw061b...), `TsTo` start in seconds of the tag's record, `Duration` s, `nClicks`, `decision_tree_coda_type` (kind), `Focal` (1 = made by the tagged whale, 0 or empty = another whale).
- situations.csv: what the tagged whale did in each 10 s window, from movement only. Made before anything here was scored.
- deployments.csv: `tag` as sw15_061b (same tag as sw061b), seconds on and off the whale.
- movement/: Matlab files with depth `p` (m) and rate `fs` (Hz), one per tag (sw15_061bprh10.mat). Second s is sample s * fs.

## Encounters
Open: 061; 078; 090+091; 103; 106; 115; 133+134. Held out: 085; 097+100; 119; 114. The number is the three digits of the tag. Leave out sw133b (its wearer is never named).

## Exchanges
Sort all codas of a tag by start, whoever made them. A new exchange begins when a coda starts 30 s or more after the start of the one before. Keep exchanges of three codas or more
whose first coda starts at least 20 s after `on_whale_s` and whose last starts at least 60 s before `off_whale_s`.

Situation of an exchange: the most frequent class over the windows from the one that holds the first start to the one that holds the last start.
Classes: DOWN = sinking_shallow, deep_descent. UP = rising_shallow, deep_ascent. SHALLOW = stay. Everything else (rest, deep_bottom, none) is one class "other"; an exchange that is mostly "other" is dropped.

One tag a day: of the tags with the same three digits keep the one with most kept exchanges (a tie goes to the later letter).

## Thirteen signs of an exchange of m codas with starts s, durations d, clicks n, kinds k
1 ln(m). 2 ln(60 (m-1) / (last start - first start)), the span at least 1 s. 3 ln(median time between starts + 0.2). 4 share of the codas after the first that start before the latest end so far.
5 mean ln(d), d at least 0.05 s. 6 mean ln(n). 7 mean pace, pace = ln(d / (n-1)), n-1 at least 1. 8 standard deviation of pace (divide by m).
9 share of kind 1+1+3. 10 share of kinds that begin with 5R. 11 the same with 4R. 12 share with 7 clicks or more. 13 number of kinds / sqrt(m).

Scaling: inside each encounter subtract the mean and divide by (standard deviation in the encounter + 0.15 x standard deviation over all exchanges of that set, open or held out).

## Rule
From training exchanges: the mean of the signs in each class, multiplied by n/(n+3) with n its number of exchanges. Covariance S of the signs around these three means (divide by the number of exchanges).
Shrink it half way to a multiple of the identity: 0.5 S + 0.5 I trace(S)/13. The weight of a class is S^-1 times its mean. The value of an exchange for a class is the product with its signs. No constant.

## Score
For two exchanges of the SAME encounter in classes a and b: right if value(a) - value(b) is larger for the one in class a, half right if equal. For each encounter and each of the three pairs of classes take the share of right
pairs. Average these shares with weight na nb / (na + nb).
- Open: the rule for an encounter is trained on the other open encounters.
- Held out: one rule trained on all open exchanges.

Chance: inside each tag rotate the list of situations against the exchanges by a random number of places, all tags at once, and score again (with training again in the open set). At least 2,000 times. One-sided p.

## Also report, as descriptions
A. The score with all 5R codas taken out of the exchanges (three codas must remain, sign 10 left out), and with only codas of other whales.
B. The mean duration of codas of the kind 1+1+3 in DOWN, UP and SHALLOW exchanges, encounter by encounter, and whether it differs. All 11 encounters.
C. Everything once more with situations of your own that use depth alone, for example the mean vertical speed over an exchange. Say how you defined them before you score.
