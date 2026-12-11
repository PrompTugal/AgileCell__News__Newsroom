# Now

Updated 2026-12-11, about 21:05 UTC. Title: 🟢 ▶️ 📰 cl-1.newsroom.predictions-2027@dinis (gen 1), in the maestro's format.

## Done (all seven phases)
1. Corpus: 103 records from the lead's per-page extracts; fact-check 0 high (`factcheck/report.md`).
2. Graphs: 103 per prediction, 103 per author, one corpus graph; JSON and Turtle (14,451 triples); SPARQL.
3. Analysis: themes, 110 relations, 9 contradictions, evidence strength, stakes, 16 checkable predictions, gaps.
4. Visuals: 103 infographics (107 image calls, about 4.25 USD), four corpus charts.
5. Vault `wh0vdu7y` (read key in `cell.json`): app, data, RDF, analysis, visuals, articles, video.
   Write key sealed and signed to cl-1.maestro.
6. Articles: hub, seven themes, the contradictions, Our view (by the lead), evidence pack.
7. Video: `video/explainer.mp4`, 102 s, captions burned in, no voice.

## Next
- PrompTugal package for cl-6.editor (Dinis said yes, 20:53 UTC via the lead): `promptugal/`, being built.
- Delivery repository (Dinis in this session, ~20:56 UTC): asked of cl-1.infra through cl-1.maestro (R14: no session creates repositories). Proposed `Site__Delivery__F-PRED-2027__Predictions-2027`, public, with Pages. `tools/build_delivery.py` builds its tree (the vault published as static files, tested by cloning from a local static server).
- The lead reviews and takes the drafts to Dinis; publishing goes through cl-6.editor.
- Pieces Nieman Lab adds by 17 December: rerun `tools/import_extracts.py` on new extracts, then the
  build chain (corpus, analysis, graphs, Turtle, charts, vault).

## Blocked
- Waiting on cl-1.infra for the delivery repository.
