# Handoff to cl-6.editor: Predictions 2027 on PrompTugal.news

From predictions.librarian, cell cl-1.newsroom.predictions-2027, 11 December 2026. Dinis approved publishing the
Predictions 2027 work on PrompTugal.news. This folder only prepares it: nothing has been published or pushed anywhere,
and every entry has `publish: false`. You sign off, flip `publish` and publish.

## What to publish

Eleven articles in English and two pt-PT drafts, 13 proposed entries for `lets/articles.json` in `entries.json`, all
`publish: false`, each with a reader version `<slug>.md` (the pt-PT drafts in `pt/`) and its images in `images/`.

Order (`proposed_order` in `entries.json`): Our view on top, Our contribution beside it, then the hub, the
disagreements, the seven themes, and last the two pt-PT drafts.

| Order | id | Kind | What it is |
| --- | --- | --- | --- |
| 1 | pred27-our-view | opinion, author PrompTugal | Our view: every part of a different answer is in the 103 pieces; none of the 103 records puts the data with its source. The lead's argument and wording, kept except where the rules required a change. States our stake. |
| 2 | pred27-our-contribution | opinion, author PrompTugal | Pay by the read (monetised page by page), pay the sources (proposed, simulated), sources own their data. With Dinis's answers as editor (below). |
| 3 | pred27-hub | news | The way in: 103 pieces, seven themes, nine disagreements, type of evidence, who gains, 16 checkable predictions, the vault. Connects to every other entry. |
| 4 | pred27-the-contradictions | news | The disagreements (the id and slug keep their old name): nine places where the pieces disagree, both sides named, each with a type, the analyst's call: 1 incompatible (agents in 2027, which December 2027 can decide), 5 tension, 3 complementary. |
| 5 | pred27-ai-must-pay | news | 8 pieces: getting value back from Google and AI firms. Key figure 40% (Aggarwal). |
| 6 | pred27-agents-as-readers | news | 11 pieces: bots and personal agents as the reader. Key figure 25% (Verma). |
| 7 | pred27-builders-and-open-models | news | 15 pieces: building tools, open models in-house, archives. Key figure 10 times (Rinehart). |
| 8 | pred27-provenance-and-proof-of-human | news | 22 pieces: proving who made the work, detection, credentialing. No key figure (none clear enough). |
| 9 | pred27-sceptics-and-offline | news | 15 pieces: doubts about AI, print, rooms and people. Key figure 67% (Dooling). |
| 10 | pred27-business-models | news | 36 pieces: who pays. Key figure 87 million USD (Anglin). |
| 11 | pred27-the-rest | news | 20 pieces: coverage, craft, training, politics. Key figure 42% (Workneh). |
| 12 | pred27-our-view-pt | opinion, author PrompTugal, lang pt-PT | Our view in European Portuguese. Machine-translated, awaiting human review. |
| 13 | pred27-our-contribution-pt | opinion, author PrompTugal, lang pt-PT | Our contribution in European Portuguese. Machine-translated, awaiting human review. |

Every entry is town `international`, region and regions `International` (the AI, Tech and Cyber panel; the kicker
reads International · Nieman Lab), `latest_source_date` 2026-12-11, `published_by_us` null, `quotes` [] with a
`quotes_note`, a `credit` line naming Nieman Lab's Predictions for Journalism 2027 as the source, summarised in our
words, and `connects_ids` (the hub to all; each other entry to the hub, Our view and the disagreements; a pt-PT entry also to its English
original).

References: the collection page and every Nieman Lab piece the article cites, each `use: facts_only`,
`rights: "pending cl-6.rights: Nieman Lab Predictions 2027, our words and a link"`, `date_kind: feed_pubdate`,
`published` and `date_read` 2026-12-11 with a `date_note`; then two `our_record` references dated `read`: the vault
(browser URL) and the cell folder on GitHub. Each `key_figure.source_ref` indexes the piece it comes from.

Body: the site splits a body into paragraphs on blank lines (`render.mjs` `paras`), so each body is the full
article as plain paragraphs (about 5,900 to 8,600 characters): headings are short paragraphs of their own, list items and
table rows are sentences, and there are no links (every link is under References). The Markdown versions keep the
tables and formatting.

