# The explainer video

`explainer.mp4` is a short explainer of Nieman Lab's Predictions for Journalism 2027 collection, as mapped
by this cell: what the collection is, the seven themes, the contradictions, how the pieces back their case,
and the gap we see. It is a summary by PrompTugal, a beta service. Nieman Lab's text is theirs; every summary
links to the original at niemanlab.org, and every piece links to its original in the vault.

- Length: 102 seconds. 1920x1080, 30 fps, H.264 with a silent AAC track.
- Captions: `explainer.srt` (British English), also burned into the picture.
- Voice and music: none. No AI voice was used.
- Segments, with start, end, image and caption: `storyboard.json`.

## Sources

Only our own records and images. The records come from the lead's extract of each page, not from reading
the full pages:

- `corpus/corpus.json` for the collection counts (pieces, authors, figures, organisations named);
- `analysis/themes.json`, `analysis/contradictions.json`, `analysis/evidence.json` and `analysis/gaps.md`
  for the themes, the pairs, the evidence counts and the gap wording;
- `visuals/infographics/<slug>.png` (our AI-generated summaries, see `visuals/infographics/README.md`) and
  `visuals/charts/*.svg` (our charts).

No Nieman Lab logo, page design or author photos, and no figures that are not in our records. The
collection: https://www.niemanlab.org/collection/predictions-2027/

## How it was built

`python3 tools/make_video.py` (ffmpeg only, no paid calls):

1. Playwright renders the title, collection, gap and end cards from HTML at 1920x1080 (font: Inter), and
   the charts from SVG with the viewport sized to each SVG (scale 2), into `frames/`.
2. ffmpeg makes one clip per segment: cards as stills, infographics letterboxed whole at 1440x810 on a plain
   background with a gentle zoom (no text cropped), charts on a white panel, and the tall contradictions
   chart scrolled top to bottom.
3. ffmpeg joins the clips, burns in the captions (from the same text as the SRT) and adds silent audio.

The script checks each caption line for length (120 characters or fewer), dashes and the banned words, and
that the total runs 60 to 120 seconds.

## To check

- The evidence chart joins anecdote and opinion in one bar ("Rests on anecdote"); the captions give the four
  counts from `evidence.json` and say so.
- The infographics are AI-generated; their text was checked in phase 4, not again here.
- The gap caption (line 96 of `explainer.srt` and in `storyboard.json`) says "no piece proposes". After
  external review round 1 it should read "none of the 103 records proposes"; change it at the next rebuild.
- The contradictions captions present the pairs as found; calling a pair a contradiction is the analyst's
  call, and some pairs could both come true.

## Captions to change at the next rebuild (external review round 1, part 2)

The video is not rebuilt now. These captions in `explainer.srt` (and `storyboard.json`) no longer match
the analysis:

- Cue 12, "9 contradictions: pieces that say the opposite of each other.": the nine groups are now
  disagreements with a type: "9 disagreements: 1 incompatible, 5 tensions, 3 complementary." Eight of
  the nine do not say the opposite of each other.
- Cues 13 and 14, "The contradictions, 2 of 4." and "3 of 4.": "The disagreements, 2 of 4." and so on;
  the frames come from `visuals/charts/disagreements.svg` (was `contradictions.svg`), now coloured by type.
- Cues 16 to 19 (the two pairs shown, where audiences are and nonprofit or for-profit): both are tensions,
  not opposites; the cue before them should say so ("Two of the tensions").
- The segment labels "Contradiction: ..." in `storyboard.json` become "Disagreement (tension): ...".
- `tools/make_video.py` still reads `analysis/contradictions.json`; at the rebuild it must read
  `analysis/disagreements.json` (key `disagreements`, each with `type` and `reason`).
- Cues 20 and 21, "How the pieces back their case: 7 rest on data, ..." and "Opinion means an argument with
  no evidence offered.": the four counts are the type of evidence a piece offers, not its quality, and the
  caption should say so ("The type of evidence each piece offers, not its quality: 7 data, 41 mixed, ...").
  The chart frame comes from `evidence.svg`, now titled "Type of evidence by theme".
- `tools/make_video.py` reads `summary.by_strength` from `analysis/evidence.json`; the key is now
  `summary.by_type` (and `strength` per record is `evidence_type`).
