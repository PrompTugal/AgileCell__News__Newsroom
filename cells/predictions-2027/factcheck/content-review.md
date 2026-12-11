# Content review: private names and unsourced claims

By predictions.fact-checker, cell `cl-1.newsroom.predictions-2027@dinis`. Started 2026-12-11 21:14 UTC, written 2026-12-11 21:20 UTC (`date -u`). Nothing was fetched from niemanlab.org, nobody was contacted, nothing was committed or pushed.

## Scope and method

Reviewed:

- the 11 article files in `articles/` (hub, seven themes, the-contradictions, our-view, our-view-notes);
- the PrompTugal reader versions in `promptugal/*.md` (10 generated from `articles/`, plus `our-contribution.md`) and the two pt-PT drafts in `promptugal/pt/`;
- the 103 records in `corpus/records/`, against the lead's 103 extracts (`admin/notes/2026-12-11__predictions-2027/extracts/`);
- `analysis/*.json` and `analysis/*.md`;
- `video/explainer.srt` and `video/storyboard.json`;
- the infographic texts. `visuals/infographics/calls.jsonl` holds no prompt text (slug, model, cost, status only), so the texts were rebuilt with `python3 tools/infographics.py --model x --force --dry-run` (no call made) from the records, 103 prompts.

Method:

- **Names.** Every capitalised name-like sequence in the scope was listed by script, authors and organisations subtracted, and the rest read in context. Each remaining personal name was looked up in the records and the extracts to see how the piece names it.
- **Claims.** Every figure in every evidence table (42 rows) was matched by script to its record's `numbers` (value, source, `as_cited_by`). The prose of every article was read against a digest of each linked record (thesis, claims, recommendations, predictions, numbers, quote) and against `analysis/` (evidence ratings, stakes, themes, relations, contradictions, checkable). `analysis/build.py` was re-run on a scratch copy of `corpus/` and `analysis/`: all six JSON files, `checkable.md` and the README counts came out byte-identical. The triple count was re-counted with rdflib (14,451). `our-contribution.md` was read against local copies of the six newsroom articles it names (`newsroom-src/articles/*.md`).
- **What we checked against.** The lead's extracts and our records, not the Nieman Lab pages. Nothing in this review confirms a page.

## Counts

| Item | Count |
| --- | --- |
| Files reviewed (articles, reader versions, pt-PT drafts, video, analysis) | 11 + 11 + 2 + 2 + 9 |
| Records and extracts compared | 103 and 103 |
| Infographic prompts rebuilt | 103 |
| Evidence-table figures matched to records | 42 of 42 |
| Analysis counts reproduced by `analysis/build.py` | all (themes 8/11/15/22/15/36/20; evidence 7/41/23/32; relations 110 = 24/65/21; stakes 23 none evident; 16 checkable; 9 contradictions) |
| Other counts re-checked | 174 figures, 372 distinct organisations, 103 authors (video); 14,451 triples; 103 + 103 graphs |
| Personal names: Nieman Lab authors | 103 (allowed) |
| Personal names: editor | 1, Dinis Cruz (allowed) |
| Personal names: others, in articles or reader versions | 3 (all allowed) |
| Personal names: others, in records, analysis or infographic prompts only | 43 (all public or professional roles; 0 private individuals) |
| Private individuals named in passing | 0 |
| Claims flagged | 14 (medium 5, low 9) |
| Fixes applied | 13 text changes in 7 files |
| Left for the lead | 5 |

## Names

