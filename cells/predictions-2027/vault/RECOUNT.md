# Recount the numbers

Every headline number in the Predictions 2027 articles comes from a file in this vault. This page names the
file and gives a one-line command that recounts it, so anyone can check our counts without taking our word
for them.

**These are counts of our records, not of the Nieman Lab pages.** Each record was made from an extract of its
page, prepared by the cell's lead; the cell did not read the full pages. Themes, evidence ratings, relations
and disagreements (with their types) are the analyst's judgement, stored as data so they can be counted and challenged.

## Get a copy

The vault is public to read. Clone it with sgit (a beta service) and the public read key, which is also in
`cell.json` in the cell's folder on GitHub:

```
sgit clone sgit_public_read_4949ab03345f9a5eaf057b6e34d52bd7147a3e43c21528d0c113bb5b6c67a691:wh0vdu7y predictions-2027
cd predictions-2027
```

The read key cannot change the vault. The commands below need Python 3; the triple count also needs rdflib
(`pip install rdflib`). Run each from the root of the clone.

## The numbers

| Number | What it counts | File in the vault | Expected output |
| --- | --- | --- | --- |
| 103 | records, one per piece | `data/corpus.json`, `data/records/` | `103` |
| 7 / 41 / 23 / 32 | type of evidence (not its quality): data, mixed, anecdote, opinion | `analysis/evidence.json` | `Counter({'mixed': 41, 'opinion': 32, 'anecdote': 23, 'data': 7})` |
| 12 | evidence ratings the analyst corrected from the record | `analysis/evidence.json` | `12` |
| 110 (65 / 21 / 1 / 17 / 6) | relations between pieces: supports, extends, and 24 disagreements: incompatible, tension, complementary | `analysis/relations.json` | `110 Counter({'supports': 65, 'extends': 21, 'tension': 17, 'complementary': 6, 'incompatible': 1})` |
| 24 | disagreement edges re-labelled from contradicts on 2026-12-11 | `analysis/relations.json` | `24` |
| 9 (1 / 5 / 3) | disagreements: incompatible, tension, complementary | `analysis/disagreements.json` | `9 Counter({'tension': 5, 'complementary': 3, 'incompatible': 1})` |
| 16 | checkable predictions | `analysis/checkable.json`, `data/records/` | `16` |
| sha256 | the frozen criteria, deadlines and evidence rules of the 16 | `analysis/checkable.json` | `afba0b6789258d00dd984d0094104816a01ecabe116248cba5360082b10ea999` |
| 14,623 | RDF triples, all graphs in one file | `data/rdf/all.ttl` | `14623` |
| 36 / 22 / 15 / 15 / 11 / 8 / 20 = 127 | pieces per theme: business models, provenance, builders, sceptics, agents, AI must pay, the rest | `analysis/themes.json`, `data/records/` | see below |

## The commands

Records, from the corpus file and from the record folder:

```
python3 -c "import json;print(len(json.load(open('data/corpus.json'))['records']))"
python3 -c "import glob;print(len(glob.glob('data/records/*.json')))"
```

Type of evidence, after the analyst's corrections (the type a piece offers, not a measure of its quality):

```
python3 -c "import json,collections as c;print(c.Counter(r['evidence_type'] for r in json.load(open('analysis/evidence.json'))['records']))"
```

The 12 corrections (each record keeps the type it had before, in `recorded`, and a note):

```
python3 -c "import json;print(sum(r['corrected'] for r in json.load(open('analysis/evidence.json'))['records']))"
```

The records in `data/records/` keep the type as first recorded, in `evidence_type` (data 8, mixed 29, anecdote 29,
opinion 37); `analysis/evidence.json` holds the rating after correction, which is the one the articles use.

```
python3 -c "import json,glob,collections as c;print(c.Counter(json.load(open(f))['evidence_type'] for f in glob.glob('data/records/*.json')))"
```

Expected: `Counter({'opinion': 37, 'mixed': 29, 'anecdote': 29, 'data': 8})`.

Relations, by kind:

```
python3 -c "import json,collections as c;e=json.load(open('analysis/relations.json'));print(len(e),c.Counter(x['rel'] for x in e))"
```

The 24 re-labelled edges (each keeps `"was": "contradicts"` and the date):

```
python3 -c "import json;print(sum(x.get('was')=='contradicts' for x in json.load(open('analysis/relations.json'))))"
```

Disagreements, by type (until 11 December 2026 `analysis/contradictions.json`, nine contradictions):

```
python3 -c "import json,collections as c;d=json.load(open('analysis/disagreements.json'))['disagreements'];print(len(d),c.Counter(x['type'] for x in d))"
```

Checkable predictions, from the analysis and from the flags in the records:

```
python3 -c "import json;print(len(json.load(open('analysis/checkable.json'))['items']))"
python3 -c "import json,glob;print(sum(p['checkable'] for f in glob.glob('data/records/*.json') for p in json.load(open(f))['predictions']))"
```

The frozen criteria for the 16 (criterion, deadline, evidence allowed; frozen on 11 December 2026): their
sha256 should be `afba0b6789258d00dd984d0094104816a01ecabe116248cba5360082b10ea999`:

```
python3 -c "import json,hashlib;i=json.load(open('analysis/checkable.json'))['items'];k=('slug','prediction','criterion','deadline','evidence_allowed','operationalised');print(hashlib.sha256(json.dumps([{x:t.get(x) for x in k} for t in i],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest())"
```

Triples, parsed with rdflib:

```
python3 -c "import rdflib;print(len(rdflib.Graph().parse('data/rdf/all.ttl')))"
```

Themes, with the total and the number of pieces (a piece can sit in two themes, so the total is more than 103):

```
python3 -c "import json,collections as c;a=json.load(open('analysis/themes.json'))['assignments'];n=c.Counter(t for v in a.values() for t in v);print(n,sum(n.values()),len(a))"
```

Expected: `Counter({'business-models': 36, 'provenance-and-proof-of-human': 22, 'the-rest': 20, 'builders-and-open-models': 15, 'sceptics-and-offline': 15, 'agents-as-readers': 11, 'ai-must-pay': 8}) 127 103`.
The same count from the records gives the same seven numbers:

```
python3 -c "import json,glob,collections as c;n=c.Counter(t for f in glob.glob('data/records/*.json') for t in json.load(open(f))['themes']);print(n,sum(n.values()))"
```

## What a recount does not show

- That the records match the pages. They match the lead's extracts; the cell's fact-check, its own
  assessment rather than an independent review, checked them against those extracts only.
- That the type of a disagreement is right. Incompatible, tension and complementary are the analyst's call
  from the records: Pachal (bots as customers) and Belton (owned networks) sit on opposite sides of the
  platforms disagreement, marked complementary because one publisher could do both.
- Anything about pieces Nieman Lab published after 11 December 2026.

Checked on 11 December 2026 against a vault-shaped copy built with `tools/build_vault.py`: every command gave
the expected output.
