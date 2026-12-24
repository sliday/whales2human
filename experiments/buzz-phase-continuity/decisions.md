# Implementation notes

## Before archive scoring, 2026-12-24

The plan's two-gap echo periods use pair positions 0–1, 2–3, and so on within each half. Short parity uses the window-wide gap index. Phase ties contribute zero; the upper flip tail includes equality within 1e-12 to protect floating-point ties. For the echo contrast, bootstrap proportional error minus fixed-delay error. Apply the day and year floors to that subset before reporting weighted errors. Amplitude eligibility uses the tag's unclipped finite `ppeak` values for its median, independent of its SEL90 availability. Plant mark indices count from zero. The score script also accepts `--calibration-only` so that data-independent checks can run before opening either archive.
