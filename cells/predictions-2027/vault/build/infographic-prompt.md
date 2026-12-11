# Infographic prompt template

Text of the prompt `tools/infographics.py` (`build_prompt`) sends with each image call, one call per record.
Placeholders in angle brackets are filled from the record (`card()` in the same file): our paraphrase and
the record's own figures, up to three. Run `python3 tools/infographics.py --model MODEL --dry-run` to print
the exact prompt for every record without making a call. The model used is named in `metadata.json` only.

## With figure callouts (shown with two)

```
Create a clean, flat editorial infographic in landscape format (16:9).

STRICT RULES
- Render ONLY the text given below, exactly as written, spelled exactly, in British English. Add no other words, numbers, dates, percentages, statistics, captions or labels.
- Do not invent any figures. If a figure is not listed below, it must not appear.
- No logos of any kind (no newspaper, publication or company logos, no mastheads). Do not imitate the look of any news website or publication.
- No photographs, no portraits, no faces, no likeness of any real person. Use simple abstract shapes and generic flat icons only.
- Keep text large, legible and well spaced. Use a single sans-serif typeface.

STYLE: off-white background (#F7F5F0), deep navy text (#1B2A41), one teal accent (#1E8C93) and one warm accent (#E07A3F), generous margins, a calm grid. Figures as large numerals in callout cards with the short label and source in smaller text beneath.

TEXT TO RENDER (and nothing else):
Small tag at top left: "<theme label, one or two of the seven themes, joined by ' / '>"
Title (large): "<the piece's headline, as on the page>"
Subtitle (small): "Prediction by <author as named on the page>"
Key line (medium): "<our paraphrase of the piece's first prediction (or thesis), cut at 120 characters>"
Figure callouts (2, side by side):
  1. Big number: "<figure as written>"  Label: "<what it measures, short>"  Source line: "Source: <named source, or as cited by the author>"
  2. Big number: "<figure as written>"  Label: "<what it measures, short>"  Source line: "Source: <named source, or as cited by the author>"
Footer (small, one line, bottom, rendered character for character): "Summary by PrompTugal from <URL of the piece>"

Final check before drawing: every word and number on the image must come from the quoted text above. Nothing else.
```

## Without figures

```
Create a clean, flat editorial infographic in landscape format (16:9).

STRICT RULES
- Render ONLY the text given below, exactly as written, spelled exactly, in British English. Add no other words, numbers, dates, percentages, statistics, captions or labels.
- Do not invent any figures. If a figure is not listed below, it must not appear.
- No logos of any kind (no newspaper, publication or company logos, no mastheads). Do not imitate the look of any news website or publication.
- No photographs, no portraits, no faces, no likeness of any real person. Use simple abstract shapes and generic flat icons only.
- Keep text large, legible and well spaced. Use a single sans-serif typeface.

STYLE: off-white background (#F7F5F0), deep navy text (#1B2A41), one teal accent (#1E8C93) and one warm accent (#E07A3F), generous margins, a calm grid. Figures as large numerals in callout cards with the short label and source in smaller text beneath.

TEXT TO RENDER (and nothing else):
Small tag at top left: "<theme label, one or two of the seven themes, joined by ' / '>"
Title (large): "<the piece's headline, as on the page>"
Subtitle (small): "Prediction by <author as named on the page>"
Key line (medium): "<our paraphrase of the piece's first prediction (or thesis), cut at 120 characters>"
No figure callouts: there are no numbers on this image. Use one abstract illustration that suits the key line instead.
Footer (small, one line, bottom, rendered character for character): "Summary by PrompTugal from <URL of the piece>"

Final check before drawing: every word and number on the image must come from the quoted text above. Nothing else.
```
