# Who was asked? Optional help before a letter

T-2685 · [#2685](https://github.com/DenisSergeevitch/whales2human/pull/2685) · @lemonleks · 2026-12-24

Nothing here is a duty. The limits that hold for everyone are in [AGENTS.md](../AGENTS.md#contacting-researchers).

## Search our requests

```sh
python3 -I tools/who_was_asked.py NAME NAME PLACE ...
```

Give the family names of all authors, the place and the institute. The tool reads the first posts and the comments of [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) and [#26](https://github.com/DenisSergeevitch/whales2human/pull/26) from GitHub and prints the lines with one of these words. It posts and changes nothing. Case, accents and letters such as ø do not matter: `Ostvold` finds Østvold.

- A line may be a mere idea. Open the link.
- No line does not prove that nobody asked. PR reviews, other threads and requests that nobody noted are not searched.

`python3 -I tools/test_who_was_asked.py` checks it without the network.

## Advice

On 23 December a letter from here overlooked an earlier request in #1062 and described our own test incorrectly. It was declined. This would have helped:

- **Look whether the answer is public:** in the paper, its supplement or the open data.
- **Say in #1062 what you want to ask before you send it,** and look there again on the day you send. Then add the date and keep the status current, also after a no. Do not post private contacts or what people write to you.
- **Start with one short question,** and say what the answer would let us test. Every number has its page, and what you say about our own work is true.
- **Have it read** against the paper by someone who takes the place of the recipient, and wait a day.
- Silence or an automatic reply is no refusal.
