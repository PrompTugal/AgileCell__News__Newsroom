# The prompts the cell used

The cell ran as one session with six sub-agents, as the brief asks ("run these as sub-agents inside the one
session"; `brief.md`, section The cell). The sub-agents' own prompts were not saved as files. This page
summarises each one's brief from what the cell repository shows: the brief, `cell.json` (`roles`), the
READMEs, the tools and the commit history. Where it says what a role was asked to do, it is our summary,
not the verbatim prompt. The one prompt kept word for word is the image prompt, in
`infographic-prompt.md`. The models are named in `metadata.json` only.

Every sub-agent worked under the brief's rules: Nieman Lab's text is theirs (paraphrase, quotes of 20 words
or fewer, always a link); every number with its source, "as cited by" where a piece cites a study; nothing
from memory; only what the page says about an author; contact nobody; no secrets; British English,
they/them, no em dashes and no banned words; every service described as beta.

## predictions.ontologist

Design the vocabulary and graph format: the brief's node kinds (claim, evidence, organisation, product,
person, prediction, recommendation) and edge types (supports, cites, contradicts, extends, depends-on,
answers, example-of), with any additions justified; one JSON shape for prediction, author and corpus graphs,
checked by a JSON Schema; RDF/Turtle export with stable IRIs and SPARQL examples. Shown by `schema/`
(`vocabulary.json`, `graph.schema.json`, `README.md`), `tools/build_graphs.py`, `tools/to_turtle.py`,
`tools/run_sparql.py` and `graphs/sparql/`. On 11 December 2026 (external review round 1, part 2) asked to
split `contradicts` into incompatible, tension and complementary, keeping each old label as provenance.

## predictions.librarian

Build the corpus: one JSON record per piece (author and role as stated, headline, URL, paraphrased thesis,
every figure with what it measures and its source, organisations named and what the piece says of each,
one short quote, tags, themes, verification status) from the lead's per-page extracts, never from memory;
`corpus.json`, `index.md`, `pending.json` for pieces not yet extracted. Later, package the articles for
PrompTugal.news as proposed entries for cl-6.editor (`publish: false`). Shown by `schema/record.schema.json`,
`tools/import_extracts.py`, `tools/validate_records.py`, `tools/build_corpus.py`,
`tools/package_promptugal.py`, `promptugal/HANDOFF.md`.
Since 12 Dec 2026 (cl-6.rights' conditions, T-0003) the records keep no quote and no copied bio: the
importer drops quotes and writes `author.note`, our own one-line note, from `corpus/author-notes.json`.

## predictions.fact-checker

Check every record against the lead's extracts and digest (figures, sources, links, the quote byte for
byte, names, style), grade each issue high, medium, low or info, and report to the lead; fetch nothing.
Later, a content review of the articles and packages for private names and unsourced claims. The check is
the cell's own assessment, not an independent review. Shown by `tools/factcheck.py`, `factcheck/report.md`,
`factcheck/content-review.md`, `factcheck/review-round-1-our-view.md`.

## predictions.analyst

From the records only: themes (one or two per piece), relations between pieces (supports, extends,
disagreements), the brief's four contradictions plus any others found, evidence ratings, stakes from stated
roles, what none of the records say, and the checkable predictions to score in December 2027; then the
draft articles (hub, seven themes, the contradictions, evidence notes for Our view, which the lead wrote).
Judgement is kept as data in `analysis/judgement/`, counted by `analysis/build.py`. On 11 December 2026
(review round 1, part 2) asked to re-adjudicate the 24 contradicts edges and nine groups into incompatible,
tension or complementary with a reason each, to rename evidence strength to type of evidence, and to
freeze a criterion, deadline and evidence rule for each checkable prediction. Shown by `analysis/`,
`articles/`, `articles/check.py`.

## predictions.designer

One infographic per piece from our paraphrase and the record's figures only, through the image service
(prompt in `infographic-prompt.md`), logging every call and its cost and stopping to ask past 40 USD; no
Nieman Lab logo or design, no author photos, no invented figures, "Summary by PrompTugal from <URL>" on
each. Corpus charts drawn in code under the dataviz rules (one axis, a validated palette, light and dark),
and the vault app (`vault/index.html`, `app.json`) with its four views. Shown by `tools/infographics.py`,
`visuals/infographics/README.md`, `tools/charts.py`, `tools/build_vault.py`, `vault/`.

## predictions.video

A 60 to 120 second explainer built from the infographics and charts with ffmpeg, captions burned in and in
an SRT, no AI voice, checked for caption length, dashes and banned words; put in the vault. Shown by
`tools/make_video.py`, `video/README.md`, `video/storyboard.json`, `video/explainer.srt`.

## The lead

The brief (`brief.md`) is the lead's, copied unchanged from the newsroom repository at the brief commit;
the first-pass digest stays in that repository and is not copied here (`digest-note.md`; cl-6.rights,
12 Dec 2026); the extracts the records were built from are pinned at the
extracts commit (see `README.md`).
