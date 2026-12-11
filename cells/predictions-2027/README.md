# Predictions 2027 cell

`cl-1.newsroom.predictions-2027@dinis`: maps Nieman Lab's Predictions for Journalism 2027
(<https://www.niemanlab.org/collection/predictions-2027/>) into a corpus, semantic graphs, an analysis,
visuals, a public-read vault, draft articles and a short explainer video.

Brief: `admin/notes/2026-12-11__predictions-2027/brief.md` in `SGit-AI/SGit-AI__Website__Newsroom` (dev).

## Layout

| Folder | What |
| --- | --- |
| `corpus/` | one JSON record per prediction, `corpus.json`, `index.md` |
| `schema/` | the graph vocabulary (JSON and RDFS) |
| `graphs/` | per prediction, per author and corpus graphs, JSON and Turtle, SPARQL examples |
| `analysis/` | themes, contradictions, evidence strength, stakes, gaps, checkable predictions |
| `visuals/` | infographics and corpus charts |
| `vault/` | the vault app (`index.html`, `app.json`) and its data |
| `articles/` | PrompTugal draft articles (not published from here) |
| `video/` | the explainer |
| `tools/` | the scripts that build and check all of the above |

## Rules

Nieman Lab's text is theirs: paraphrase, one or two quotes of 20 words or fewer per piece, always a link.
Every number carries its source. The cell contacts nobody and posts nothing. No secrets, no write keys.
Status is in `now.md`.
