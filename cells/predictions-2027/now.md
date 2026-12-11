# Now

Updated 2026-12-11, about 20:00 UTC.

## Done
- Phase 1: 84 records rebuilt from the lead's per-page extracts (SGit-AI/SGit-AI__Website__Newsroom
  5f22045d069), status `extracted`; the digest seeding is gone. `corpus.json`, `index.md`, `pending.json`
  (19 pieces listed but not yet extracted; the collection now lists 103). House-style rewrites of our
  paraphrase are in `corpus/style-overrides.json`; quotes are untouched and marked as extracted.
- Phase 2: 84 prediction graphs, 84 author graphs, the corpus graph; JSON and Turtle (`graphs/all.ttl`,
  10,777 triples); SPARQL examples in `graphs/sparql/`.
- Vault app (designer): `vault/index.html`, `app.json`, `tools/build_vault.py`, `tools/charts.py`.

## Next
- Fact-check pass over quotes and figures against the extracts.
- Phase 3: analysis, with `analysis/relations.json` for agreement and contradiction edges.
- Vault open (wh0vdu7y, read key in cell.json): app, 84 records, graphs and RDF pushed. It grows as phases land.
- Import the remaining 19 extracts when the lead pushes them.

## Blocked
- niemanlab.org cannot be read from this session; the lead supplies extracts.
