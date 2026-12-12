#!/usr/bin/env python3
"""House-style checker for the phase 6 draft articles (predictions.analyst).

Run from anywhere: python3 articles/check.py [file.md ...]
With no arguments it checks every .md file in this folder.

Checks:
- header block: title, teaser, status: draft, cell, date: 2026-12-11; teaser 160 characters or fewer;
- banned words (perfect, perfectly, unusually, simple, almost, mostly, superlatives), outside link targets;
- no em dashes;
- every niemanlab.org link points to a slug in corpus/corpus.json (or the collection page itself);
- no quoted page text: the records keep no quotes since 12 Dec 2026 (cl-6.rights), so any quote of four
  words or more is an error (shorter quoted words are listed for a human to check);
- a headline appears only as the text of a link to its original (cl-6.rights, 12 Dec 2026);
- no he/she pronouns outside quotes (they/them unless the record says otherwise);
- a file that names vaults, sgit or SG/Send also says beta;
- articles (not the notes) carry "The evidence" and "What this does not claim" sections;
- theme articles have 600 to 1,000 words of prose (tables and the evidence, visuals and sources lists
  are not counted). The report prints total words and prose words per file.
Exit code 0 when every file passes.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CELL = HERE.parent
CORPUS = json.loads((CELL / "corpus" / "corpus.json").read_text())
RECORDS = CORPUS["records"]
URLS = {r["url"].rstrip("/"): r for r in RECORDS}
SLUGS = {r["slug"] for r in RECORDS}
ALLOWED_NL = {CORPUS["source"].rstrip("/")}

BANNED = [
    "perfect", "perfectly", "unusually", "simple", "simplest", "almost", "mostly",
    "best", "worst", "most", "largest", "biggest", "greatest", "smallest", "highest", "lowest",
    "strongest", "weakest", "fastest", "slowest", "oldest", "newest", "longest", "shortest", "earliest",
    "latest", "finest", "richest", "poorest", "hardest", "easiest", "deepest", "widest", "brightest",
    "closest", "nearest", "furthest", "farthest", "toughest", "cheapest", "smartest",
]
BANNED_RE = re.compile(r"\b(" + "|".join(BANNED) + r")\b", re.I)
PRONOUN_RE = re.compile(r"\b(he|she|him|his|her|hers|himself|herself)\b", re.I)
LINK_TARGET_RE = re.compile(r"\]\(([^)\s]+)\)")
URL_RE = re.compile(r"https?://[^\s)>\]]+")
NL_RE = re.compile(r"https?://(?:www\.)?niemanlab\.org[^\s)>\]]*")
QUOTE_RE = re.compile(r"“([^”]+)”|\"([^\"\n]+)\"")
HEADER_KEYS = ["title", "teaser", "status", "cell", "date"]


def norm(s):
    return re.sub(r"\s+", " ", s.replace("’", "'").replace("‘", "'")).strip().strip(".,;:").lower()


RECORD_QUOTES = {norm(r["quote"]): r for r in RECORDS if r.get("quote")}


def find_record_quote(text):
    n = norm(text)
    for q, r in RECORD_QUOTES.items():
        if n and n in q:
            return r
    return None


def header(lines):
    if not lines or lines[0].strip() != "---":
        return None, 0
    out = {}
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return out, i + 1
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return None, 0


HEADLINES = [(r["headline"], r) for r in RECORDS if r.get("headline") and len(r["headline"].split()) >= 3]
NL_LINK_RE = re.compile(r"\[([^\]]+)\]\((https://www\.niemanlab\.org/[^)\s]+)\)")


def headline_as_text(line):
    """Headlines on this line that are not the text of a link to their own original."""
    bare = NL_LINK_RE.sub(lambda m: "" if norm(m.group(1)).rstrip("?!") == norm(URLS.get(m.group(2).rstrip("/"), {}).get("headline") or "").rstrip("?!") else m.group(1), line)
    bare = norm(LINK_TARGET_RE.sub("]()", bare))
    return [r for h, r in HEADLINES if norm(h).rstrip("?!") in bare]


def strip_targets(line):
    line = LINK_TARGET_RE.sub("]()", line)
    line = URL_RE.sub("", line)
    line = re.sub(r"`[^`]*`", "", line)
    return line


def words(text):
    return len(re.findall(r"[A-Za-z0-9À-ɏ][\wÀ-ɏ'’%,.$-]*", text))


THEME_FILES = {"ai-must-pay.md", "agents-as-readers.md", "builders-and-open-models.md",
               "provenance-and-proof-of-human.md", "sceptics-and-offline.md", "business-models.md",
               "the-rest.md"}
NON_PROSE = ("## The evidence", "## Infographics and graph", "## Where this comes from")


def prose_words(lines):
    """Words in the article's prose: no tables, and not the evidence, visuals or sources lists."""
    n, skip = 0, False
    for line in lines:
        if line.startswith("## "):
            skip = line.strip() in NON_PROSE
        if skip or line.lstrip().startswith("|"):
            continue
        n += words(LINK_TARGET_RE.sub("]()", line))
    return n


