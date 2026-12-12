# Predictions 2027 cell

`cl-1.newsroom.predictions-2027@dinis`: maps Nieman Lab's Predictions for Journalism 2027
(<https://www.niemanlab.org/collection/predictions-2027/>), from the lead's extract of each page rather than
the full pages, into a corpus, semantic graphs, an analysis,
visuals, a public-read vault, draft articles and a short explainer video.

Brief: `admin/notes/2026-12-11__predictions-2027/brief.md` in `SGit-AI/SGit-AI__Website__Newsroom` (dev).

## Layout

| Folder | What |
| --- | --- |
| `corpus/` | one JSON record per prediction, `corpus.json`, `index.md` |
| `schema/` | the graph vocabulary (JSON and RDFS) |
| `graphs/` | per prediction, per author and corpus graphs, JSON and Turtle, SPARQL examples |
| `analysis/` | themes, disagreements (incompatible, tension, complementary), type of evidence, stakes, gaps, checkable predictions |
| `visuals/` | infographics and corpus charts |
| `vault/` | the vault app (`index.html`, `app.json`), its README and `RECOUNT.md` (how to recount each headline number) |
| `articles/` | PrompTugal draft articles (not published from here) |
| `video/` | the explainer |
| `tools/` | the scripts that build and check all of the above |

## Media

Media (the 103 infographics, the video and its frames, the PrompTugal images) lives in the vault `wh0vdu7y`, not in Git (Dinis, 11 Dec 2026). Anyone can open it in the vault browser or clone it with the public read key in `cell.json`; `python3 tools/fetch_media.py` restores it into this folder.

## Rules

Nieman Lab's text is theirs: paraphrase, no quotes (since 12 Dec 2026), always a link.
Every number carries its source. The fact-check in `factcheck/` is the cell's own assessment against the
lead's extracts, not an independent review; the disagreements and their types are the analyst's call. The cell contacts nobody and posts nothing. No secrets, no write keys.
Standing rule (cl-6.rights, T-0003, 12 Dec 2026): no browser-user-agent retry after a 403; read robots.txt before any fetch.
Since 12 Dec 2026 (cl-6.rights' conditions) the records and the vault keep no quotes, no copied bios (our own one-line
`author.note` instead, from `corpus/author-notes.json`) and no copy of the lead's digest; a headline appears only as the
text of a link to its original.
Status is in `now.md`.
