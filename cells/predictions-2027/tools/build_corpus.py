#!/usr/bin/env python3
"""Build corpus/corpus.json and corpus/index.md from corpus/records/*.json.

Records are sorted by author surname. Run tools/validate_records.py first.
Usage: python3 tools/build_corpus.py
"""
import json
from datetime import datetime, timezone
from pathlib import Path

CELL = Path(__file__).resolve().parent.parent
CORPUS = CELL / "corpus"
RECORDS = CORPUS / "records"
SOURCE = "https://www.niemanlab.org/collection/predictions-2027/"

# Surnames of more than one word, as the digest writes them. Others sort by the last word of the name.
COMPOUND_SURNAMES = ["Woods Branch", "Kelly Nelson", "Smith Galer"]

THEME_LABELS = {
    "ai-must-pay": "AI must pay",
    "agents-as-readers": "Agents as readers",
    "builders-and-open-models": "Builders and open models",
    "provenance-and-proof-of-human": "Provenance, trust and proof of human",
    "sceptics-and-offline": "Sceptics and going offline",
    "business-models": "Business models",
    "the-rest": "The rest",
}


def surname(name):
    first = name.split("/")[0].strip()  # "Julia Turner / Julia Wick" sorts under Turner
    for c in COMPOUND_SURNAMES:
        if first.endswith(c):
            return c
    return first.split()[-1]


def sort_key(r):
    name = r["author"]["name"]
    return (surname(name).lower(), name.lower(), r["slug"])


def cell(text):
    return (text or "").replace("|", "\\|").replace("\n", " ")


def main():
    records = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(RECORDS.glob("*.json"))]
    records.sort(key=sort_key)
    status_counts = {}
    for r in records:
        st = r["verification"]["status"]
        status_counts[st] = status_counts.get(st, 0) + 1
    built_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    corpus = {
        "source": SOURCE,
        "built_at": built_at,
        "count": len(records),
        "status_counts": dict(sorted(status_counts.items())),
        "records": records,
    }
    (CORPUS / "corpus.json").write_text(json.dumps(corpus, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    pending_f = CORPUS / "pending.json"
    pending_n = len(json.loads(pending_f.read_text())["pending"]) if pending_f.exists() else 0
    lines = [
        "# Predictions for Journalism 2027: corpus index",
        "",
        f"Source: <{SOURCE}>. Built {built_at}. {len(records)} records.",
        "",
        "Records are built from the lead's per-page extracts (fetched 11 December 2026), one per piece. "
        "Theses, claims and recommendations are paraphrase. The records keep no quotes and no copied bios "
        "(cl-6.rights, 12 Dec 2026): each author has our own one-line note, and each headline appears only "
        "as the text of the link to the original. Figures the page does not link carry the "
        "label `author, unsourced`. Status `fact-checked` means the figures were checked again.",
        "",
        f"Pieces listed on the collection page but not yet extracted: {pending_n} (see `pending.json`).",
        "",
        "Status counts: " + ", ".join(f"{k}: {v}" for k, v in sorted(status_counts.items())) + ".",
        "",
        "| Author | Our note | Theme | Piece | Verification |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in records:
        a = r["author"]
        themes = ", ".join(THEME_LABELS.get(t, t) for t in r.get("themes", []))
        label = r["headline"] or (r["slug"] if not r["slug"].startswith("tbc-") else "slug to be confirmed")
        lines.append(
            f"| {cell(a['name'])} | {cell(a.get('note')) or 'no note'} | {cell(themes)} | "
            f"[{cell(label)}]({r['url']}) | {r['verification']['status']} |"
        )
    lines.append("")
    (CORPUS / "index.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote corpus.json and index.md: {len(records)} records, status {status_counts}")


if __name__ == "__main__":
    main()
