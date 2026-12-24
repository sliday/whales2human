# Does removing a true template create extra errors by enlarging radii?

Exploratory local diagnostic for @alitsvin after paircoverage
(72a347f84). Known results include 25 hidden and two ordinary shape
errors on 67 calls. Calfgeometry (8b72aaa94) removed training days
in naturally incomplete galleries. Pairthird expanded candidate lists.
Here hold the surviving templates fixed and isolate the radius
change after deleting the query name. No tuning or new data.

Replay S01 J five-click 1+1+3 exactly, positive four-digit names,
duration and used gaps positive at four decimals, remove day/gap
copies across the file. Average daily means through 2010 for gap
shares and recorded duration. Test 2014–16 repeat IDs 5981 and
5987, plus one-day 5979 separately. Use the #2333 unique nearest
rule (ties within 1e-12 squared cost, two or more candidates and
strict half-nearest-rival radius). Compare full, true name deleted
with original radii and deleted with recomputed radii.

Record radius changes, distances, coverage and false assignments
by day, name and winning rival. Separate added errors by whether
the forced nearest changed, and compare proximity to removed and
surviving templates. Verify the geometric prediction that an
original-radius error after deletion must already be a full-roster
error unless numerical tie handling intervenes. Keep the deleted
template solely as a diagnostic reference. This cannot calibrate
an operational rejection method. Reproduce with
`python3 -IB experiments/id_pairabsence.py ../inputs`.
