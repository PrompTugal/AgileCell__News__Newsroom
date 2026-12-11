# Reviews of this work

External reviews of the Predictions 2027 map, kept as vault objects next to what they reviewed, with the
newsroom's answers and how the cell answered. A beta service by PrompTugal.

## Source

The review records and the newsroom's answers live in the SGit newsroom repository,
`SGit-AI/SGit-AI__Website__Newsroom`, under `admin/content/articles/reviews/predictions-2027-mapped/`
(reviews of the newsroom article "Predictions 2027, mapped"). They are copied here unchanged by
`tools/fetch_reviews.py` in the cell, which reads them at a pinned commit with `git show` and writes that
commit to `source.json` beside them. `source.json` is the record of which commit the files here come from.

Public copies: <https://newsroom.sgit.ai/reviews/>, once newsroom site v0.14.303 is live.

**Status on 11 December 2026:** the folder was not yet on the newsroom's `dev` branch (checked at commit
`75a2b7c82e1664d3083d2ff8d36a22a3ae4f1f03`, site v0.14.302), so no review files are here yet and there is
no `source.json`. When it lands, run in the cell:

```
git -C <newsroom clone> fetch -q origin dev
python3 tools/fetch_reviews.py --repo <newsroom clone> --ref origin/dev
python3 tools/build_vault.py <vault working tree> --charts
```

## How the cell answered

External review round 1 came in two parts, relayed by the lead.

- **Part 1**, commit `970c73f` in `PrompTugal/AgileCell__News__Newsroom` (branch `dev`): the gap stated as
  "none of the 103 records"; records made from the lead's extracts, not the full pages; the fact-check
  described as the cell's own assessment, not an independent review; "contradicts" as the analyst's call;
  `RECOUNT.md`, a recount command for every headline number.
- **Part 2**, five commits on `dev`, one per data ask:
  - `bdbbffb`: relations ontology. `contradicts` split into incompatible (both cannot be true), tension
    (can coexist) and complementary (can help each other); the 24 edges and nine groups re-adjudicated
    from the records (edges 1, 17, 6; groups 1, 5, 3), each with a one-line reason, the old label kept as
    provenance; "contradictions" become "disagreements".
  - `c4cfcec`: `evidence_strength` renamed `evidence_type`, the type of evidence a piece offers, not a
    measure of its quality.
  - `47f4552`: the 16 checkable predictions frozen before any result: criterion, deadline and evidence
    allowed, with our operationalisation marked; sha256 in `analysis/README.md` and `RECOUNT.md`.
  - `a2d3274`: `build/`, pinned sources, tool versions, the brief, the digest and the prompts.
  - the commit that added this folder (see `git log -- cells/predictions-2027/vault/reviews` in the cell).
- Our view is the lead's text; the lines it would need are in the cell's
  `factcheck/review-round-1-our-view.md` (Part 1 and Part 2), for the lead to apply.
