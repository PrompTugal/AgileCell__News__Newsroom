# Now

Updated 2026-12-11, about 19:45 UTC.

## Done
- Cell home: `cell.json`, `README.md`, `now.md`.
- Record schema (`schema/record.schema.json`), validator and corpus builder.
- 89 records seeded from the lead's digest, all marked `unverified-digest` (70 with placeholder slugs).
- Phase 2 groundwork: vocabulary (JSON, RDFS), graph schema, builders for 89 prediction graphs, 89 author
  graphs and the corpus graph, Turtle export (`graphs/all.ttl`, 2,268 triples) and four SPARQL queries that run.

## Next
- Rebuild every record from the lead's per-page extracts (due about 20:00 UTC), then fact-check, then rebuild
  graphs. That closes phases 1 and 2.
- Phase 3, the analysis, including `analysis/relations.json` for between-piece edges.
- Vault skeleton (designer, in progress).

## Blocked
- niemanlab.org cannot be read from this session; the lead is supplying extracts instead.
