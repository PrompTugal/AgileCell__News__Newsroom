# The explainer video

`explainer.mp4` is a short explainer of Nieman Lab's Predictions for Journalism 2027 collection, as mapped
by this cell: what the collection is, the seven themes, the disagreements, the type of evidence the pieces
offer, and the gap we see. It is a summary by PrompTugal, a beta service. Nieman Lab's text is theirs; every summary
links to the original at niemanlab.org, and every piece links to its original in the vault.

- Length: 102 seconds. 1920x1080, 30 fps, H.264 with a silent AAC track.
- Captions: `explainer.srt` (British English), also burned into the picture.
- Voice and music: none. No AI voice was used.
- Segments, with start, end, image and caption: `storyboard.json`.

## Sources

Only our own records and images. The records come from the lead's extract of each page, not from reading
the full pages:

- `corpus/corpus.json` for the collection counts (pieces, authors, figures, organisations named);
- `analysis/themes.json`, `analysis/disagreements.json`, `analysis/evidence.json` and `analysis/gaps.md`
  for the themes, the disagreements, the evidence counts and the gap wording;
- `visuals/infographics/<slug>.png` (our AI-generated summaries, see `visuals/infographics/README.md`) and
  `visuals/charts/*.svg` (our charts).

No Nieman Lab logo, page design or author photos, and no figures that are not in our records. The
collection: https://www.niemanlab.org/collection/predictions-2027/

## How it was built

`python3 tools/make_video.py` (ffmpeg only, no paid calls):

1. Playwright renders the title, collection, gap and end cards from HTML at 1920x1080 (font: Inter), and
   the charts from SVG with the viewport sized to each SVG (scale 2), into `frames/`.
2. ffmpeg makes one clip per segment: cards as stills, infographics letterboxed whole at 1440x810 on a plain
   background with a gentle zoom (no text cropped), and charts on a white panel; the tall disagreements
   chart is shown in four pages (`frames/chart-disagreements-p1.png` to `p4`).
3. ffmpeg joins the clips, burns in the captions (from the same text as the SRT) and adds silent audio.

The script checks each caption line for length (120 characters or fewer), dashes and the banned words, and
that the total runs 60 to 120 seconds.

## To check

- The evidence chart joins anecdote and opinion in one bar ("Rests on anecdote"); the captions give the four
  counts from `evidence.json` and say so.
- The infographics are AI-generated; their text was checked in phase 4, not again here.
- The two pairs shown are tensions: both sides could come true. Calling a pair a disagreement, and its type,
  is the analyst's call.

## Rebuilt on 12 Dec 2026 (external review round 1)

The newsroom's hero image for its predictions-2027-mapped article showed the gap card reading "No piece
proposes". The video was rebuilt with `python3 tools/make_video.py` (still 102 s, the end card kept) with
every caption change listed after review round 1:

- the gap card (`frames/gap.png`) and its caption: "None of the 103 records proposes that sources own their
  data and license it themselves." (the rest of the card unchanged);
- "9 disagreements: 1 incompatible, 5 tensions, 3 complementary.", "The disagreements, 2 of 4." and so on,
  and "Here are two of the tensions."; segment labels "Disagreement (tension): ...";
- "The type of evidence each piece offers, not its quality: 7 rest on data, ...";
- the script reads `analysis/disagreements.json` and `summary.by_type`; the chart frames come from
  `visuals/charts/disagreements.svg` (now `frames/chart-disagreements*.png`, replacing
  `frames/chart-contradictions*.png`) and the retitled `evidence.svg` (`frames/chart-evidence.png`).

Unchanged frames: title, collection, themes chart, end card (byte-identical).
