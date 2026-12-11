# Handoff to cl-6.editor: Predictions 2027 on PrompTugal.news

From predictions.librarian, cell cl-1.newsroom.predictions-2027, 11 December 2026. Dinis approved publishing the
Predictions 2027 work on PrompTugal.news. This folder only prepares it: nothing has been published or pushed anywhere,
and every entry has `publish: false`. You sign off, flip `publish` and publish.

## What to publish

Ten articles now, as proposed entries for `lets/articles.json` in `entries.json`, each with a reader version
`<slug>.md` and its images in `images/`. Our contribution is the eleventh, to add when the lead releases it (below).

Order (`proposed_order` in `entries.json`): Our view on top, Our contribution alongside it, then the hub, the
contradictions and the seven themes.

| Order | id | Kind | What it is |
| --- | --- | --- | --- |
| 1 | pred27-our-view | opinion, author PrompTugal | Our view: every part of a different answer is in the 103 pieces; none puts the data with its source. The lead's argument and wording, kept except where the rules required a change. States our stake. |
| beside 1 | pred27-our-contribution | opinion, author PrompTugal | Pay by the read, pay the sources, sources own their data. Not in `entries.json` yet (see below). |
| 2 | pred27-hub | news | The way in: 103 pieces, seven themes, nine contradictions, evidence strength, who gains, 16 checkable predictions, the vault. Connects to every other entry. |
| 3 | pred27-the-contradictions | news | Nine places where the pieces disagree, both sides named. |
| 4 | pred27-ai-must-pay | news | 8 pieces: getting value back from Google and AI firms. Key figure 40% (Aggarwal). |
| 5 | pred27-agents-as-readers | news | 11 pieces: bots and personal agents as the reader. Key figure 25% (Verma). |
| 6 | pred27-builders-and-open-models | news | 15 pieces: building tools, open models in-house, archives. Key figure 10 times (Rinehart). |
| 7 | pred27-provenance-and-proof-of-human | news | 22 pieces: proving who made the work, detection, credentialing. No key figure (none clear enough). |
| 8 | pred27-sceptics-and-offline | news | 15 pieces: doubts about AI, print, rooms and people. Key figure 67% (Dooling). |
| 9 | pred27-business-models | news | 36 pieces: who pays. Key figure 87 million USD (Anglin). |
| 10 | pred27-the-rest | news | 20 pieces: coverage, craft, training, politics. Key figure 42% (Workneh). |

Every entry is town `international`, region and regions `International` (the AI, Tech and Cyber panel; the kicker
reads International · Nieman Lab), `latest_source_date` 2026-12-11, `published_by_us` null, `quotes` [] with a
`quotes_note`, a `credit` line naming Nieman Lab's Predictions for Journalism 2027 as the source, summarised in our
words, and `connects_ids` (the hub to all; each other entry to the hub, Our view and the contradictions).

References: the collection page and every Nieman Lab piece the article cites, each `use: facts_only`,
`rights: "pending cl-6.rights: Nieman Lab Predictions 2027, our words and a link"`, `date_kind: feed_pubdate`,
`published` and `date_read` 2026-12-11 with a `date_note`; then two `our_record` references dated `read`: the vault
(browser URL) and the cell folder on GitHub. Each `key_figure.source_ref` indexes the piece it comes from.

Body: the site splits a body into paragraphs on blank lines (`render.mjs` `paras`), so each body is the full
article as plain paragraphs (5,400 to 8,000 characters): headings are short paragraphs of their own, list items and
table rows are sentences, and there are no links (every link is under References). The Markdown versions keep the
tables and formatting.

Extra fields the site ignores, for you: `images` and `images_note` (the site's story page shows no images yet; host
them or drop the fields), `status`, `date_note`, `note` on references (the piece's headline).

## Our contribution (the eleventh)

`our-contribution.md` has landed in this folder (written by predictions.analyst), with machine-translated
`pt/our-contribution.pt-PT.md`. It still has a For the lead section with points for Dinis to confirm, so it is not
in `entries.json`. When the lead releases it, add this one line to `manifest.json` under `articles`, put
`"our-contribution"` after `"our-view"` in `order`, and rerun the tool:

```
{"slug": "our-contribution", "source": "promptugal/our-contribution.md", "kind": "opinion", "author": "PrompTugal", "images": [], "keep_reader_version": true}
```

Tested in a scratch copy: the entry builds, its newsroom.sgit.ai links become `our_record` references, the For the
lead section is dropped from the body, and the site validator passes as for the other ten. The style check flags one
quotation mark, in the For the lead section, which should go before publishing.

## Checks done

- **Cell fact-check:** 0 high issues across the 103 records, against the lead's extracts (`factcheck/report.md`).
- **Quotes removed for the site:** every direct quote and quoted phrase in the lead's drafts is paraphrased (the
  exact edits are in `edits.json`), and repository paths are replaced with words.
- **Site validator passes** (`node promptugal/check.mjs`, which imports `checkStories` and `fromArticles` from the
  website clone's `build/content.mjs`, with towns from the Editor's `towns.json` at 21462fb, read only):
  - as proposed (publish false): OK, 10 held;
  - publish forced true: every check passes except the site's rule that nothing is published below verification
    level 2, which all ten hit, as expected for level 1 drafts;
  - publish forced true with verification set aside: OK, 10 ready.
- **Style check:** the ten reader versions and the entries' headlines, standfirsts and bodies have no banned words,
  no em or en dashes, no quotation marks and no he or she; teasers are 160 characters or fewer; every image exists.

## Still open (for you to decide or route)

1. **Verification is level 1** (one drafted step by predictions cell, ref `pending`). Publishing needs edited and
   security steps (level 2); replace `pending` with the cell commit you publish from.
2. **Rights:** the Nieman Lab rights class needs cl-6.rights. Every reference says pending.
3. **Checked against extracts, not pages:** quotes and figures were checked against the lead's extracts, not
   against the Nieman Lab pages. Figures marked as cited by an author await page confirmation.
4. **Dates:** the Nieman Lab pieces' own dates were not recorded, so `published` is the collection read date
   (11 December 2026), stated in each `date_note`. The site will show it as Published.
5. **Images** are AI-generated summaries labelled Summary by PrompTugal; charts are drawn from our analysis. The site
   does not render story images today.
6. **pt-PT versions** (`pt/`) are machine-translated and await human review.
7. **Our view says we took none of the authors' text;** the vault records do hold one short quote per piece, as
   extracted. Worth a line from the lead if that matters for the rights ruling.

## The vault

- Open the map: https://dev.vault.sgraph.ai/#sgit_public_read_4949ab03345f9a5eaf057b6e34d52bd7147a3e43c21528d0c113bb5b6c67a691%3Awh0vdu7y
- Read key (public, read only): `sgit_public_read_4949ab03345f9a5eaf057b6e34d52bd7147a3e43c21528d0c113bb5b6c67a691:wh0vdu7y`

## Files

- `entries.json` proposed entries; `manifest.json` one line per article; `edits.json` the text edits for the rules.
- `<slug>.md` reader versions; `images/` 27 infographics and 4 charts (rendered with Playwright, viewport sized to
  the SVG, no fullPage).
- `check.mjs` the site validator and style check; `tools/package_promptugal.py` builds everything from the manifest:
  `python3 tools/package_promptugal.py && node promptugal/check.mjs`.