def check(path):
    errs = []
    text = path.read_text()
    lines = text.splitlines()
    head, start = header(lines)
    if head is None:
        errs.append("no header block (--- ... ---)")
        head = {}
    for k in HEADER_KEYS:
        if k not in head:
            errs.append(f"header: missing {k}")
    if head.get("status") and head["status"] != "draft":
        errs.append("header: status is not draft")
    if head.get("date") and head["date"] != "2026-12-11":
        errs.append("header: date is not 2026-12-11")
    if "teaser" in head and len(head["teaser"]) > 160:
        errs.append(f"header: teaser is {len(head['teaser'])} characters (max 160)")

    if "—" in text:
        errs.append("em dash found")
    if " -- " in text:
        errs.append("double hyphen used as a dash")

    used_quotes = {}
    for no, line in enumerate(lines, start=1):
        bare = strip_targets(line)
        for m in BANNED_RE.finditer(bare):
            errs.append(f"line {no}: banned word '{m.group(1)}'")
        for u in NL_RE.findall(line):
            u2 = u.rstrip("/.,;")
            if u2 not in URLS and u2 not in ALLOWED_NL:
                errs.append(f"line {no}: Nieman Lab link not in corpus: {u}")
        if no > start:
            for rec in headline_as_text(line):
                errs.append(f"line {no}: headline of {rec['slug']} as text; use it only as the link to the original")
        unquoted = bare
        for m in QUOTE_RE.finditer(bare):
            q = m.group(1) or m.group(2)
            unquoted = unquoted.replace(m.group(0), " ")
            n = len(q.split())
            if n > 20:
                errs.append(f"line {no}: quote of {n} words (max 20)")
            if n >= 4:
                rec = find_record_quote(q)
                if rec is None:
                    errs.append(f"line {no}: quoted text (no quotes since 12 Dec 2026, cl-6.rights): {q[:60]}")
                    continue
                used_quotes[rec["slug"]] = used_quotes.get(rec["slug"], 0) + 1
                if used_quotes[rec["slug"]] > 1:
                    errs.append(f"line {no}: second quote from {rec['slug']} (max one per piece)")
                if rec["url"] not in line and rec["url"].rstrip("/") not in line:
                    errs.append(f"line {no}: quote from {rec['slug']} without its link on the same line")
        if no > start:
            for m in PRONOUN_RE.finditer(unquoted):
                errs.append(f"line {no}: pronoun '{m.group(1)}' (use they/them or the name)")

    low = text.lower()
    if re.search(r"\bvaults?\b|\bsgit\b|sg/send", low) and "beta" not in low:
        errs.append("names vaults, sgit or SG/Send without saying beta")
    if path.name != "our-view-notes.md":
        for sec in ("## The evidence", "## What this does not claim"):
            if sec not in text:
                errs.append(f"missing section '{sec}'")
    body = "\n".join(lines[start:])
    prose = prose_words(lines[start:])
    if path.name in THEME_FILES and not 600 <= prose <= 1000:
        errs.append(f"theme article prose is {prose} words (aim 600 to 1,000)")
    return errs, words(body), prose


def main(argv):
    files = [Path(a) for a in argv[1:]] or sorted(HERE.glob("*.md"))
    bad = 0
    for f in files:
        errs, n, prose = check(f)
        status = "ok" if not errs else f"{len(errs)} issue(s)"
        print(f"{f.name}: {n} words ({prose} prose), {status}")
        for e in errs:
            print(f"  - {e}")
        bad += bool(errs)
    print(f"{len(files) - bad} of {len(files)} files pass")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
