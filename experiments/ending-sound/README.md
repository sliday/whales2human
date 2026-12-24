# T-2698 · The sound of 16 endings that W01 forecasts

[Result](../../theories/current/ending-sound.md) · [Program](ending_sound.py) · [Output](results/endings.txt)

## Rules

- **Calls.** All forecasts of [W01](../../discoveries/closing.md) among the clips 1204 to 1422 of [S07](../../SOURCES.md#s07-wham-clips). [#748](../../theories/current/caller-audio.md) joins these clips, without 1390, to rows 2 to 219 of [S19A](../../SOURCES.md#s19a-retagged-deployment), the header is row 1. The 16 calls have the same row numbers in [S01](../../SOURCES.md#s01-dominica-dialogues), and each clip is one second longer than the sum of the gaps in its S01 row, to one sample. S19A marks 14 of them as calls of the whale with the tag.
- **Calls without a forecast.** The two others in these clips that pass the opening rule of W01, S01 rows 56 and 155.
- **Sound.** Both microphones, 4 to 30 kHz, zero phase, with the gain of a fourth-order Butterworth filter at both ends, applied once.
- **A click** is the sound from 0.6 ms before to 0.9 ms after its loudest point. That is the largest sum of squares of both microphones within 1 ms of the mark.
- **Likeness** of two pieces: their product summed over time and both microphones, divided by the root of the product of their energies. A moment has the likeness of the clicks of the call it is most like. For a mark we take the best moment within 1 ms.
- **A click of the caller** has a likeness of 0.80 or more and an energy less than 20 dB below the median click of the call. A mark meets one if there is one within 1 ms.
- **The long gap** is the first of 100 ms or more from click nine on.
- **Unmarked clicks** are searched from the first mark to 3 ms before the end of the clip, leaving out 12 ms on both sides of every mark of the call.
- **Marks of other whales** are those of rows with another `Whale` in the same recording.
- **Copies.** The last marked click with the 12 ms after it is added to the sound, one copy at a time, and left out of the comparison. After the last mark there are 120 even steps, from 12.5 ms after it to 17 ms before the end of the clip. Between the marks there is one every 2 ms, at least 12.6 ms from a mark. A copy is found if there is a click of the caller within 0.33 ms.
- **Moved marks.** All marks of a call are moved by 25 or 50 ms either way, or its gaps are put in reverse order, with the first and the last mark in place.
- **Delay.** The shift of the second microphone, up to 8 samples, that fits a click best, with a parabola through the best three values.

Nothing was planned in public before. The 0.80, the 20 dB and the 12 ms were set after the marked clicks had been looked at, and they fit these clips. Any limit from 0.76 to 0.86 finds the same two unmarked clicks. On other recordings they have to be set anew: in clip 1399, S01 row 212, another whale reaches 0.85.

## Replay

Python 3.10 or newer with NumPy, about 20 seconds. Keep the inputs outside the checkout. The 20 clips are 20 MB.

```sh
H=https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be
mkdir -p "$D/S01" "$D/S07"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
for i in 1204 1205 1219 $(seq 1223 1230) 1257 1258 $(seq 1305 1308) 1335 1357 1399; do
  curl -fLsS "$H/$i.wav" -o "$D/S07/$i.wav"
  grep "S07/$i.wav" experiments/lead-runs/clips.sha256
done > "$D/clips.sha256"
grep "S01/sperm-whale-dialogues.csv" experiments/inputs.sha256 >> "$D/clips.sha256"
(cd "$D" && shasum -a 256 -c clips.sha256)

python3 -I experiments/ending-sound/ending_sound.py "$D/S01/sperm-whale-dialogues.csv" "$D/S07"
```

Expected output: [endings.txt](results/endings.txt).
