# Infographics: one per prediction

`<slug>.png` is a one-page visual summary of one piece in Nieman Lab's Predictions for Journalism 2027
collection. There is one image for each record in `corpus/corpus.json`, named after the record's slug.

## What is on each image

- the piece's headline and the author as named on the page;
- one short line: our paraphrase of the piece's prediction;
- at most three figures from the record, each with a short label and its source ("as cited by" the
  author where the piece cites a study; "Source: <author>" where the page gives no source);
- the record's theme or themes;
- the footer line "Summary by PrompTugal from <URL of the piece>".

## How they are made

These are AI-generated images, made with a beta image service through OpenRouter by
`tools/infographics.py`. The prompt carries only our corpus record: our paraphrase and the figures we
extracted and checked. It tells the model to render only the text it is given, to add no other words or
numbers, and to use no logos, no publication design, no photographs and no likeness of any person.

## Rules they follow

- Nieman Lab's text stays theirs: no article text beyond the headline, and a link to every original.
- No Nieman Lab logo or design, no author photos, no invented figures.
- British English, no em dashes, short text only.
- Each image is at most 1600 pixels on its long side and under about 400 KB.
- Every call and its cost is logged in `calls.jsonl` and in the cell's `cell.json` under `spend`.

## Checking

Each image was produced from the record alone and then checked by eye in batches for garbled text,
figures that are not in the record, and anything that looks like Nieman Lab branding. Images that failed
the check were regenerated (see `calls.jsonl`). AI image models can still misdraw a letter; the record in
`corpus/` is the source of truth for every figure.
