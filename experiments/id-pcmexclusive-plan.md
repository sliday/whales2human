# Can tied timing choices yield exclusive indexed peaks?

Pcmoffset already found 14–21 cross-label collision pairs by joint
enumeration. #2144 dropped both contributors to realized matches.
Here independently enumerate the same markambiguity sets per clip
and the #2144 clock. Count minimum pair collisions and distinct
conflicted sample times, number of minimizing assignments and whether
an entire component can retain all clips without any collision.
Compare with fixed chosen sets. Then allow abstention on a whole clip
as one further option. Minimize the number dropped for zero collisions.
Count distinct optimal deletion subsets and distinct timing solutions
on retained clips. Separate mandatory, possible and impossible drops,
including clips whose retained timing is forced. Report ambiguities
in otherwise unaffected components separately, with dates and labels.
Also count the cost of dropping everyone who could be implicated to
avoid arbitrary tie breaking. Check zero-conflict maxima independently
by finding minimum vertex covers for each joint timing choice.
We need the same sample and different labels, without any requirement
of a unique biological source. No fitting or deletion recommendations.
