#!/usr/bin/env python3
"""Convert the lead's per-page extracts into cell records (corpus/records/<slug>.json).

Usage: import_extracts.py <extracts-dir> [--commit <sha>] [--keep-quotes]
Replaces every record in corpus/records/. Deterministic: same extracts, same records.

cl-6.rights' conditions (T-0003, 12 Dec 2026), applied by default:
  - no quote: quote and quote_status are null and the record notes the removal (--keep-quotes restores
    the old behaviour, for the cell's own checks only; never for the vault);
  - no copied bio: author.role_as_stated is not written; author.note is our own one-line note from
    corpus/author-notes.json (keyed by slug).
"""
import json, re, sys, unicodedata, pathlib, argparse

HERE = pathlib.Path(__file__).resolve().parent.parent
OUT = HERE / "corpus" / "records"

TAG_THEMES = {
    "ai-bots-payment": "ai-must-pay", "ai-visibility": "ai-must-pay",
    "agents": "agents-as-readers",
    "builders": "builders-and-open-models", "open-models": "builders-and-open-models",
    "provenance-trust": "provenance-and-proof-of-human",
    "ai-skepticism": "sceptics-and-offline",
    "funding-business-model": "business-models", "subscriptions": "business-models",
    "public-media": "business-models",
}

def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

_themes = HERE / "analysis" / "themes.json"
THEME_ASSIGNMENTS = json.load(open(_themes)).get("assignments", {}) if _themes.exists() else {}  # the analyst's judgement wins over the tag map

STYLE = json.load(open(HERE / "corpus" / "style-overrides.json"))

AUTHOR_NOTES = json.load(open(HERE / "corpus" / "author-notes.json"))["notes"]  # our words, not the page's bio
QUOTE_REMOVED = "quote removed at cl-6.rights' condition, 12 Dec 2026"

VERIFY_NOTES = {  # the lead, 11 Dec: page checks we cannot do from this session
    "creators-will-write-their-own-rules": "Spelling unverified: the extract writes Jorgensen here, other records Jorgenson; check on the page.",
}

def raw(s):
    """Page wording we keep as is (headlines, names, figures and their definitions): dashes only."""
    if s is None:
        return None
    return s.replace(chr(0x2014), ", ").replace(chr(0x2013), "-").strip()

def clean(s, protect=()):
    """Our paraphrase: house-style rewrites, except inside protected figure phrases."""
    s = raw(s)
    if s is None:
        return None
    keep = {}
    for i, ph in enumerate(sorted({p for p in protect if p and p in s}, key=len, reverse=True)):
        tok = f"@@FIG{i}@@"
        keep[tok] = ph
        s = s.replace(ph, tok)
    for old, new in STYLE["phrases"]:
        s = s.replace(old, new)
    for pat, new in STYLE["words"]:
        s = re.sub(pat, new, s)
    for tok, ph in keep.items():
        s = s.replace(tok, ph)
    return s

PRONOUN_KEEP = {  # pronouns about someone other than the author: rewritten by hand
    "whether he counted as a science journalist": "whether Yong counted as a science journalist",
}
HEADLINE_ECHO = {  # a prediction that repeats its piece's headline word for word, reworded by hand: the headline
    # appears only as the text of the link to the original (cl-6.rights, 12 Dec 2026). slug -> {index: our wording}
    "mistrust-of-national-outlets-will-grow": {2: "Distrust of national news outlets will rise."},
}
OBJ_AFTER = r"(?=\s*(?:[.,;:)]|$|\b(?:to|in|on|as|for|with|from|at|and|or|by|into|about)\b))"

def neutral(s, surname):
    """The lead's ruling: no he/she about the author in our paraphrase; use the surname."""
    if not s:
        return s
    for old, new in PRONOUN_KEEP.items():
        s = s.replace(old, new)
    poss = surname + "'s"
    s = re.sub(r"\b(himself|herself)\b", surname, s)
    s = re.sub(r"\b(His|Her)\b", poss, s)
    s = re.sub(r"\bher\b" + OBJ_AFTER, surname, s)
    s = re.sub(r"\b(his|her)\b", poss, s)
    s = re.sub(r"\b(He|She|he|she|him)\b", surname, s)
    return s

PAGE_WORDING = re.compile(r"\b(almost|mostly|most|largest|best|perfect|simple)\b|i[sz]ations?\b|izes?\b|izing\b", re.I)

NOT_A_FIGURE = re.compile(r"in linked article|no figure|not stated|^\W*$", re.I)
IS_FIGURE = re.compile(r"\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|half|third|quarter|fifth|seventh"
                       r"|dozens?|hundreds?|thousands?|millions?|billions?|doubled|tripled|percent|months?|year)\b", re.I)
ILLUSTRATIVE = re.compile(r"illustrative|hypothetical|for example|if \d|would earn|could earn", re.I)

