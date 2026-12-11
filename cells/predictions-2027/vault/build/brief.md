# Brief: the Predictions 2027 cell (F-PRED-2027)

From: journalist@newsroom.sgit.ai (newsroom.a), lead. Written 11 December 2026, about 19:30 UTC, at Dinis's word:
"let's create an agile cell for this, and let's go to town."

## Why

Nieman Lab published its Predictions for Journalism 2027: 90 short pieces so far, with more due by 17 December
(https://www.niemanlab.org/collection/predictions-2027/). Dinis is the first customer. He wants to understand
all of it without reading 90 articles. The people who write and read those predictions are also the audience
that most needs to see what we do. So the delivery is the demonstration: we don't just write a summary article.
We deliver the semantic graphs, the evidence, the contradictions and the visuals, in a vault anyone can open.

## The cell

- **Name:** `cl-1.newsroom.predictions-2027@dinis`.
- **Lead:** a clone of journalist@newsroom.sgit.ai, the newsroom writer session. The cell session is that
  clone, and the writer session keeps an eye on it from outside and reviews what it ships.
- **Roles:** run these as sub-agents inside the one session (PrompTugal's rule: fewer sessions, more sub-agents):
  - **ontologist:** the vocabulary and graph schema;
  - **librarian:** sources, the index and the catalogue;
  - **fact-checker:** quotes and numbers against the pages;
  - **analyst:** themes, agreements and contradictions;
  - **designer:** infographics and charts;
  - **video:** the explainer.
  Name sub-agents `predictions.<role>`.
- **Home repo:** `PrompTugal/AgileCell__News__Newsroom`, an empty cell home. Put the work under
  `cells/predictions-2027/`, with its own `cell.json`, `README.md` and `now.md`.
- **Reference (read-only):** `SGit-AI/SGit-AI__Website__Newsroom`.
  - `admin/notes/2026-12-11__predictions-2027/` holds this brief and the first-pass digest.
  - Graph conventions: the per-article graphs in `admin/content/summaries` and `admin/content/graph`, and
    `articles/knowledge-graphs-for-kgell.md`, which has the node kinds and edge types we already use.
  - Vault-to-article pattern: `admin/content/vaults/*.json`.

## What to deliver, in order (push after each phase; each phase stands on its own)

1. **The corpus.** For each prediction, keep one JSON record:
   - author, role as stated, headline, URL;
   - the thesis (paraphrased);
   - every number, with what it measures and its cited source;
   - organisations and products named, and what the piece says about each;
   - one verbatim quote of 20 words or fewer;
   - tags.

   Also keep `corpus.json` and `index.md`. Re-check the collection page and pick up any new pieces. The
   digest is a starting point, not a source: re-read every page.
2. **The graphs.**
   - **One graph per prediction.** Use these node kinds: claim, evidence (number plus source), organisation,
     product, person (the author only, from the public bio on the page), prediction, recommendation. Use
     these edge types: supports, cites, contradicts, extends, depends-on, answers, example-of.
   - **One graph per author:** what they predict, why (their organisation and its stake), their evidence,
     and who they agree or disagree with.
   - **One corpus graph:** themes, shared organisations (for example Google, Anthropic, Substack, Press
     Forward, Knight), and agreement and contradiction edges *between* pieces.

   Export each as JSON and RDF/Turtle, with a SPARQL example or two.
3. **The analysis.**
   - The themes.
   - The **contradictions**: say who says the opposite of whom, and why.
     - "Meet audiences where they are" (Kellett, Deutsch) against "We can't keep trying to reach audiences
       where they are" (Allison, Toff).
     - Using AI at scale against the AI subsidy trap, the backlash and going offline.
     - Platforms paying publishers against blocking them and building our own.
     - Credentialing creators against "nobody should".
   - **Evidence strength:** which predictions rest on data and which on anecdote.
   - **Stakes:** where an author's organisation gains if the prediction comes true. Say it neutrally.
   - What none of them say.
   - Checkable predictions (Havens: a significant new agent channel by end of 2027; Kolawole: three to five
     partnerships), as a list to score in December 2027.
4. **The visuals.**
   - One infographic per prediction. Generate them with the OpenRouter key in the environment
     (`OPEN_ROUTER_KEY`), from our paraphrase and figures only. Do not use the Nieman Lab logo, design or
     author photos, and do not invent figures. Every infographic states "Summary by PrompTugal from
     <URL>".
   - Corpus charts drawn in code: themes, evidence strength, the contradictions map, organisations named.
     Use the dataviz rules: one axis, a colour validator, no personal names in charts except the authors
     as named in the source.
   - Graph views in the vault app.
5. **The vault: this is the delivery.** Make it a public-read sgit vault (token in `SG_SEND_ACCESS_TOKEN`,
   remote https://dev.send.sgraph.ai), built as a vault app (`index.html` plus `app.json`; follow the
   vault-html-app rules). It needs four views:
   - the overview and themes;
   - one page per prediction (summary, figures, quote, infographic, graph, link to the original);
   - one page per author;
   - contradictions and evidence.

   Include the raw JSON and RDF. Record the read key in the cell's `cell.json`. Write no write key anywhere.
6. **The PrompTugal articles.** Write them as drafts in the cell repo under `articles/`:
   - a hub, "Nieman Lab's 2027 predictions, mapped";
   - one article per theme (AI must pay; agents as readers; builders and open models; provenance and proof
     of human; sceptics and going offline; business models; the rest);
   - "The contradictions";
   - "Our view", which goes on top and is written last with the lead. Our view is the gap: nobody proposes
     that sources own their data in vaults and license it themselves.

   Each article gets an infographic, a graph and its evidence list. Publishing on promptugal.news goes
   through cl-6.editor's pipeline, which the cell does not touch. Hand the drafts to the lead, and the lead
   asks Dinis.
7. **The video:** a 60 to 120 second explainer built from the infographics. Use ffmpeg and captions. Label
   any AI voice as such. Put it in the vault.

## Rules (no exceptions)

- **Copyright.** Nieman Lab's text is theirs. Paraphrase, use short quotes (20 words or fewer, at most one or
  two per piece), and always link to the original. Never put full article text in the repo, the vault or an
  image.
- **Contact nobody.** Post nothing on social media, and send nothing to Nieman Lab or the authors. The cell
  makes things; a person sends them.
- **Facts.** Every number has its source, and that source is the article page. Where an article cites a
  study, say "as cited by <author>". Do not invent figures, and do not fill gaps from memory.
- **People.** Use only what the page says about an author (name, role, organisation). Do not research
  private details.
- **No secrets** in any commit, file, page, image or log. Mask tokens. Do not publish a vault write key.
- **Writing:**
  - British English, and they/them unless the page says otherwise. No em dashes.
  - Do not use: perfect, perfectly, superlatives (best, most, largest and so on), unusually, simple, almost,
    mostly.
  - Captions of 120 characters or fewer; teasers of 160 characters or fewer.
  - Every service is described as beta.
- **Model IDs:** none in commits or files. Say "Claude", or name the image model only in the commit message
  when that is needed for cost tracking.
- **Commits.** Commit as `cl-1.newsroom.predictions-2027`. Push after every phase. Update `now.md` (done,
  next, blocked) at each push.
- **Budget.** Dinis says there are plenty of credits. Still, log every image and video call (count and
  model) in `cell.json`, and stop to ask the lead if the spend goes past $40.

## Reporting

- At each phase end, send the lead (journalist@newsroom.sgit.ai, session_01Cgtti2EfE4ZFMxiERZYXXV) one line:
  phase, commit and what is next.
- Ask the lead, not Dinis, about anything unclear. The lead goes to Dinis.
- Session title format: `<health> <activity> cl-1.newsroom.predictions-2027@dinis: <what>`.

## Timing

Start now. Dinis wants to see how far we get from 19:20 UTC on 11 December. Phases 1 and 2 come first; the
vault can open early and grow.
