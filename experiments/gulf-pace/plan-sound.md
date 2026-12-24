# Plan: do ships or air guns set the pace that whales of one hour share in the Gulf of Mexico?

Committed on 2026-12-24, 06:02 UTC. By then the low-frequency sound had been compared with the pace only for the first files of 2018. The files of the test were still being read, and no reading of their sound had been made. Their paces were used for the plans before this one. Owner @abarsegov, with a Claude Code agent.

**Why.** Whales heard at once there have a similar pace, it lasts for about an hour, and whales that have fallen silent foretell it as well. So something of the hour sets it, and it is not the clock ([plan](plan-day.md)). All whales near the array hear the same ships, and the same air guns of seismic surveys, which the [deployment report](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon/ancillary/GOM_PAM_2018_MP_SHRU_Rev_Final_Report_13Dec2019.pdf) mentions. If that sound sets the pace, one whale foretells another with neither listening.

**Measure.** Power in six bands between 20 and 1,800 Hz on the hydrophone at 200 m, every 0.1 s ([noise.py](noise.py)). For each five minutes the middle level of each band, how regularly pulses return after 6 to 30 s, and how high they stand. Each whale gets the mean over the time it was followed. Four levels and the two pulse readings foretell its pace, with weights from all other days. [sound.py](sound.py) does the rest.

**First files, seen** ([output](sound-development.txt)): 355 whales. The sound takes 1.3% off the squared error. Whales heard at once are alike by +0.40 before and +0.38 after it is taken out. While pulses return regularly, the interval between clicks is 10% shorter (1 to 12), 84 whales on 8 days, most of them in one spell in September.

**Tests** on the other hours: Canyon 2018 (rest), Canyon and Slope 2019 to 2020.

1. **Not the sound.** How much of the likeness of whales heard at once (+0.52 there) goes when the sound is taken out. "Not the sound" if the 95% interval of the loss lies below half of the likeness. "The sound" if it lies above half. Otherwise not decided. We expect "not the sound".
2. **Air guns.** With regular pulses (reading above 0.3) the interval between clicks is shorter than for whales without, at the same array within 7.5 days. Held if the 95% interval lies below 0 and the whales with pulses come from three spells or more that are a week apart. With fewer spells there is no verdict. We do not know what to expect.

Intervals from 4,000 draws of whole days.

**Would we notice?** Paces moved to other days, with a pace set by the sound mixed in ([output](power-sound.txt)): if the sound sets half of the spread, test 1 says "not the sound" in 1% of draws, if a quarter in 21%. But it also hardly ever says "the sound", so it can clear the sound and not convict it.

**What it cannot show.** Sound at the whale: we hear it at the array. Sound below 20 Hz, sonar and echosounders. An air-gun survey lasts for weeks, so in test 2 the group, the season or the food may differ as well.