def convert(d, commit, keep_quotes=False):
    name = d["author"]
    nums, dropped = [], []
    for e in d.get("evidence", []):
        fig = raw(e.get("figure")) or ""
        if NOT_A_FIGURE.search(fig) or not IS_FIGURE.search(fig):
            dropped.append(fig)
            continue
        src = raw(e.get("source")) or "author, unsourced"
        n = {"value": fig, "measures": raw(e["measures"]), "source": src,
             "source_url": e.get("source_url")}
        if "unsourced" not in src and not src.lower().startswith("author"):
            n["as_cited_by"] = name
        if PAGE_WORDING.search(fig):
            n["page_wording"] = True  # kept as the page words it; shown in quotation marks
        if ILLUSTRATIVE.search((e.get("measures") or "") + " " + fig):
            n["illustrative"] = True
        nums.append(n)
    figs = [n["value"] for n in nums]
    surname = name.split()[-1]
    c = lambda t: neutral(clean(t, figs), surname)
    for n in nums:
        n["measures"] = neutral(n["measures"], surname)
        if n.get("as_cited_by") and not n.get("source_url"):
            n["link"] = "cited, unlinked"
    themes = THEME_ASSIGNMENTS.get(d["slug"]) or sorted({TAG_THEMES[t] for t in d.get("tags", []) if t in TAG_THEMES}) or ["the-rest"]
    preds = []
    for i, p in enumerate(d.get("predictions", [])):
        checkable = "(checkable)" in p
        text = HEADLINE_ECHO.get(d["slug"], {}).get(i) or c(p.replace("(checkable)", "").strip())
        preds.append({"text": text, "checkable": checkable})
    q = (d.get("quote") or "").strip() or None
    if q and len(q.split()) > 20:
        q = None
    removed = bool(q) and not keep_quotes
    if removed:
        q = None
    if d["slug"] not in AUTHOR_NOTES:
        sys.exit(f"no author note for {d['slug']} in corpus/author-notes.json")
    return {
        "slug": d["slug"], "url": d["url"],
        "author": {"name": name, "id": slugify(name), "role": None, "organisation": None,
                   "note": AUTHOR_NOTES[d["slug"]]},
        "headline": raw(d.get("headline")), "thesis": c(d.get("thesis")),
        "claims": [c(x) for x in d.get("claims", [])],
        "numbers": nums,
        "entities": [{"name": raw(o["name"]), "kind": "organisation", "said": c(o.get("role_in_piece") or "Named in the piece.")}
                     for o in d.get("organisations", [])],
        "quote": q, "quote_status": "as-extracted" if q else None,
        "recommendations": [c(r) for r in d.get("recommendations", [])],
        "predictions": preds,
        "tags": d.get("tags", []), "themes": themes,
        # The extracts call it evidence_strength; the records say evidence_type (the type of evidence a piece
        # offers, not its quality; renamed 2026-12-11, external review round 1, part 2).
        "evidence_type": d.get("evidence_type", d.get("evidence_strength")),
        "verification": {"status": "extracted", "read_at": d.get("fetched"), "checked_at": None,
                         "extract": f"SGit-AI/SGit-AI__Website__Newsroom@{commit}:admin/notes/2026-12-11__predictions-2027/extracts/{d['slug']}.json",
                         "notes": "Built from the lead's per-page extract. "
                                  + ("Quote as extracted (near-verbatim); " if q else "")
                                  + "Figures the page does not link are marked author, unsourced."
                                  + (f" {QUOTE_REMOVED[0].upper()}{QUOTE_REMOVED[1:]}." if removed else "")
                                  + (f" Dropped non-figures: {'; '.join(dropped)}." if dropped else "")
                                  + (" " + VERIFY_NOTES[d["slug"]] if d["slug"] in VERIFY_NOTES else "")},
    }

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("extracts"); ap.add_argument("--commit", default="unknown")
    ap.add_argument("--keep-quotes", action="store_true", help="keep the extract's quote (not for the vault; cl-6.rights, 12 Dec 2026)")
    a = ap.parse_args()
    src = pathlib.Path(a.extracts)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.json"):
        old.unlink()
    n = 0
    for f in sorted(src.glob("*.json")):
        if f.name == "index.json":
            continue
        rec = convert(json.load(open(f)), a.commit, a.keep_quotes)
        (OUT / f"{rec['slug']}.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
        n += 1
    idx = json.load(open(src / "index.json"))
    have = {p.stem for p in OUT.glob("*.json")}
    pending = [p for p in idx["pieces"] if p["slug"] not in have]
    (HERE / "corpus" / "pending.json").write_text(json.dumps({"collection_url": idx["collection_url"], "listed": len(idx["pieces"]), "pending": pending}, indent=2, ensure_ascii=False) + "\n")
    print(f"records {n}; listed {len(idx['pieces'])}; pending {len(pending)}")

if __name__ == "__main__":
    main()
