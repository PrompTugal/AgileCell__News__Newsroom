#!/usr/bin/env python3
"""Convert the lead's per-page extracts into cell records (corpus/records/<slug>.json).

Usage: import_extracts.py <extracts-dir> [--commit <sha>]
Replaces every record in corpus/records/. Deterministic: same extracts, same records.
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

STYLE = json.load(open(HERE / "corpus" / "style-overrides.json"))

def clean(s):
    if s is None:
        return None
    s = s.replace(chr(0x2014), ", ").replace(chr(0x2013), "-").strip()
    for old, new in STYLE["phrases"]:
        s = s.replace(old, new)
    for pat, new in STYLE["words"]:
        s = re.sub(pat, new, s)
    return s

def convert(d, commit):
    name = d["author"]
    nums = []
    for e in d.get("evidence", []):
        src = clean(e.get("source")) or "author, unsourced"
        n = {"value": clean(e["figure"]), "measures": clean(e["measures"]), "source": src,
             "source_url": e.get("source_url")}
        if "unsourced" not in src and not src.lower().startswith("author"):
            n["as_cited_by"] = name
        if "illustrative" in (e.get("measures") or "").lower():
            n["illustrative"] = True
        nums.append(n)
    themes = sorted({TAG_THEMES[t] for t in d.get("tags", []) if t in TAG_THEMES}) or ["the-rest"]
    preds = []
    for p in d.get("predictions", []):
        checkable = "(checkable)" in p
        preds.append({"text": clean(p.replace("(checkable)", "").strip()), "checkable": checkable})
    q = (d.get("quote") or "").strip() or None
    if q and len(q.split()) > 20:
        q = None
    return {
        "slug": d["slug"], "url": d["url"],
        "author": {"name": name, "id": slugify(name), "role": None, "organisation": None,
                   "role_as_stated": clean(d.get("author_role"))},
        "headline": clean(d.get("headline")), "thesis": clean(d.get("thesis")),
        "claims": [clean(c) for c in d.get("claims", [])],
        "numbers": nums,
        "entities": [{"name": clean(o["name"]), "kind": "organisation", "said": clean(o.get("role_in_piece") or "Named in the piece.")}
                     for o in d.get("organisations", [])],
        "quote": q, "quote_status": "as-extracted" if q else None,
        "recommendations": [clean(r) for r in d.get("recommendations", [])],
        "predictions": preds,
        "tags": d.get("tags", []), "themes": themes,
        "evidence_strength": d.get("evidence_strength"),
        "verification": {"status": "extracted", "read_at": d.get("fetched"), "checked_at": None,
                         "extract": f"SGit-AI/SGit-AI__Website__Newsroom@{commit}:admin/notes/2026-12-11__predictions-2027/extracts/{d['slug']}.json",
                         "notes": "Built from the lead's per-page extract. Quote as extracted (near-verbatim); figures the page does not link are marked author, unsourced."},
    }

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("extracts"); ap.add_argument("--commit", default="unknown")
    a = ap.parse_args()
    src = pathlib.Path(a.extracts)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.json"):
        old.unlink()
    n = 0
    for f in sorted(src.glob("*.json")):
        if f.name == "index.json":
            continue
        rec = convert(json.load(open(f)), a.commit)
        (OUT / f"{rec['slug']}.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
        n += 1
    idx = json.load(open(src / "index.json"))
    have = {p.stem for p in OUT.glob("*.json")}
    pending = [p for p in idx["pieces"] if p["slug"] not in have]
    (HERE / "corpus" / "pending.json").write_text(json.dumps({"collection_url": idx["collection_url"], "listed": len(idx["pieces"]), "pending": pending}, indent=2, ensure_ascii=False) + "\n")
    print(f"records {n}; listed {len(idx['pieces'])}; pending {len(pending)}")

if __name__ == "__main__":
    main()
