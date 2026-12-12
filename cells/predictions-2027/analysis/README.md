# Analysis (phase 3)

predictions.analyst, cell `cl-1.newsroom.predictions-2027`. Source: our records only
(`corpus/corpus.json`), made from the lead's extract of each page; never the full article pages and never memory. Nieman Lab's text stays theirs: no new
quotes here; every list links to the original.

## Files

| File | What | Made by |
| --- | --- | --- |
| `judgement/*.json` | the analyst's hand judgement: theme labels and assignments, relations, disagreements, evidence corrections, stakes, check methods | hand |
| `build.py` | reads the corpus and the judgement, counts, validates slugs, checks house style, writes the files below | script |
| `themes.json` | seven themes with summary, slugs and count; `assignments` (slug to one or two theme ids); `changed_from_import` | build.py |
| `relations.json` | between-piece edges `{from_slug, to_slug, rel, why}`, and for a disagreement edge `reason`, `was` and `relabelled`; read by `tools/build_graphs.py` | build.py from judgement |
| `disagreements.json` | the nine disagreements, each with a `type` (incompatible, tension, complementary), a one-line `reason`, both sides' positions, slugs and authors. Until 11 December 2026 this file was `contradictions.json` (key `contradictions`); the vault app still reads the old name if the new one is missing | build.py from judgement |
| `evidence.json` | `evidence_type` per piece (data, mixed, anecdote, opinion) with a note; summary by type (`by_type`) and by theme. The type of evidence a piece offers, not a measure of its quality. Until 11 December 2026 the field was `strength` (`by_strength`), and `evidence_strength` in the records | build.py |
| `stakes.json` | where the author's stated organisation gains if the prediction comes true | build.py from judgement |
| `checkable.json`, `checkable.md` | every checkable prediction, with how to check and, frozen on 11 December 2026, a measurable criterion, a deadline and the evidence allowed; to score in December 2027 | build.py |
| `gaps.md` | what none of the 103 records say, including our view | hand |

Run `python3 analysis/build.py` from the cell folder after any corpus or judgement change. Add
`--strict` to fail on warnings.

## Method

- **Themes.** The import assigned themes from a tag map. Each piece was re-judged from its thesis,
  predictions and recommendations, with no more than two themes per piece. Examples of fixes: Glickhouse and
  Ryckman move from "AI must pay" to "Sceptics and going offline"; Deutsch moves from "AI must pay" to
  "The rest"; Beckett leaves "Sceptics" (the piece argues against rejection) and sits in "Agents as
  readers"; Rajagopalan and Johns leave "Business models" for "The rest". The "Provenance" theme is
  labelled "Provenance, trust and proof of human" so trust pieces belong there.
- **Relations.** Supports means two pieces argue the same point; extends means one builds on or narrows
  the other. Where they disagree, the edge has one of three types: incompatible (both cannot be true),
  tension (they pull in different directions but can coexist) or complementary (different approaches
  that can coexist and even help each other). Each edge carries one neutral sentence (`why`), and each
  disagreement edge a one-line `reason` for its type. Only edges visible in both records were drawn.
- **Disagreements.** The brief's four, plus five found in the records (agents in 2027 or not; show the
  person or the process; serve or provoke the audience; nonprofit or for-profit local news; podcast
  video). Positions are paraphrased from the records; the type of each is the analyst's judgement from
  the records, not a test.
- **Re-adjudication, 11 December 2026 (external review round 1, part 2).** Until then all 24 disagreement
  edges were `contradicts` and the nine groups were "contradictions". A reviewer pointed out that eight of
  the nine are tensions or approaches that can coexist, and that agents in 2027 (Kwong, Havens against
  Klein) is a forecast disagreement 2027 can decide. Each edge and group was re-read against the records
  only: 1 edge incompatible (Kwong and Klein), 17 tension, 6 complementary; groups 1 incompatible
  (`agents-timing`), 5 tension, 3 complementary (`pay-vs-block-and-build`, `personality-vs-process`,
  `podcast-video`). The Havens and Klein edge is a tension: one publisher's agent channel can exist
  alongside Klein's view. Every re-labelled edge and group keeps `was` and `relabelled` (2026-12-11).
- **Type of evidence.** This is the type of evidence a piece offers for its case, not a measure of how good that evidence is: a piece rated data can rest on weak figures, and an opinion piece can be sound argument. Start from the record's `evidence_type`. A piece citing a named study or report is at
  least mixed; "data" needs named figures under the prediction. Corrections carry a note. `build.py`
  flags any opinion or anecdote piece with a named source that has no judgement yet.
- **Stakes.** Judged from the author's bio line as extracted, only (the records no longer keep it since 12 Dec 2026;
  `stakes.json` now carries our own `author_note` beside each judgement). "None evident" where the stated role gives no
  organisation that gains.
- **Checkable.** Every prediction the records flag `checkable`, with a method written by hand.
- **Frozen before any result (11 December 2026).** For each of the 16, `judgement/checkable.json`
  (`frozen`) fixes a measurable criterion, a deadline (31 December 2027 for all 16) and the evidence
  allowed (which sources count). The criteria use only the records' wording. Where a prediction is vague
  ("more", "many more", "far more", "major", "significant", "may"), `operationalised` says how we made it
  measurable, with a threshold; that is our choice, not the author's. Scoring rules: evidence published by
  the deadline, or about an event dated by it and read by 31 January 2028; each result is met, not met or
  unresolved. sha256 of the frozen content: `afba0b6789258d00dd984d0094104816a01ecabe116248cba5360082b10ea999`, computed by `build.py` over compact, key-sorted
  UTF-8 JSON of `[{slug, prediction, criterion, deadline, evidence_allowed, operationalised}]` per item in
  order, and stored in `checkable.json` (`frozen.sha256`). `build.py` warns (and `--strict` fails) if the
  frozen content no longer matches that sum. A criterion is not changed after freezing; a correction goes
  beside the result as a dated note.

## Counts

<!-- counts:start (generated by analysis/build.py) -->
- Pieces in the corpus: 103.
- Themes (a piece may sit in two): AI must pay 8, Agents as readers 11, Builders and open models 15, Provenance, trust and proof of human 22, Sceptics and going offline 15, Business models 36, The rest 20.
- Theme assignments changed from the import: 0.
- Relations: 110 (65 supports, 21 extends, 24 disagreements: 1 incompatible, 17 tension, 6 complementary).
- Disagreements: 9 (1 incompatible, 5 tension, 3 complementary).
- Type of evidence: data 7, mixed 41, anecdote 23, opinion 32; 12 corrected from the record.
- Stakes: 23 none evident; 0 pending.
- Checkable predictions: 16.
<!-- counts:end -->

## Brief's named authors

Kellett, Deutsch, Allison, Toff, Havens and Kolawole are all in the corpus (Toff arrived with the 19
records added at 28892c9f32f). Havens and Kolawole's checkable predictions are in `checkable.md`.

## Pending

- The collection was due to grow until 17 December; new records get themes, stakes and evidence from the
  record until judged, and `build.py` lists them as pending.
- Quotes and figures still carry `quote_status: as-extracted`; the fact-check (the cell's own assessment,
  an agent checking records against the lead's extracts, not an independent review) may change evidence notes.
- Gaps are "not in our records"; confirm against the extracts before an article states them.
- `checkable.json` has an empty `result` per item, to fill in December 2027 against the frozen criteria.
