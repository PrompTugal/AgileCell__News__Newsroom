#!/usr/bin/env python3
"""Validate every corpus record against the schema and the cell's writing rules.

Errors (exit 1): schema failures, a slug that does not match the file name, duplicate slugs,
quotes over 20 words, numbers with an empty source, em dashes in any string, banned words in
our paraphrase (thesis, said, claims, recommendations, predictions, author.note); quotes are verbatim and exempt.
cl-6.rights' conditions (T-0003, 12 Dec 2026): any quote text, and an author.note over 12 words, are errors;
the copied bio (author.role_as_stated) is refused by the schema.
Warnings (exit 0): numbers whose source the digest did not name.

Usage: python3 tools/validate_records.py [records_dir]
"""
import json
import re
import sys
from pathlib import Path

import jsonschema

CELL = Path(__file__).resolve().parent.parent
SCHEMA = CELL / "schema" / "record.schema.json"
RECORDS = CELL / "corpus" / "records"

EM_DASH = "\u2014"  # escaped so this file holds no em dash itself
BANNED = ["perfect", "perfectly", "best", "most", "largest", "unusually", "simple", "almost", "mostly"]
BANNED_RE = re.compile(r"\b(" + "|".join(BANNED) + r")\b", re.IGNORECASE)
UNNAMED_SOURCE = "not named in the digest"
QUOTE_MAX_WORDS = 20
NOTE_MAX_WORDS = 12


def strings(obj, path="$"):
    """Yield (json path, string) for every string in obj."""
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from strings(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from strings(v, f"{path}[{i}]")


def check(record, name, validator):
    errors, warnings = [], []
    for e in validator.iter_errors(record):
        loc = "$" + "".join(f"[{p}]" if isinstance(p, int) else f".{p}" for p in e.absolute_path)
        errors.append(f"schema {loc}: {e.message}")
    if not isinstance(record, dict):
        return errors, warnings

    if record.get("slug") and f"{record['slug']}.json" != name:
        errors.append(f"slug '{record['slug']}' does not match file name")

    quote = record.get("quote")
    if isinstance(quote, str) and len(quote.split()) > QUOTE_MAX_WORDS:
        errors.append(f"quote has {len(quote.split())} words (max {QUOTE_MAX_WORDS})")
    if quote or record.get("quote_status"):
        errors.append("quote text kept; quotes were removed at cl-6.rights' condition (12 Dec 2026)")
    note = (record.get("author") or {}).get("note")
    if not note:
        errors.append("author.note missing (our own one-line note, corpus/author-notes.json)")
    elif len(note.split()) > NOTE_MAX_WORDS:
        errors.append(f"author.note has {len(note.split())} words (max {NOTE_MAX_WORDS})")

    for i, n in enumerate(record.get("numbers") or []):
        src = (n.get("source") or "").strip() if isinstance(n, dict) else ""
        if not src:
            errors.append(f"numbers[{i}] has no source")
        elif src == UNNAMED_SOURCE:
            warnings.append(f"numbers[{i}] '{n.get('value')}': source not named in the digest")

    for path, s in strings(record):
        if EM_DASH in s:
            errors.append(f"em dash in {path}")

    checked = [("$.thesis", record.get("thesis")), ("$.author.note", (record.get("author") or {}).get("note"))]
    checked += [(f"$.entities[{i}].said", e.get("said")) for i, e in enumerate(record.get("entities") or [])
                if isinstance(e, dict)]
    checked += [(f"$.claims[{i}]", c) for i, c in enumerate(record.get("claims") or [])]
    checked += [(f"$.recommendations[{i}]", c) for i, c in enumerate(record.get("recommendations") or [])]
    checked += [(f"$.predictions[{i}].text", (p or {}).get("text")) for i, p in enumerate(record.get("predictions") or [])]
    for path, s in checked:
        if isinstance(s, str):
            figs = [n.get("value", "") for n in record.get("numbers") or [] if isinstance(n, dict)]
            for m in BANNED_RE.finditer(s):
                if any(m.group(0) in f and f in s for f in figs):
                    continue  # the word is part of a figure as the page writes it
                errors.append(f"banned word '{m.group(0)}' in {path}")
    return errors, warnings


def main():
    records_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else RECORDS
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    files = sorted(records_dir.glob("*.json"))
    n_err = n_warn = bad_files = 0
    slugs = {}
    statuses = {}
    for f in files:
        try:
            record = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"ERROR {f.name}: invalid JSON: {e}")
            n_err += 1
            bad_files += 1
            continue
        errors, warnings = check(record, f.name, validator)
        if isinstance(record, dict):
            slugs.setdefault(record.get("slug"), []).append(f.name)
            st = (record.get("verification") or {}).get("status", "missing")
            statuses[st] = statuses.get(st, 0) + 1
        for e in errors:
            print(f"ERROR {f.name}: {e}")
        for w in warnings:
            print(f"WARN  {f.name}: {w}")
        n_err += len(errors)
        n_warn += len(warnings)
        bad_files += bool(errors)
    for slug, names in slugs.items():
        if len(names) > 1:
            print(f"ERROR duplicate slug '{slug}' in {', '.join(names)}")
            n_err += 1

    placeholders = sum(1 for s in slugs if isinstance(s, str) and s.startswith("tbc-"))
    print()
    print(f"Records: {len(files)}; files with errors: {bad_files}; errors: {n_err}; warnings: {n_warn}")
    print(f"Placeholder slugs: {placeholders}")
    print("Status: " + ", ".join(f"{k} {v}" for k, v in sorted(statuses.items())))
    if not files:
        print("ERROR no records found")
        return 1
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