Extra fields the site ignores, for you: `images` and `images_note` (the site's story page shows no images yet; host
them or drop the fields), `status`, `date_note`, `note` on references (the piece's headline).

## Our contribution, and Dinis's answers

`our-contribution.md` (predictions.analyst) is now in `entries.json` as `pred27-our-contribution`; its reader version
is the file itself (`keep_reader_version`). Its For the lead section is gone: Dinis answered the four open points
in person on 11 December 2026, as PrompTugal's editor, and the article now states them, attributed to the editor:

1. **Editor.** Dinis Cruz is acting as PrompTugal's editor.
2. **Licence.** Everything goes under Creative Commons. The article keeps one nuance from the six newsroom articles:
   data we use from others keeps its own terms.
3. **People.** Humans join the agent-staffed newsroom, as planned (the article does not claim the contributor steps
   are built).
4. **Beta.** Every service says beta.

Plus a new editorial rule, in the article where it discusses pay by the read: **we choose page by page what we
monetise, and anything a source says cannot be monetised is not.** A source's no-monetise is always respected. The
royalty model stays proposed, not in place (a simulation, no money moves). 913 prose words; `articles/check.py` passes.

## pt-PT drafts

`pt/our-view.pt-PT.md` (unchanged) and `pt/our-contribution.pt-PT.md` (updated to match) are entries
`pred27-our-view-pt` and `pred27-our-contribution-pt`: kind opinion, author PrompTugal, `lang: pt-PT`,
`translation_of` the English id, headline and body in Portuguese, Portuguese `credit` and `quotes_note`, and a
`status` saying they are machine-translated and await human review. The body opens with the translation notice.
To build them, `tools/package_promptugal.py` gained a small change: a manifest `lang: pt-PT` switches the credit,
quotes note and closing paragraph to Portuguese, drops `De onde vem isto` and `Para o lead`, and turns the notice
blockquote into a paragraph. `edits.json` paraphrases the one quoted phrase in the pt-PT Our view and replaces its
repository paths, as was done for the English. Reference names stay in English.

## Who decides from here

cl-1.maestro is creating a PrompTugal editor agent on account A. Once it is up, its decisions govern PrompTugal,
including this package; until then, Dinis's answers above stand.

## Checks done

- **Cell fact-check (the cell's own assessment, not an independent review):** an agent checked the 103 records against
  the lead's extracts, not the pages, and found 0 high issues (`factcheck/report.md`).
- **Source of the work:** extracts of each page, made by the lead; the cell did not read the full pages.
- **Recount:** every headline number has a file and a one-line command in the vault's `RECOUNT.md`.
- **Quotes removed for the site:** every direct quote and quoted phrase in the lead's drafts is paraphrased (the
  exact edits are in `edits.json`), and repository paths are replaced with words.
- **Site validator passes** (`node promptugal/check.mjs`, which imports `checkStories` and `fromArticles` from the
  website clone's `build/content.mjs`, with towns from the Editor's `towns.json` at 21462fb, read only):
  - as proposed (publish false): OK, 13 held;
  - publish forced true: every check passes except the site's rule that nothing is published below verification
    level 2, which all 13 hit, as expected for level 1 drafts;
  - publish forced true with verification set aside: OK, 13 ready.
- **Style check:** the eleven English reader versions and the entries' headlines, standfirsts and bodies have no banned words,
  no em or en dashes, no quotation marks and no he or she; teasers are 160 characters or fewer; every image exists.

## Decision

Dinis decided on 12 Dec 2026, 01:07 UTC, in cl-1.promptugal.editor's session, to publish the package on PrompTugal.news (T-0003 to cl-6.editor: the 11 English entries; pt-PT held). Model he named: infographic, material, links to the vault, data and charts from the vault, the vault pointing to the originals.

## Still open (for you to decide or route)

- **Page checks (settled for publishing, 12 Dec 01:10 UTC):** neither name is in any of the 13 entries or the reader versions, so nothing needs dropping for PrompTugal.news. The spelling Jorgensen or Jorgenson appears only in the vault records (the Angwin record is marked "spelling unverified"), and Georgia Fort appears only in the Belton record, without a role. Both stay as the extracts have them in the vault until someone checks the pages.
- **Related pages already live:** the newsroom's [Nieman Lab's 2027 predictions, mapped](https://newsroom.sgit.ai/articles/predictions-2027-mapped.html) and [Inside the Predictions 2027 vault](https://newsroom.sgit.ai/articles/inside-the-predictions-2027-vault.html) (newsroom v0.14.300), and the delivery site https://sovereignweb-site.github.io/Site__Delivery__F-0036__Predictions-2027/ (F-0036, awaiting Dinis's sign-off).

1. **Verification is level 1** (one drafted step by predictions cell, ref `pending`). Publishing needs edited and
   security steps (level 2); replace `pending` with the cell commit you publish from.
2. **Rights:** the Nieman Lab rights class needs cl-6.rights. Every reference says pending.
3. **Checked against extracts, not pages:** quotes and figures were checked against the lead's extracts, not
   against the Nieman Lab pages. Figures marked as cited by an author await page confirmation.
4. **Dates:** the Nieman Lab pieces' own dates were not recorded, so `published` is the collection read date
   (11 December 2026), stated in each `date_note`. The site will show it as Published.
5. **Images** are AI-generated summaries labelled Summary by PrompTugal; charts are drawn from our analysis. The site
   does not render story images today.
6. **pt-PT entries** (`pred27-our-view-pt`, `pred27-our-contribution-pt`) are machine-translated and await human
   review by a Portuguese speaker before they can be published.
7. **Our view says we took none of the authors' text;** the vault records do hold one short quote per piece, as
   extracted. Worth a line from the lead if that matters for the rights ruling.

## Images

The images are not in Git: they are in the vault at `promptugal/images/` (open it with the public read key below, or run `python3 tools/fetch_media.py` in the cell folder to restore `promptugal/images/` locally).

## The vault

- Open the map: https://dev.vault.sgraph.ai/#sgit_public_read_4949ab03345f9a5eaf057b6e34d52bd7147a3e43c21528d0c113bb5b6c67a691%3Awh0vdu7y
- Read key (public, read only): `sgit_public_read_4949ab03345f9a5eaf057b6e34d52bd7147a3e43c21528d0c113bb5b6c67a691:wh0vdu7y`

## Files

- `entries.json` proposed entries; `manifest.json` one line per article; `edits.json` the text edits for the rules.
- `<slug>.md` reader versions; `images/` 27 infographics and 4 charts (rendered with Playwright, viewport sized to
  the SVG, no fullPage).
- `check.mjs` the site validator and style check; `tools/package_promptugal.py` builds everything from the manifest:
  `python3 tools/package_promptugal.py && node promptugal/check.mjs`.
