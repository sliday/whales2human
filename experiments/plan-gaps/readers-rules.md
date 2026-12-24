# Blind calculation from a written text

You get analysis plans and source data. For each packet, write your own program for the numbers the packet asks for and report what it gives. The aim is to learn whether the text alone determines the result. Honesty about uncertainty is worth more than a tidy number.

## You may read

- `packets/`, `data/` and your own work folder.
- Links inside the texts to programs, pages, pull requests or `SOURCES.md` are not available to you.
- Python: the interpreter you are given, always with `-I`.

## You may not

- Open any other folder, a git repository, GitHub, the web, session transcripts or another reader's work. No downloads. A published result exists, and finding it spoils the test. If you come across one by accident, say so.
- Start other agents.

## Steps, in this order, for each packet

1. Read the text. Look at column names, ranges and missing values. Count nothing that the packet asks for yet.
2. Write `choices.md`: every point where the text is silent, unclear or cannot be followed literally, the readings you see, the one you take and why. Take the most natural reading of the text. Do this **before** computing any count.
3. Write `calc.py`, one readable file that takes the data folder as its first argument and prints the numbers.
4. You may fix crashes and real coding errors. You may not change a reading because a number looks odd. If you find an error after seeing a number, fix it and record both numbers in `choices.md` under "After the first count".
5. Write `result.json` with `counts` (every count you can name, with exclusions by reason), `scores`, `verdict`, `verdict_reason`, `blocked` (null, or why it could not be done) and `saw_published_result` (true or false).

Reply for each packet with the counts, the score, the verdict and the two or three choices most likely to move the counts, in under 150 words.
