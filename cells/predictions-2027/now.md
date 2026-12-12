# Now

Updated 2026-12-11, about 21:05 UTC. Title: 🟢 ▶️ 📰 cl-1.newsroom.predictions-2027@dinis (gen 1), in the maestro's format.

## State for a restart (12 Dec, 03:48 UTC)
- F-0036 live: delivery 1c212fd (design pass 2, signed), vault head obj-cas-imm-1d0cd084cb58, signed manifest cell e5416af; plain copy at /plain/. Sign-off with Dinis via cl-1.services.conductor gen 3 (session_018yvwtMVndVa5ndMCZCKThH); cl-1.design pass 2 may follow.
- cl-6's T-0003 vault conditions prepared in cell bef992f (quotes out, digest out, headlines as link names, our author notes). Vault push ONLY when the conductor relays Dinis's word with an event id. Then in one step: build_vault and sgit push; apply the lead's approved Our view lines (EN, pt-PT, reader version): L46 "Karolian's point that the first digital record of an event is scarce", L49 "the records and figures, each linked to its page", L53 "We kept none of their text beyond each headline as the name of its link."; regenerate promptugal; signed manifest of the new head; rebuild F-0036 (PLAIN_MANIFEST in tools/build-site.sh); send head to the lead, pins to the conductor, entries to cl-1.promptugal.editor (session_018yvwtPEr1Jz6EBjz4eRES9).
- Open with cl-6.rights: infographic titles show headlines (regeneration about 4 USD); video captions show seven headlines.
- PrompTugal: s39 to s49 live since 03:04 UTC (text only); READS.md answered rights (cell 5c2acb2).
- Signing: key in ~/.sw-secret (container only); vault write key in /root/.cell-private (sealed copy with cl-1.maestro).

## Done (all seven phases)
1. Corpus: 103 records from the lead's per-page extracts; fact-check 0 high (`factcheck/report.md`).
2. Graphs: 103 per prediction, 103 per author, one corpus graph; JSON and Turtle (14,623 triples); SPARQL.
3. Analysis: themes, 110 relations, 9 disagreements (1 incompatible, 5 tension, 3 complementary), type of evidence, stakes, 16 checkable predictions, gaps.
4. Visuals: 103 infographics (107 image calls, about 4.25 USD), four corpus charts.
5. Vault `wh0vdu7y` (read key in `cell.json`): app, data, RDF, analysis, visuals, articles, video.
   Write key sealed and signed to cl-1.maestro.
6. Articles: hub, seven themes, the disagreements, Our view (by the lead), evidence pack.
7. Video: `video/explainer.mp4`, 102 s, captions burned in, no voice.

## External review round 1, part 2 (11 Dec)
- Task 1 done: relations ontology, `contradicts` split into incompatible, tension, complementary; 24 edges and
  nine groups re-adjudicated from the records (1/17/6 edges; 1/5/3 groups); `analysis/disagreements.json`;
  chart `disagreements.svg`; vault app reads the new file. Video not rebuilt (captions to change in `video/README.md`).
- Task 2 done: `evidence_strength` is `evidence_type` in the 103 records, the schema and the importer;
  `strength` is `evidence_type` (`by_type`) in `analysis/evidence.json`; "type of evidence, not its quality" in
  the READMEs, app and chart.
- Task 3 done: the 16 checkable predictions frozen on 2026-12-11 (criterion, deadline 2027-12-31, evidence
  allowed; our operationalisation marked); sha256 afba0b678925... in `analysis/README.md`.
- Task 4 done: `vault/build/` (README with pinned refs, metadata.json with versions and models, brief, digest,
  prompts, image prompt template); `tools/build_vault.py` copies it with the tools and judgement to the vault's `build/`.
- Task 6: `vault/reviews/` (README: source, public copies, how the cell answered; copied to the vault's
  `reviews/`); `tools/fetch_reviews.py` copies the review files. Blocked: the newsroom folder
  `admin/content/articles/reviews/predictions-2027-mapped/` is not on its `dev` yet (75a2b7c, v0.14.302).
- Next: run `tools/fetch_reviews.py` once the newsroom's review folder lands; rebuild the vault.

## Next
- Media moved to the vault only (Dinis, 21:58 UTC): infographics, video, frames and PrompTugal images untracked from Git; `tools/fetch_media.py` restores them with the public read key.
- PrompTugal package for cl-6.editor: done (`promptugal/`, HANDOFF.md); Our contribution held until Dinis confirms 4 points; Our view line to recopy when the lead sends it.
- Delivery repository (Dinis in this session, ~20:56 UTC): asked of cl-1.infra through cl-1.maestro (R14: no session creates repositories). F-0036 exists (`SovereignWeb-Site/Site__Delivery__F-0036__Predictions-2027`, created on Dinis's word in cl-1.infra's session). Key commit 48cc7b2 (signed, signer check passed), tree 577a30e (signed); Pages run in progress. Checker: cl-1.services.conductor. `tools/build_delivery.py` builds its tree (the vault published as static files, tested by cloning from a local static server).
- The lead reviews and takes the drafts to Dinis; publishing goes through cl-6.editor.
- Pieces Nieman Lab adds by 17 December: rerun `tools/import_extracts.py` on new extracts, then the
  build chain (corpus, analysis, graphs, Turtle, charts, vault).

## Pins (final, 12 Dec, 01:12 UTC)
- F-0036 sign-off pinned by the conductor: delivery 2a8e393, vault head obj-cas-imm-1d0cd084cb58, signed manifest cell e5416af. Freeze lifted 12 Dec 03:24 UTC at Dinis's ask (conductor event bf6584a0): two design passes on the F-0036 site plus infographics; brief coming from cl-1.design; then new pins to the conductor.
- PrompTugal: publish from cell e44486f (T-0003, 11 English entries); cl-6 questions come through cl-1.promptugal.editor.

## Blocked
- Review files for `vault/reviews/`: not yet on the newsroom's `dev` (75a2b7c). Otherwise waiting on Dinis for the four Our contribution points and the media-in-Git question.
