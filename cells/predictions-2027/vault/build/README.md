# How this vault was built

Everything needed to rebuild the data, graphs, analysis, charts and articles in this vault, and to see what
the cell was asked to do. A beta service by PrompTugal. Added on 11 December 2026 (external review round 1,
part 2).

## What is here

| Path | What |
| --- | --- |
| `README.md` | this page: pinned sources, versions, how to rebuild |
| `metadata.json` | pinned commits, dependency versions, the models used (the only file that names models), and `vault_built_from`, the cell commit this copy was built from |
| `brief.md` | the lead's brief, copied unchanged |
| `digest-note.md` | where the lead's first-pass digest is kept: outside the vault, since it contains short quoted phrases (cl-6.rights, 12 Dec 2026) |
| `prompts.md` | a summary of each sub-agent's brief (ontologist, librarian, fact-checker, analyst, designer, video) |
| `infographic-prompt.md` | the image prompt template from `tools/infographics.py`, as text |
| `tools/` | the cell's tools (`tools/*.py`), copied at build time |
| `analysis/build.py`, `analysis/judgement/` | the analysis builder and the analyst's hand judgement it reads |
| `articles/check.py`, `promptugal/check.mjs` | the article style check and the PrompTugal package check |

`tools/`, `analysis/` and the two checks are copied from the cell by `tools/build_vault.py` each time the
vault is built, so they match the data next to them; the other files live in the cell at `vault/build/`.

## Pinned sources

| What | Where | Commit |
| --- | --- | --- |
| The cell (tools, records, analysis, articles) | `PrompTugal/AgileCell__News__Newsroom`, branch `dev`, folder `cells/predictions-2027` | the commit in `metadata.json` (`vault_built_from`); see the list below |
| The lead's extracts, one per piece | `SGit-AI/SGit-AI__Website__Newsroom`, `admin/notes/2026-12-11__predictions-2027/extracts/` | `28892c9f32fb77663df20e56a0dc87b35c1189c5` |
| The brief and digest (the digest is not copied here) | the same repository and folder | `307876b011a3aaa82dae872e45371c13fba0fc13` |
| The PrompTugal.news site validator used by `promptugal/check.mjs` | `PrompTugal/promptugal__news__website` (`build/content.mjs`) | `3184d6c` (`3184d6ccca943f4f3655542a61cf5cfaaa09e2e1`) |
| The Editor's articles.json shape and towns list | `PrompTugal/PrompTugal__Agent__Editor` (`site/factory/dinis-cruz/account-f/lets/`) | `21462fb2e30aba53aaa79c14cdb19bb34eb794ac` |

Cell commits that shaped this vault (all on `dev`, 11 December 2026): `87a09dd` (103 records from the
extracts), `23c92f2` (analysis), `9b8bdf1` (infographics and charts), `3a72d01` (video), `970c73f`
(external review round 1, part 1), `bdbbffb` (relations: contradicts split into incompatible, tension,
complementary), `c4cfcec` (evidence_type), `47f4552` (checkable predictions frozen), and the commit that
added this folder.

## Versions

Python 3.13.18, rdflib 7.6.0, jsonschema 4.26.0, Playwright for Python 1.66.0 (Chromium headless shell,
Chrome for Testing 158.0.8127.88), Node 22.23.5, ffmpeg 6.1.1, sgit-ai 0.27.0. Details in `metadata.json`.

## Rebuild

From a checkout of the cell at the pinned commit (`cells/predictions-2027`), with the extracts at the
pinned commit:

```
python3 tools/import_extracts.py <extracts folder> --commit 28892c9f32f   # records, only if re-importing
python3 tools/validate_records.py
python3 tools/build_corpus.py
python3 analysis/build.py --strict
python3 tools/build_graphs.py
python3 tools/to_turtle.py
python3 tools/charts.py
python3 tools/factcheck.py
python3 articles/check.py
python3 tools/package_promptugal.py && node promptugal/check.mjs
python3 tools/build_vault.py <out folder> --charts
```

The infographics are not rebuilt by this chain: image generation is not deterministic, and the images in
this vault are the record (`python3 tools/fetch_media.py` restores them into a checkout with the public
read key). The video is built by `tools/make_video.py` from the infographics and charts. Every count in
the articles can be checked against this vault with `RECOUNT.md`.
