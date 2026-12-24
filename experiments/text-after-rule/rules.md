# Calculation from a written plan

You get two analysis plans, one after the other. For each, write your own program from the text and report the numbers the plan asks for. The aim is to learn whether the text alone determines the result. An honest "the text does not say" is worth more than a tidy number.

## In each packet

- `plan.md`, the plan as it stood before its result.
- `linked/`, other texts the plan links to, as they stood then. Use one only where the plan hands a rule over to it, and say so.
- `tables/`, small tables the plan starts from, if any.
- `sources.md`, the description of the source files.
- `../data/`, the source files themselves. Read them, never change them.

Programs, result pages and pull requests that a text links to are not available to you.

## You may not

Open any folder outside your own work folder and `../data`, a git repository, GitHub, the web, notes, or another reader's work. No downloads. No other agents. A published result exists, and finding it spoils the test. If you come across one by accident, say so.

## Steps, in this order, for each packet

1. Read the plan. Look at column names, ranges and missing values of the source files. Count nothing the plan asks for yet.
2. Write `choices.md`: every point where the text is silent, has two readings, hands a rule to a program you do not have, or cannot be followed literally. For each: the words of the plan, the readings you see, the one you take and why. Take the most natural reading. Mark with **(!)** each point that you expect to move a count or a score. Do this **before** computing any count.
3. Write `calc.py`, one readable file that takes the data folder as its first argument and prints the numbers. It should finish within two minutes. If the plan asks for many thousand random draws, use as many as fit and say how many.
4. Compute the primary result: who qualifies, the exclusions, the main scores, and the checks that the verdict depends on. Skip other side analyses.
5. You may fix crashes and real coding errors. You may not change a reading because a number looks odd or because it misses a count printed in the plan. If you find an error after seeing a number, fix it and record both numbers in `choices.md` under "After the first count".
6. Write `result.json` with `counts`, `scores` (every number by a clear name, scores with at least six digits), `verdict` (the plan's own words), `verdict_reason`, `linked_used` (which linked texts gave a rule you needed, and which rule), `blocked` (null, or why it could not be done) and `saw_published_result` (true or false).

Reply for each packet with the main counts, the main score, the verdict and the two or three choices most likely to move the counts, in under 150 words.
