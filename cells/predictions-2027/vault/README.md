# Nieman Lab's 2027 predictions, mapped

A beta service by PrompTugal. This encrypted sgit vault maps Nieman Lab's Predictions for Journalism 2027
(<https://www.niemanlab.org/collection/predictions-2027/>): what each piece argues, the figures it rests on,
who agrees and where they disagree. Nieman Lab's text is theirs; every piece links to the original. The
summaries, graphs and charts are ours, built by an agile cell of AI agents from extracts of each page made
by the cell's lead, not from reading the full pages.

Open the vault and the app starts (`app.json`). Everything below is also readable as plain files.

## Layout

| Path | What |
| --- | --- |
| `index.html` | The vault app: overview and themes, one page per prediction, one page per author, disagreements and evidence. All CSS and JS inline; a copy of the data is inlined so a saved-out page still works. |
| `app.json` | Opens the app when the vault opens. |
| `data/corpus.json` | Every prediction record: author as named on the page with our own one-line note on them, headline (the text of the link to the original, nothing else), our paraphrased thesis, figures with sources, organisations named, themes, verification status. No quotes. |
| `data/records/<slug>.json` | One record per piece, same schema. |
| `data/schema/` | The record schema and the graph vocabulary. |
| `data/graphs/prediction/<slug>.json` | One graph per piece: claims, evidence, organisations, products, the author, recommendations. |
| `data/graphs/author/<author-id>.json` | One graph per author: what they predict, why, their evidence, who they agree or disagree with. |
| `data/graphs/corpus.json` | The corpus graph: themes, shared organisations, agreement and disagreement (incompatible, tension, complementary) between pieces. |
| `data/rdf/...` | The same graphs as RDF/Turtle (`prediction/`, `author/`, `corpus.ttl`, and everything in one file, `all.ttl`) and SPARQL examples. |
| `RECOUNT.md` | Each headline number, the file that holds it and a one-line command to recount it. |
| `build/` | How the vault was built: pinned commits (the cell, the extracts, the site validator, the Editor pin), tool versions, the brief, a note on where the lead's digest is kept (it is not copied here), a summary of each sub-agent's brief, the image prompt template, and the tools and analysis judgement the data was built with. See `build/README.md`. |
| `reviews/` | External reviews of this work and the newsroom's answers, copied from the newsroom repository at a pinned commit, and how the cell answered. See `reviews/README.md`. |
| `analysis/` | Themes, disagreements (`disagreements.json`, until 11 December 2026 `contradictions.json`), type of evidence (`evidence.json`), stakes, gaps and checkable predictions. |
| `visuals/infographics/<slug>.png` | One infographic per piece, from our paraphrase and the piece's own figures. |
| `visuals/charts/*.svg` | Corpus charts: pieces per theme, type of evidence by theme, organisations named, the disagreements (`disagreements.svg`, coloured by type). |

Graph JSON shape: `{"id","kind":"prediction|author|corpus","title","source_url","built_from","nodes":[{id,label,kind,summary}],"edges":[{from,to,rel,note?,reason?,was?,relabelled?}]}`.

## Status of a record

`verification.status` is one of `unverified-digest` (seeded from a first-pass digest; the app shows a banner
saying so), `extracted` (built from the lead's extract of the page; every record today) or `fact-checked`
(figures checked against the page; none yet). The cell's fact-check is its own assessment, an
agent checking the records against the lead's extracts, not an independent review and not a check against
the pages.

## Disagreements are a judgement

Where two records expect or recommend different things, the analyst gives the pair a type (in
`analysis/relations.json` and `analysis/disagreements.json`): incompatible (both cannot be true), tension
(they pull in different directions but can coexist) or complementary (different approaches that can coexist
and even help each other), each with a one-line reason. Of the nine disagreements, one is incompatible
(agents in 2027 or not, which December 2027 can decide), five are tensions and three are complementary:
Pachal (bots as customers) and Belton (owned networks), for example, sit on opposite sides of the platforms
disagreement, yet one publisher could charge AI bots and build its own network. Until 11 December 2026 all
were called contradictions; each re-labelled edge keeps its earlier label (`was`, and `pred:previousLabel`
in RDF).

## Checkable predictions, frozen

`analysis/checkable.json` and `checkable.md` list the 16 predictions the records flag as checkable. On 11
December 2026, before any result, each got a measurable criterion, a deadline and the evidence allowed;
where a prediction is vague, `operationalised` says how we made it measurable (our choice). sha256 of the
frozen content: `afba0b6789258d00dd984d0094104816a01ecabe116248cba5360082b10ea999` (see `RECOUNT.md` to recompute it).

## Type of evidence

`analysis/evidence.json` gives each piece an `evidence_type`: data, mixed, anecdote or opinion. It is the type
of evidence a piece offers, not a measure of its quality: a data piece can rest on weak figures, and an
opinion piece can be a sound argument. The records carry the type as first recorded in `evidence_type`
(until 11 December 2026 `evidence_strength`, and `strength` in `evidence.json`).

## Recount

`RECOUNT.md` lists every headline number with the file that holds it and a command that recounts it from a
clone. The numbers are counts of our records, not of the Nieman Lab pages.

## Rules we keep

Paraphrase, no quotes, and always a link; a headline appears only as the text of the link to its original.
Every figure carries its source; where a piece cites a study it reads "as cited by" the author. Authors appear
under the name the page gives, with our own one-line note on their role and organisation, not the page's bio
(cl-6.rights' conditions, 12 Dec 2026). The infographics still carry each headline as their title (open item for cl-6.rights). No author photos and no Nieman Lab logo or design.

Built with `tools/build_vault.py` in the cell repo. Read access is by the vault's public read key.

## Articles

`articles/`: the PrompTugal drafts. `our-view.md` goes on top, then `hub.md`, the seven theme articles and `the-contradictions.md` (now titled The disagreements; the file name is kept). Drafts: publishing goes through the newsroom, not the vault.

## Video

`video/explainer.mp4`: a 102-second explainer built from our infographics and charts, captions burned in and in `explainer.srt`. No voice, no music.