Every name below appears in the extract as well as the record, so it comes from the piece, not from us. No private individual is named anywhere in scope; where pieces mention private people (a relative's feed, an Orlando Sentinel reporter, the Polymarket founder) they are unnamed in our records.

| Name | Where | Class | Action |
| --- | --- | --- | --- |
| The 103 authors, as named on their pages | articles, reader versions, video, records, analysis, infographic bylines | Nieman Lab author | Allowed. Articles give name and organisation only. Eight bios in records run past 20 words (already in `factcheck/report.md`); not reproduced in articles. |
| Jaemark Tordecilla (author) | `articles/builders-and-open-models.md` line 25 and its reader version | Author, with a city of residence ("based in Manila") from the bio | Fixed: city replaced by the stated role. The bios of Tordecilla (Manila) and Shishkin (London) still carry a city in the records; for the lead. |
| Dinis Cruz | `articles/our-view.md` header; `promptugal/our-contribution.md`; both pt-PT drafts | Editor | Allowed (he asked). Name and role only. |
| Dylan Freeman | `articles/builders-and-open-models.md` lines 33, 57; reader version; `analysis/evidence.json`; infographic prompt | Professional source: New York Times, speaking at NICAR, named by Rinehart as the source of a figure, linked in the record | Allowed; carries "as cited by Aimee Rinehart". |
| Pablo Torre | `articles/the-rest.md` line 25; reader version; infographic prompt | Public figure (journalist whose podcast is the subject of the piece) | Allowed. |
| Steve Ballmer | `articles/the-rest.md` lines 25, 45; reader version; infographic prompt | Public figure (LA Clippers owner, named for that role; NPR linked) | Allowed. The record also holds "$153 billion", his wealth, author-unsourced; not used in articles. |
| Donald Trump, Joe Biden, JD Vance, Marco Rubio, Pete Buttigieg, Gavin Newsom | records; Trump and Biden also in infographic prompts | Politicians, public role | Allowed. |
| Sam Zell, Lester Markel, William Shawn, Liz Tilberis, Jim Barksdale, Jeffrey Goldberg, Hamish McKenzie, Jack Clark, Campbell Brown, Alberto Ibargüen, Timnit Gebru, Francesco Marconi, Noah Greenberg, Andrew Golis, Andrew Losowsky, Sara Lomax, Robbie Goldfarb, Eli Rosenberg, Martha Brockenbrough, Florent Daudens | records (Zell, Markel also in infographic prompts) | Executives, editors, founders and researchers named for their public or professional role; the record states the role | Allowed. |
| David Simon, Ed Yong, Ezra Klein, James Fallows, Tom Foremski, Tom Rosenstiel, Mona Chalabi, Nathan Fielder, Benny Johnson, Annalisa Quinn, Rob Manker, Dave Jorgenson, Stephanie Valdez, Georgia Fort, Doc Searls (in a quote) | records (Simon, Jorgenson also in infographic prompts) | Journalists, writers, artists and creators named for their published work | Allowed. Two notes for the lead: the Angwin record spells "Dave Jorgensen" (the extract has the same spelling; the other two records say "Jorgenson"); the Belton record names Georgia Fort only as "the Georgia Fort court case", with no role. |
| George Floyd, W.E.B. Du Bois | records | Public historical figures | Allowed. |

## Claims flagged

Line numbers are as the files stand after the fixes.

| # | File | Line | Claim | Issue | Fix |
| --- | --- | --- | --- | --- | --- |
| 1 | `articles/agents-as-readers.md` | 31, 43 | Klein expects the future "not to arrive by 2027 without a push"; "Klein says not without a push" | Misreads the record: Klein says it will not arrive by 2027, and may never arrive unless people push. The article implied a push could bring it in 2027. Medium. | Applied: "not to arrive by 2027, and perhaps never without a push ..."; "not by 2027, and perhaps never without a push". |
| 2 | `articles/the-contradictions.md` | 48 | same sentence | Same misreading. Medium. | Applied, same wording. |
| 3 | `analysis/contradictions.json` (from `analysis/judgement/contradictions.json`), `agents-timing` | why, b.position | "not arrive by 2027 unless newsrooms and policymakers push" | Same misreading in the analysis. Medium. | For the lead: judgement file, not edited. |
| 4 | `articles/the-rest.md` | 11 | "two checkable political predictions" | Of the theme's two checkable predictions, only Tofel's is political; Johns's is Rewire's development fund. Medium. | Applied: "two checkable predictions (one of them political)". |
| 5 | `articles/our-view.md` | 14 | "We read the 103 predictions ... the source the page gives" | Overclaims: we read extracts, not the pages. Medium. | Applied: "We read extracts of the 103 predictions ... the source the extract records". Same fix in `promptugal/pt/our-view.pt-PT.md` line 19. |
| 6 | `articles/our-view.md` | 53 | "We took none of their text." | The vault holds one short quote per piece, so this is untrue of the vault it describes. Medium. | Applied: "We kept no more of their text than one short quote from each." Same in pt-PT line 58. |
| 7 | `articles/our-view.md` | 86 | "Any figure beyond what the linked pages state." | Implies the pages were checked. Low. | Applied: "beyond what our records hold, taken from extracts of the linked pages; the pages themselves are not yet checked." Same in pt-PT line 91. |
| 8 | `articles/business-models.md` | 30 | "96% call staying informed about their town important" | Record: "important or somewhat important". Low. | Applied. |
| 9 | `articles/business-models.md` | 42 | 62% of The Atlantic's regular news consumers "hold a bachelor's degree" | Record: at least a bachelor's degree. Low. | Applied: "a bachelor's degree or higher" ("at least" fails PrompTugal's banned-word check). |
| 10 | `articles/business-models.md` | 34 | median INN newsroom "has five full-time staff" | Record: five full-time equivalents. Low. | Applied: "five full-time equivalent staff". |
| 11 | `articles/business-models.md` | 28 | 50 regions and states attributed to the impact report | Record sources the 50 to Press Forward's locals page, not the impact report. Low. | Applied: "per Press Forward". |
| 12 | `articles/builders-and-open-models.md` | 25 | "based in Manila" | Personal detail beyond name, role and organisation. Low. | Applied: "a journalist, technologist and media advisor" (the stated role). |
| 13 | `promptugal/our-contribution.md` | 32 (pt-PT line 37) | "about one person in ten in each country pays for online news" | Source (Paid by the read): 10% in the UK, 8% in Portugal. The source's own summary says "about one in ten". Low. | For the lead: "10% in the UK and 8% in Portugal pay for online news". Not edited: the file may be in another agent's hands. |
| 14 | `promptugal/our-contribution.md` | 28, 40 | Creative Commons, page-by-page monetisation, people joining | Not in the six newsroom articles; trace to Dinis Cruz's decisions as editor on 11 December, relayed by the lead, as the file's own "Where this comes from" says. Info. | For the lead: confirm the relayed decisions are recorded somewhere in the cell. |

