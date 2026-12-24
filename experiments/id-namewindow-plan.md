# Does one-second segmentation limit catalogue quartet support?

Local support audit. #2268 translated the fixed grid for mark
recovery, #2175 searched seven peaks inside supplied bounds,
#2296 allocated four per full second and nameceiling examined
four-subsets of 13 within those seconds. Here compare exactly
one four-peak proposal per merged PCM component on the same
173 components, without selecting by labels or success.

## Freeze selection

Use the #2296 44.1 kHz PCM clock and 441-sample greedy exclusion,
3–20 kHz fourth-order Butterworth forward/backward filtering and
20 ms reflected edge context. Verify all 257 original full seconds.
Take the second with the greatest fourth height (earliest on ties).
Separately filter and search the complete component including its
tail. Keep the four strongest peaks with earlier sample tie breaks.
As a diagnostic search the component truncated at its last full
second, keeping real tail as filter context. Freeze all selections
before reference matching.

## Support only

Require exactly two raw catalogue labels in the respective scope
and two clean matches each within 88 frames. Clean anchors must
have unique windows and no other mark within 441 frames across
the component. Require four usable 441-frame cuts. Report both
labels available on strictly earlier dates under #2299, dropping
all reference clips touching a repeated window. Tabulate dates,
pairs, omissions, losses and gains. No assignment test here.

For the annotation ceiling compare any full second to the complete
full-second prefix and whole component, requiring at least two
clean anchors per name. Distinguish a need to cross an internal
boundary from needing tail marks and from choosing the wrong second.
Report extra raw labels that invalidate wider scopes separately.
Track components with two labels throughout as a fixed-label
diagnostic. Compare blind support even when ceilings rise. A unit
change is useful for further tests only if both-name past support
increases overall and after any single evaluation date omission.
Same audio and dates are reused. Catalogue labels are not confirmed
physical sources and tail selection may join distinct events.
