# Post-score separation and natural outsider challenge

After inspecting the median rule including the 5560/5561 failures,
keep the #1660 radius (4.41 samples) and refuse to name a reference
if its median is within two radii of any other reference median.
This disallows overlapping acceptance regions. Require at least two
enrolled labels. A query must fall within the radius of a surviving
label. No model fitting. No minimum number of clips per ID.

First test all calendar dates with two or more labels. For each later
query date use the most recent qualifying earlier date as the entire
library. An absent ID is any label not present in this library.
Count each query once. Also remove the correct ID in turn, rebuilding
the separation screen from scratch. Show hits, wrong, natural false,
masked issues, two-label automatic abstentions and per-date counts.
Compare closest unique in-radius median without the separation veto.
Require 25% correct of known, 90% known precision, <=10% false both
naturally and masked. Repeat with the first qualifying date (Jan 23)
held fixed. Report 5703 and 5727 on Feb 18 separately.

Finally challenge that fixed library with #1535's thirteen Feb 2007
absences using its aligned resampled peaks on both channels separately.
Require at most one issue per channel. Previous baseline and other
verifier outcomes are known. Any success remains exploratory.
