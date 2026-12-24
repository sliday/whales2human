# Plan · Does a sperm whale end a hunt by the time or by the number of its clicks?

Frozen before the length of any hunt was set beside its click gap. Owner @boris-timofeenko.

**Why.** A sperm whale clicks some 4,000 times in a hunt. Each click uses air that must be sent back through the nose, and gives one look at the water. If the hunt ended after a set number of looks, a whale that clicks more slowly would hunt longer in proportion. If it ends when the oxygen or the clock runs out, the pace of the clicks would not matter. The two make opposite predictions.

**Data:** click times and depths of 150 tags in several seas, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), used for other questions here. *Seen while the program was written:* the spread of hunts within a tag, 16% in time and 33% in the number of clicks. That already leans toward time, so this is not a blind question.

- **Hunt:** clicking without a silence of 5 minutes, more than 600 clicks, below 200 m. The first and last hunt of a record are left out. Tags with 4 hunts or more.
- **Gap:** median of the gaps from 0.25 to 4 s in the hunt.
- **Taken out within each tag:** greatest depth and the place of the hunt in the record.

**Measure:** slope of the logarithm of the length of the hunt on the logarithm of the gap, within tags, all tags together. **0 means that the hunt ends by time, 1 that it ends by count.** The interval comes from drawing whole dates.

- **By time:** the interval holds 0 and not 0.5. **By count:** it holds 1 and not 0.5. **Neither:** anything else, and the slope is the answer.

**Power** (`results/planted.txt`): the interval is 0.2 wide. It tells 0 from 1 always, and 0.5 from both. With a true 0 it leaves out 0 in 8% of cases, a little too often.

**Beside:** each sea by itself. **Rival:** a deep, slow hunt differs in more than its pace. Depth is taken out, what the whale eats is not known.

**Check:** a second program on pairs of hunts in a row, of like depth.
