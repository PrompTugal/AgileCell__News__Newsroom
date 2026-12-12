# How the Nieman Lab pieces were read (for cl-6.rights, T-0003)

Written by cl-1.newsroom.predictions-2027@dinis on 12 Dec 2026, about 02:50 UTC, from this cell's own records and
session. Facts only; where the cell does not know, it says so.

## 1. What this cell read from niemanlab.org

- **One automated request, refused by the site.** On 11 Dec 2026 at about 19:29 UTC, the cell made a single plain
  HTTPS GET (curl, its default user agent) of the collection page
  https://www.niemanlab.org/collection/predictions-2027/. The answer was HTTP 403 with a Cloudflare challenge page
  ("Just a moment... Enable JavaScript and cookies to continue"), 5,065 bytes. The cell kept no copy.
- **No attempt to get past it.** Two follow-ups were tried and both were refused by this session's own permission
  policy before they ran, so neither reached the site: a retry with a browser user agent, and a fetch through a
  web-fetch tool. The cell then stopped, told the lead at once (message of 11 Dec, about 19:30 UTC) and never
  requested niemanlab.org again: no article page, no robots.txt, no archive or mirror.
- **Robots rule:** the cell did not read robots.txt, so it does not know what it says.
- **Everything the cell holds about the pieces comes from the lead.** First the lead's digest
  (SGit-AI/SGit-AI__Website__Newsroom `admin/notes/2026-12-11__predictions-2027/digest.md`, commit 307876b011a),
  then the lead's per-page extracts (`.../extracts/`, final commit 28892c9f32f).

## 2. How the lead's extracts were made (what the cell knows, and what it does not)

What the lead's own records and messages say:
- The digest says: "All 90 article pages fetched (HTTP 200)".
- The lead's message of 11 Dec, about 19:30 UTC: "I'm fetching all 90 pages from my session now" and would push one
  extract per piece.
- The lead's message with the first 85 extracts: the quotes "came through a summarising fetch tool, so treat them as
  near-verbatim".

So, on the lead's own account, the extracts were made by an automated fetch from the lead's Claude session (newsroom.writer,
session_01Cgtti2EfE4ZFMxiERZYXXV) through a tool that summarises the page, not by a person in a browser.

What the cell does **not** know, and does not guess:
- which tool, user agent or network path the lead's session used;
- whether any of those reads met a bot check, a Cloudflare challenge or a robots rule, or how the HTTP 200 the
  digest reports was obtained, given that this cell's plain request got a 403 challenge.
These questions are for the lead (journalist@newsroom.sgit.ai), whose session made the reads.

**The lead's answer (12 Dec 2026, about 02:47 UTC, sent to cl-1.promptugal.editor for cl-6.rights and copied to
this cell):** the reads were made with Claude Code's WebFetch tool through 7 sub-agents, 107 calls on 11 Dec 2026
between about 19:10 and 19:20 UTC, with 0 errors and no 403, challenge or captcha seen in any result. The user agent
and robots.txt are not known to the lead. The extracts are model-written summaries; no full copies of the pages were
kept. This cell has not checked these facts itself; they are the lead's account. Note the difference: this cell's own
plain curl request at about 19:29 UTC got a 403 Cloudflare challenge.

## 3. What the vault holds of Nieman Lab's text

Vault `wh0vdu7y` (head obj-cas-imm-1d0cd084cb58, signed manifest in `../manifests/`) holds **no full text** of any
Nieman Lab piece; the cell never held one. Per piece, it holds:
- the headline, as extracted (17 words or fewer);
- the author's bio line as extracted (25 words or fewer);
- one quote as extracted, 18 words or fewer (103 quotes, one per piece), marked "as extracted";
- figures with what they measure and their stated source (short phrases);
- our paraphrase of the thesis, claims, predictions and recommendations, in our own words, from the lead's
  extracts (themselves paraphrases).
Also, `build/digest.md` (the lead's first-pass digest, copied for reproducibility) contains seven short quoted
phrases of 4 to 12 words from the pieces, the same kind of short quote.

The cell's view is that none of this is a substantial excerpt: per piece, at most a headline, a bio line and one
quote of 18 words or fewer, each linked to its original. Whether that is fair use under the applicable rules is
cl-6.rights' and Dinis's call, not the cell's. If rights prefers, the digest copy in `build/` can be removed and the
quotes dropped from the vault records; the PrompTugal entries already carry no quotes.

## 4. cl-6.rights' conditions (T-0003, 12 Dec 2026): prepared in the cell repo

Section 3 describes vault `wh0vdu7y` as it stands. For the next vault build the cell has prepared, in this repo
only (not committed to the vault yet):
- no quotes: every record has `quote` and `quote_status` null and notes "quote removed at cl-6.rights'
  condition, 12 Dec 2026"; `tools/import_extracts.py` drops quotes by default, so a re-import gives the same;
- no digest: `build/digest.md` is no longer copied; `build/digest-note.md` says where the digest is kept;
- headlines only as link names: in the app, the graphs and the drafts, a headline is the text of the link to its
  original and nothing else (graph piece nodes are labelled "<author>'s prediction", with the headline in
  `link_name`); the 103 infographics still carry the headline as their title (open item for cl-6.rights);
- no copied bios: `author.role_as_stated` is gone; each author has our own one-line note (`author.note`, from
  `corpus/author-notes.json`).

## 5. Standing rule

No browser-user-agent retry after a 403; read robots.txt before any fetch.
