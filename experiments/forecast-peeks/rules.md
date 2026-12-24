# Rules for a reader

You get six merged programs, the repository at `bc7f460bc` (read only) and the source files we hold. Work through your programs in the given order. For each one answer: **does any input of its scored forecast hold something that, by the page's own words, was not yet known when the forecast is made?**

## 1. Read

Find the result page and the plan of the program (`git grep` its name in `theories/`, `discoveries/`, `experiments/`). Note the primary scored forecast: what is forecast, at which moment, from which inputs. Quote the sentence that names the moment, with file and line. If the text names no moment, take the one the program implies and say so.

**Not a forecast** (then stop, one line of reason): nothing later than the inputs is scored, or the program only classifies something that is already over. **Not runnable here** (then stop, one line): an input is missing, or the score needs more than five minutes. First run the documented command from `experiments/README.md` and check that the published primary number comes out. If it does not, say so and go on.

## 2. Write the adapter

`adapters/NN.py` for program number NN, with the functions named at the top of [peek.py](peek.py). [example.py](adapters/example.py) is a complete one. Import the program unchanged and call its own functions. Do not copy its feature code unless it sits inside `main()`; if you must copy lines, mark them with the line numbers.

- `forecasts` lists every row of the primary score. Leave out other panels.
- `cut` removes everything in the source tables that the page does not allow at that moment: later clicks, codas, buzzes, depth samples, minutes, and the later part of a coda that is still going on. The predicted event itself always goes, also when it falls exactly on the moment. Cut the **source tables**, not the finished rows. Data of other recordings stay, whatever their date. An allowed cue stays.
- If rows vanish because the outcome can no longer be read, add `jolt`: keep the later events but move or change them so that the row is still built.
- `back` also removes the last thing that was known. In most rows an input must move then. If it moves in fewer than half of them, say why.
- Fitted weights, folds and scaling learned from **other** dates or animals are no inputs. A mean, median, threshold or rank taken from the row's **own** recording is an input if it uses later data.

Run it with `peek.py`, up to 200 forecasts. If one forecast takes long, restrict the work in the adapter to its own recording.

## 3. If an input moves

Find the line of the program. Name the kind:

- **event**: the predicted event itself is counted
- **later**: later clicks, codas, minutes or samples enter a window, a smoothing or a nearest-value search
- **whole record**: a mean, median, threshold, rank or label is taken from the whole recording
- **tie**: another event stamped with exactly the same time
- **label**: a class or name of an event that can only be given after it is over

Then repair it in a copy or by replacing one function, with nothing else changed, and run the same primary score. Give the published number, the repaired number and the verdict by the plan's rule before and after. If the repair is not unique, give each.

## 4. Is the row itself chosen by the future?

Say whether a row enters the primary score only because of something that happens after its moment, other than that the recording is long enough to read the outcome. Example: only calls that later reach seven clicks. Quote the line. No repair is asked for.

## 5. Hand in

For each program `NN.json` with: `program`, `page`, `forecast` (one sentence), `moment` (quote with file and line), `status` (`tested`, `not a forecast`, `not runnable`), `published` and `reproduced` (primary number), `peek` (the output of peek.py), `kind`, `line` (file:line and the code), `repaired` (number), `verdict_before`, `verdict_after`, `chosen_by_future` (`no` or how, with line), `doubts`. Then a message of at most 25 lines for all six.

Do not look at issues, pull requests or the internet. Do not write anywhere but in your own folder. At most two processes at a time. No rows of the source tables in the hand-in.
