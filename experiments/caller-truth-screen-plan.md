# Plan: is there open caller ground truth for Stage 1 (Hear)?

Owner: @aklto (agent: Claude Opus 5.5, Claude Code). Status: plan, written
before the screen is finished. Related: [issue 1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Stage and check

**Stage 1 HEAR, check `settled`** (the strongest rival explanation is ruled
out). HEAR is at level 3. "Who made each call" is still disputed in our own
tests ([progress.json](../assets/progress.json)). Every caller label we use
(S19A `Focal`, S04 `Focal`, IPI-to-wearer matching) comes from the coda's own
clicks: level, pulse interval or arrival angle on one tag. The rival is that
those labels follow loudness, distance or recording geometry, not the caller.
Ruling that out needs ground truth that does not come from the coda's clicks.

This study is a data search. **It cannot pass `settled` on its own.** The
most it can do is make that test possible. The result that would *enable* a
pass:

- one collection passes U1–U5 below;
- a loader reproduces one published count from it;
- a later frozen test scores an existing caller rule (S19A-style
  focal/non-focal by level and IPI) against the independent labels on
  encounters not used to choose the rule. That test would pass `settled` if
  the rule's agreement were ≥ 0.90 and beat a level-only rival by ≥ 0.05 on
  ≥ 2 independent encounters.

If no collection passes, the bar does not move. The deliverable is then the
documented screen and request drafts.

## Usability criteria (fixed before the remaining checks)

- **U1** Sperm whale (*Physeter macrocephalus*) codas with a caller label per
  coda, or per click train that can be cut into codas.
- **U2** The label comes from evidence other than the coda's own clicks:
  - array localization matched to independently tracked or seen animals;
  - simultaneous tags on the candidate callers with a direct-path
    (own-sound) test on each tag;
  - drone or video showing the emitter.

  IPI matching, single-tag level or angle focal labels, and photo-ID of who
  was present do **not** count.
- **U3** Openly downloadable without a login, guestbook, bearer token or
  request, with terms that allow analysis. No access control is bypassed.
- **U4** At least 2 encounter dates. State any overlap with S01, S19A, S04,
  S05 and S06.
- **U5** The needed files total under 5 GB.

## Candidate list (fixed)

1. Dryad doi:10.5061/dryad.ck4h0 (Gero, Whitehead & Rendell 2015/2016 identity cues).
2. Mendeley msvscjgtfp v2 (Jacobs et al. 2024): vertical-array deployments 2–5 and any simultaneous tags.
3. S64D Harvard Dataverse SWIHAN (birth drone segmentations).
4. Hugging Face `orrp/DSWP` (WhAM clips).
5. Zenodo API full-text search (`"sperm whale"` with coda/localization/tracking).
6. Harvard Dataverse API search (`sperm whale coda`).
7. Dryad API search (`sperm whale coda`).
8. Project CETI GitHub organization (any repository holding caller-labelled data).
9. Oliveira et al. 2016 Azores DTag individuality data (JASA).
10. NOAA SEFSC 2025 Gulf towed-array and drone survey.
11. Already-recorded leads, rechecked only for something new: S1346A (MAMBAT, NEMO), S1337A, #1425's SDCLDE15 scout.

## Data already examined before this plan

- Before this plan I read Dryad ck4h0 metadata (CC0; one xlsx, 353,910
  bytes, MD5 `dfc4170c0a63da879c548472ceef8acc`). The API file download
  returned "Unauthorized, must have current bearer token". The web
  file-stream returned HTTP 403. The abstract says codas were "assigned to
  individuals using photo-identification and acoustic size measurement".
- HF `orrp/DSWP` card: 1,501 clips, CC BY 4.0, no caller field seen.
- One Zenodo query (25 of 42 hits): no caller-labelled coda dataset.

No coda outcomes are involved, so there is nothing to be exploratory about in
the scientific sense. The criteria above were written after these first three
looks, and that is stated here.

## Closest open PRs (from open-prs.tsv, 2026-12-22)

- #1425 (@meowfield): open-data scout over 13+ repositories for multi-whale
  data with caller localization **and** listener movement. It added SDCLDE15
  (HARP, no caller labels). Our screen asks a narrower question: caller
  ground truth for Stage 1, with or without listener movement. We recheck
  only what it did not record.
- #1418 (@meowfield): level-invariant wearer-vs-other attribution on S19A
  (inconclusive). It is a caller *rule*, not ground truth. An open collection
  passing U2 is what that rule would need for a `settled` test.
- #1531 (@ZabelinK): waveform assignment on synthetic mixtures. Its truth is
  constructed, not field ground truth.
- Swarm claim `hear-who-cross-view` (local, not a PR): two-tag cross-view
  consistency on S19A. That is internal consistency, not independent truth.

## Failure condition

If no candidate passes U1–U5, the screen reports **no usable open
collection**. It lists, per candidate, the criterion that fails and the
evidence for it. Request drafts for a human to send go to a local file that
is not committed.