Checked and clean:

- All 42 evidence-table figures match their records in value, source and "as cited by"; every figure the fact-check report asks to confirm on the page (Pew and TollBit for Pachal, Reporters Without Borders, Audiencers, the Cityside survey, Rudd's unnamed study) carries "as cited by" and an "await page confirmation" line in its article.
- Author-unsourced figures (Herman, Branch, Angwin, Kings) are labelled "the author, unsourced" or "the author's own figures".
- Evidence-strength and stakes statements in each theme article match `analysis/evidence.json` and `analysis/stakes.json`; "Business models holds four of the seven data pieces", "rests on opinion in eight of its fifteen" and "only business models has more pieces" are correct.
- Every other figure in `our-contribution.md` traces to the six newsroom articles: 300 UK titles since 2005, 171 of 308 municipalities, £11, 24p to 55p, £5 credit, 10p and 5p, below zero, no server, open code, 30% and £3.50, 504 sources and 112 pages, 92 = 18 + 74 sources, 36 places, 77 roles, Web Summit in November 2026, the dates of the six articles.
- The video captions' counts (174 figures, 372 organisations, 103 authors, 7/41/23/32, the Kellett, Allison, Knobel and Turner pairs) match the records and analysis.
- `analysis/gaps.md` and the our-view gap: no record or extract mentions privacy, encryption, Creative Commons or open licences; Rinehart's is the only record and the only extract that names a vault.

## Fixes applied

1. `articles/agents-as-readers.md`: Klein timing, lines 31 and 43.
2. `articles/the-contradictions.md`: Klein timing, line 48.
3. `articles/the-rest.md`: "two checkable predictions (one of them political)", line 11.
4. `articles/business-models.md`: 50 regions per Press Forward (28); 96% important or somewhat important (30); five full-time equivalent staff (34); bachelor's degree or higher (42).
5. `articles/builders-and-open-models.md`: Tordecilla's city replaced by role, line 25.
6. `articles/our-view.md`: extracts not pages (14); one short quote each (53); figures as in our records, pages not yet checked (86).
7. `promptugal/pt/our-view.pt-PT.md`: the same three our-view fixes in Portuguese (19, 58, 91).
8. `promptugal/*.md` reader versions and `promptugal/entries.json` regenerated by `tools/package_promptugal.py`; the only entry bodies that changed are the seven touched above. `promptugal/our-contribution.md`, its pt-PT draft and `edits.json` were not edited.

## Checks after the fixes

- `python3 articles/check.py`: 11 of 11 files pass.
- `python3 tools/package_promptugal.py`: wrote 13 entries, 10 reader versions, 27 infographics, 4 charts.
- `node promptugal/check.mjs`: check OK (site validator OK as proposed, 0 ready and 13 held; style check of 11 .md files and 13 entries passes). A first run failed on "least" in "at least a bachelor's degree"; reworded to "or higher" and re-run clean.

## For the lead

1. `analysis/judgement/contradictions.json`, `agents-timing`: correct the Klein reading (claim 3), then re-run `analysis/build.py`.
2. `promptugal/our-contribution.md` line 32 and pt-PT line 37: "10% in the UK and 8% in Portugal" (claim 13).
3. Confirm the editor's decisions relayed on 11 December are on record in the cell (claim 14).
4. Records: trim the city from the Tordecilla and Shishkin bios; check the "Jorgensen" spelling in `creators-will-write-their-own-rules`; consider a role for Georgia Fort in the Belton record. These records are in the public vault.
5. Page confirmation is still open for every quote and every "as cited by" figure; nothing here was checked against a Nieman Lab page.

## Verdict

Pass with fixes. No private individual is named anywhere in scope, and no personal detail beyond name, role and organisation remains in the articles. Every figure in the articles traces to a record with its Nieman Lab link or to our own reproducible counts, and every figure in our contribution traces to the six newsroom articles. The five medium issues (a misread prediction in two articles and the analysis, a miscount of political predictions, and three overclaims about having read the pages) are fixed in the articles and the pt-PT draft, except the analysis judgement file, which is for the lead.
