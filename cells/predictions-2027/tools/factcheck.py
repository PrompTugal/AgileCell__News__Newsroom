#!/usr/bin/env python3
"""Fact-check corpus records against the lead's extracts and digest.

Writes factcheck/report.json (per slug: checks passed, issues with severity) and
factcheck/report.md (short, for the lead). Reads only local files; fetches nothing.

Checks
  fidelity  record vs extract: figures (value, source, link), quote removed (cl-6.rights,
            12 Dec 2026: the record keeps no quote and notes the removal), author name, URL,
            author.note as in corpus/author-notes.json; every style rewrite listed before and after.
  numbers   every figure has a source; cited figures carry as_cited_by; "author, unsourced"
            kept; digit-bearing phrases in our paraphrase without an evidence entry.
  digest    figures, sources, quotes and names in the lead's digest vs the extract.
  style     quote length and count, em dashes, banned words, he/she pronouns.
  people    author.note is our own line: present, 12 words or fewer, no personal details, no
            copied bio (role_as_stated is gone from the records since 12 Dec 2026).

Severity: high (record or source may be wrong), medium (rule breach or missing evidence),
low (for a human to confirm), info.

Usage: python3 tools/factcheck.py [--extracts DIR] [--digest FILE]
"""
import argparse
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_extracts as IMP  # the importer's own rules, so the check matches what it does

CELL = Path(__file__).resolve().parent.parent
NOTES = Path("/home/user/newsroom-src/admin/notes/2026-12-11__predictions-2027")
RECORDS = CELL / "corpus" / "records"
STYLE = json.loads((CELL / "corpus" / "style-overrides.json").read_text())
OUT = CELL / "factcheck"

EM = "\u2014"
EN = "\u2013"
SEV_ORDER = {"high": 0, "medium": 1, "low": 2, "info": 3}
BANNED = ["perfect", "perfectly", "best", "most", "largest", "unusually", "simple", "almost", "mostly"]
BANNED_RE = re.compile(r"\b(" + "|".join(BANNED) + r")\b", re.I)
OTHER_SUPER = ["biggest", "greatest", "highest", "lowest", "worst", "fastest", "smallest",
               "strongest", "simplest", "newest", "oldest", "richest", "toughest", "hardest"]
OTHER_SUPER_RE = re.compile(r"\b(" + "|".join(OTHER_SUPER) + r")\b", re.I)
PRONOUN_RE = re.compile(r"\b(he|she|him|his|her|hers|himself|herself)\b", re.I)
WORDNUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
           "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15,
           "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "hundred": 100,
           "thousand": 1000, "dozen": 12}
SCALE = {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6, "mn": 1e6,
         "b": 1e9, "bn": 1e9, "billion": 1e9}
NUM_RE = re.compile(r"(?<![A-Za-z])(\d+(?:,\d{3})*(?:\.\d+)?)(?:\s*(k|m|mn|b|bn|million|billion|thousand)\b)?", re.I)
# Digest org abbreviations that are fine against the page bio.
ORG_ALIASES = {"nyt": "new york times", "ap": "associated press", "lse": "london school of economics",
               "spiegel": "spiegel", "knight": "knight foundation"}


def fold(s):
    s = (s or "").replace("ß", "ss").replace("å", "a").replace("Å", "A")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s).strip().lower()


def clean(s):
    """Same transformation as tools/import_extracts.py."""
    if s is None:
        return None
    s = s.replace(EM, ", ").replace(EN, "-").strip()
    for old, new in STYLE["phrases"]:
        s = s.replace(old, new)
    for pat, new in STYLE["words"]:
        s = re.sub(pat, new, s)
    return s


def numbers_in(text):
    """Numeric values (floats) in text, with scale words applied. Word numbers included."""
    out = set()
    t = (text or "").replace("\u00a0", " ")
    # "1941-65" -> "1941-1965"
    t = re.sub(r"\b(1[89]|20)(\d\d)\s*[-\u2013]\s*(\d\d)\b", lambda m: f"{m.group(1)}{m.group(2)}-{m.group(1)}{m.group(3)}", t)
    for m in NUM_RE.finditer(t):
        raw = m.group(1).replace(",", "")
        try:
            v = float(raw)
        except ValueError:
            continue
        out.add(v)
        if m.group(2):
            out.add(v * SCALE[m.group(2).lower()])
    for w in re.findall(r"[a-z]+", t.lower()):
        if w in WORDNUM:
            out.add(float(WORDNUM[w]))
    return out


def digit_phrases(text):
    """Digit-bearing phrases with their numeric cores."""
    out = []
    text = re.sub(r"\b(1[89]|20)(\d\d)\s*[-\u2013]\s*(\d\d)\b", lambda m: f"{m.group(1)}{m.group(2)}-{m.group(1)}{m.group(3)}", text or "")
    for m in re.finditer(r"(?<![A-Za-z])\$?\d+(?:,\d{3})*(?:\.\d+)?(?![\d.]|st\b|nd\b|rd\b|th\b)(?:\s*(?:%|percent|million|billion|[kKmMbB]n?\b|x\b))?", text):
        phrase = m.group(0).strip().rstrip(",.")
        out.append((phrase, numbers_in(phrase)))
    return out


def is_year(phrase):
    return bool(re.fullmatch(r"(1[89]|20)\d\d", phrase))


class Slug:
    def __init__(self, slug):
        self.slug = slug
        self.issues = []
        self.checks = {}
        self.rewrites = []

    def add(self, check, sev, field, msg, **extra):
        self.issues.append({"check": check, "severity": sev, "field": field, "message": msg, **extra})
        self.checks[check] = False

    def ran(self, check):
        self.checks.setdefault(check, True)


def paraphrase_fields(rec):
    """(field path, text) for our own paraphrase."""
    if rec.get("thesis"):
        yield "thesis", rec["thesis"]
    for i, c in enumerate(rec.get("claims") or []):
        yield f"claims[{i}]", c
    for i, p in enumerate(rec.get("predictions") or []):
        yield f"predictions[{i}]", p.get("text", "")
    for i, r in enumerate(rec.get("recommendations") or []):
        yield f"recommendations[{i}]", r
    for i, n in enumerate(rec.get("numbers") or []):
        yield f"numbers[{i}].measures", n.get("measures", "")
    for i, e in enumerate(rec.get("entities") or []):
        yield f"entities[{i}].said", e.get("said", "")
    if (rec.get("author") or {}).get("note"):
        yield "author.note", rec["author"]["note"]


def sentence_with(text, start):
    a = max(text.rfind(". ", 0, start) + 2, 0) if text.rfind(". ", 0, start) >= 0 else 0
    b = text.find(". ", start)
    return text[a:(b + 1 if b >= 0 else len(text))]


# ---------------------------------------------------------------- 1. fidelity

def check_fidelity(s, rec, ext):
    s.ran("fidelity")
    name = ext["author"]
    if rec["author"]["name"] != name:
        s.add("fidelity", "high", "author.name", f"record '{rec['author']['name']}' vs extract '{name}'")
    if rec.get("url") != ext.get("url"):
        s.add("fidelity", "high", "url", f"record {rec.get('url')} vs extract {ext.get('url')}")
    if rec.get("url") != f"https://www.niemanlab.org/2026/12/{s.slug}/":
        s.add("fidelity", "medium", "url", f"URL does not follow the collection pattern: {rec.get('url')}")
    # quote: removed at cl-6.rights' condition (12 Dec 2026); expected and checked, not an issue
    eq = (ext.get("quote") or "").strip() or None
    if rec.get("quote") or rec.get("quote_status"):
        s.add("fidelity", "high", "quote", "record keeps a quote; quotes were removed at cl-6.rights' condition (12 Dec 2026)",
              record=rec.get("quote"))
    elif eq and IMP.QUOTE_REMOVED.lower() not in (rec.get("verification", {}).get("notes") or "").lower():
        s.add("fidelity", "medium", "verification.notes", "quote removed but the record does not note the removal")
    # author.note: ours, from corpus/author-notes.json; the page's bio is not in the record
    if "role_as_stated" in rec["author"]:
        s.add("fidelity", "high", "author.role_as_stated", "copied bio kept; dropped at cl-6.rights' condition (12 Dec 2026)")
    if rec["author"].get("note") != IMP.AUTHOR_NOTES.get(s.slug):
        s.add("fidelity", "high", "author.note", "note differs from corpus/author-notes.json",
              record=rec["author"].get("note"), expected=IMP.AUTHOR_NOTES.get(s.slug))
    pairs = [("headline", ext.get("headline"), rec.get("headline")),
             ("thesis", ext.get("thesis"), rec.get("thesis"))]
    pairs += [(f"claims[{i}]", e, r) for i, (e, r) in enumerate(zip(ext.get("claims", []), rec.get("claims") or []))]
    pairs += [(f"recommendations[{i}]", e, r) for i, (e, r) in enumerate(zip(ext.get("recommendations", []), rec.get("recommendations") or []))]
    for i, (e, r) in enumerate(zip(ext.get("predictions", []), rec.get("predictions") or [])):
        if IMP.HEADLINE_ECHO.get(s.slug, {}).get(i) == r.get("text"):
            s.add("fidelity", "info", f"predictions[{i}]", "reworded by hand: the extract's wording repeated the headline (cl-6.rights, 12 Dec 2026)")
            continue
        pairs.append((f"predictions[{i}]", e.replace("(checkable)", "").strip(), r.get("text")))
    for i, (e, r) in enumerate(zip(ext.get("organisations", []), rec.get("entities") or [])):
        pairs.append((f"entities[{i}].name", e.get("name"), r.get("name")))
        pairs.append((f"entities[{i}].said", e.get("role_in_piece") or "Named in the piece.", r.get("said")))
    for fld, want, rec_len in [("claims", "claims", "claims"), ("recommendations", "recommendations", "recommendations"),
                               ("predictions", "predictions", "predictions"), ("organisations", "organisations", "entities")]:
        if len(ext.get(want, [])) != len(rec.get(rec_len) or []):
            s.add("fidelity", "high", rec_len, f"count differs: extract {len(ext.get(want, []))}, record {len(rec.get(rec_len) or [])}")
    # numbers
    evid_all = ext.get("evidence", [])
    evid = [e for e in evid_all if not IMP.NOT_A_FIGURE.search(IMP.raw(e.get("figure")) or "")
            and IMP.IS_FIGURE.search(IMP.raw(e.get("figure")) or "")]
    for e in evid_all:
        if e not in evid:
            s.add("fidelity", "info", "numbers", f"not a figure, dropped on import and noted: {e.get('figure')}")
    nums = rec.get("numbers") or []
    figs = [n.get("value") for n in nums]
    if len(evid) != len(nums):
        s.add("fidelity", "high", "numbers", f"extract has {len(evid)} figures, record {len(nums)}")
    for i, (e, n) in enumerate(zip(evid, nums)):
        pairs.append((f"numbers[{i}].value", e["figure"], n.get("value")))
        pairs.append((f"numbers[{i}].measures", e.get("measures"), n.get("measures")))
        esrc = e.get("source")
        if esrc and n.get("source") not in (esrc, clean(esrc)):
            s.add("fidelity", "high", f"numbers[{i}].source", f"source '{n.get('source')}' vs extract '{esrc}'")
        elif not esrc and "unsourced" not in (n.get("source") or ""):
            s.add("fidelity", "high", f"numbers[{i}].source", "extract has no source; record should say 'author, unsourced'")
        elif esrc and n.get("source") != esrc:
            pairs.append((f"numbers[{i}].source", esrc, n.get("source")))
        if (n.get("source_url") or None) != (e.get("source_url") or None):
            s.add("fidelity", "high", f"numbers[{i}].source_url", f"link differs: record {n.get('source_url')} vs extract {e.get('source_url')}")
    for fld, before, after in pairs:
        if before is None and after is None:
            continue
        if before == after:
            continue
        page_wording = fld == "headline" or ".value" in fld or ".measures" in fld \
            or fld.endswith(".source") or fld.endswith(".name")
        surname = name.split()[-1]
        if page_wording and (IMP.raw(before) == after or IMP.neutral(IMP.raw(before), surname) == after):
            continue
        if not page_wording and IMP.neutral(IMP.clean(before, figs), surname) == after:
            if before != after:
                s.rewrites.append({"field": fld, "before": before, "after": after})
            if re.search(r"\b(\w+) \1\b", after, re.I) and not re.search(r"\b(\w+) \1\b", before, re.I):
                s.add("fidelity", "high", fld, "style rewrite broke the sentence", before=before, after=after)
            continue
        if clean(before) == after:
            s.rewrites.append({"field": fld, "before": before, "after": after})
            if fld.endswith(".value"):
                s.add("fidelity", "high", fld, "style rewrite changed a figure as written on the page",
                      before=before, after=after)
            elif (re.search(r"\b(\w+) \1\b", after, re.I) and not re.search(r"\b(\w+) \1\b", before, re.I)) \
                    or re.search(r"the majority of (will|are|is|do|does|have|has|can|to|say|said)\b", after):
                s.add("fidelity", "high", fld, "style rewrite broke the sentence",
                      before=before, after=after)
            elif fld == "headline":
                s.add("fidelity", "high", fld, "style rewrite changed the page's headline",
                      before=before, after=after)
            elif fld.endswith(".measures") and re.search(r"\bmostly\b|\bmost\b", before):
                s.add("fidelity", "medium", fld, "style rewrite changed a survey category or measure; check meaning",
                      before=before, after=after)
            elif re.search(r"\bmost (?=[A-Za-z])", before) and "the majority of" in after and not any(o in before for o, _ in STYLE["phrases"]):
                s.add("fidelity", "medium", fld, "generic 'most' -> 'the majority of' rewrite; check meaning and grammar",
                      before=before, after=after)
        else:
            s.add("fidelity", "high", fld, "record differs from extract beyond the house-style rewrites",
                  before=before, after=after)


# ---------------------------------------------------------------- 2. numbers

def check_numbers(s, rec, ext):
    s.ran("numbers")
    name = rec["author"]["name"]
    have = set()
    for i, n in enumerate(rec.get("numbers") or []):
        f = f"numbers[{i}]"
        src = (n.get("source") or "").strip()
        val = n.get("value", "")
        have |= numbers_in(val) | numbers_in(n.get("measures", ""))
        authorish = src.lower().startswith("author") or "unsourced" in src.lower() or src.lower() == "the author"
        if not src:
            s.add("numbers", "high", f, f"figure '{val}' has no source")
        elif not authorish:
            if n.get("as_cited_by") != name:
                s.add("numbers", "medium", f, f"figure '{val}' cites '{src}' but as_cited_by is '{n.get('as_cited_by')}', expected '{name}'")
            if not n.get("source_url"):
                s.add("numbers", "medium", f, f"figure '{val}' cites '{src}' with no link from the page; confirm the page names it")
        else:
            if n.get("as_cited_by"):
                s.add("numbers", "medium", f, f"author's own figure '{val}' carries as_cited_by")
            if n.get("source_url"):
                s.add("numbers", "low", f, f"figure '{val}' marked '{src}' yet has a link ({n['source_url']}); decide which")
        if re.search(r"no figure|^\s*$", val, re.I) or not re.search(r"\d|\b(" + "|".join(WORDNUM) + r"|half|third|quarter|fifth|dozens|hundreds|thousands|millions|first|seventh|double|tripled|doubled)\b", val, re.I):
            s.add("numbers", "low", f, f"evidence entry has no figure: '{val}'")
        if re.search(r"\(in linked article|referenced only via a link", val + " " + n.get("measures", ""), re.I):
            s.add("numbers", "medium", f, f"figure '{val}' is not stated in the piece (only in a link address); drop or re-check")
        if re.search(r"hypothetical|illustrative|\bif \d+", n.get("measures", ""), re.I) and not n.get("illustrative"):
            s.add("numbers", "medium", f, f"figure '{val}' is hypothetical but illustrative is not set")
    for fld, text in paraphrase_fields(rec):
        if fld.startswith(("numbers", "entities")):
            continue
        for phrase, cores in digit_phrases(text):
            if cores & have:
                continue
            if is_year(phrase):
                if phrase in ("2026", "2027"):
                    continue
                s.add("numbers", "low", fld, f"year '{phrase}' has no evidence entry", text=text)
            else:
                s.add("numbers", "medium", fld, f"'{phrase}' has no evidence entry in numbers", text=text)


# ---------------------------------------------------------------- 4. style

def check_style(s, rec):
    s.ran("style")
    q = rec.get("quote")
    if q:
        w = len(q.split())
        if w > 20:
            s.add("style", "high", "quote", f"quote is {w} words (max 20)")
        if EM in q:
            s.add("style", "low", "quote", "quote holds an em dash (verbatim, allowed; avoid when re-typing)")
    for path, text in all_strings(rec):
        if path in ("$.quote",) or path.startswith("$.verification"):
            continue
        if EM in text:
            s.add("style", "medium", path, "em dash", text=text)
    for fld, text in paraphrase_fields(rec):
        for m in BANNED_RE.finditer(text):
            s.add("style", "medium", fld, f"banned word '{m.group(0)}'", text=sentence_with(text, m.start()))
        for m in OTHER_SUPER_RE.finditer(text):
            s.add("style", "low", fld, f"superlative '{m.group(0)}' (rule says superlatives 'and so on')", text=sentence_with(text, m.start()))
        for m in PRONOUN_RE.finditer(text):
            s.add("style", "low", fld, f"pronoun '{m.group(0)}': confirm the page uses it for this person",
                  text=sentence_with(text, m.start()))


def all_strings(obj, path="$"):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from all_strings(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from all_strings(v, f"{path}[{i}]")


# ---------------------------------------------------------------- 5. people

NOTE_EXTRA = [
    (r"\bbased in\b|\blives in\b|\bborn\b|\bmarried\b|\b(wife|husband|mother|father|children|parent)\b", "personal detail"),
]


def check_people(s, rec, ext):
    """author.note is our own one-line note (cl-6.rights, 12 Dec 2026): role and organisation in our words."""
    s.ran("people")
    a = rec["author"]
    note = a.get("note") or ""
    if not note:
        s.add("people", "medium", "author.note", "no note")
        return
    words = len(note.split())
    if words > 12:
        s.add("people", "medium", "author.note", f"note is {words} words (max about 12)", text=note)
    for pat, what in NOTE_EXTRA:
        m = re.search(pat, note, re.I)
        if m:
            s.add("people", "medium", "author.note", f"{what}: '{m.group(0)}'", text=note)
    # wording, not names: drop capitalised words (organisation and place names) and short joiners,
    # then look for a run of four of the bio's own words in the note
    common = lambda t: [x for x in fold(re.sub(r"(?<!^)\b[A-Z][\w.&'-]*", " ", t)).replace(",", " ").replace(";", " ").rstrip(".").split()
                        if x not in ("the", "of", "at", "a", "an", "and", "for", "in")]
    bw, w = " ".join(common((ext or {}).get("author_role") or "")), common(note)
    copied = [" ".join(w[i:i + 4]) for i in range(len(w) - 3) if " ".join(w[i:i + 4]) in bw]
    if bw and copied:
        s.add("people", "medium", "author.note", "note copies the page's bio wording", text=note, bio_run=copied[:1])


# ---------------------------------------------------------------- 3. digest

def parse_digest(path):
    entries = []
    for ln, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.startswith("- "):
            continue
        body = line[2:]
        m = re.match(r"(?P<head>[^:]+?):\s*(?P<rest>.*)$", body)
        head, rest = (m.group("head"), m.group("rest")) if m else (body, "")
        slug = None
        sm = re.search(r",\s*([a-z0-9-]+(?:\.\.\.)?)\s*$", head)
        if sm and "-" in sm.group(1):
            slug = sm.group(1)
            head = head[:sm.start()]
        names = []
        for part in re.split(r",\s*| / ", head):
            om = re.match(r"(.+?)\s*\((.+)\)\s*$", part.strip())
            names.append((om.group(1).strip(), om.group(2).strip()) if om else (part.strip(), None))
        entries.append({"line": ln, "raw": line, "names": names, "slug": slug, "text": rest})
    return entries


def match_extract(entry, exts):
    hits = []
    if entry["slug"]:
        sl = entry["slug"].rstrip(".")
        hits = [k for k in exts if k == sl or (entry["slug"].endswith("...") and k.startswith(sl))]
        if hits:
            return hits
    byname = {fold(e["author"]): k for k, e in exts.items()}
    surname = defaultdict(list)
    for k, e in exts.items():
        surname[fold(e["author"]).split()[-1]].append(k)
    for n, _ in entry["names"]:
        fn = fold(n)
        if fn in byname:
            hits.append(byname[fn])
        else:
            cands = [k for k in surname.get(fn.split()[-1] if fn else "", [])
                     if fold(exts[k]["author"]).split()[0] == fn.split()[0]]
            hits += cands
    return hits


SOURCE_VOCAB = set()


def compare_digest(digest_path, exts, slugs, index):
    stop = {"The", "Report", "Institute", "Research", "Center", "Digital", "News", "Times", "New", "York", "Press",
            "Journalism", "Foundation", "Local", "Public", "Media", "Index", "Fund", "Impact", "Article", "Study",
            "Network", "Investment", "German", "Civic", "Action", "Census", "Needs", "Release", "Linked", "Chicago", "Forward", "Libraries", "Online"}
    for e in exts.values():
        for ev in e.get("evidence", []):
            for t in re.findall(r"\b[A-Z][A-Za-z]{2,}\b", ev.get("source") or ""):
                if t not in stop:
                    SOURCE_VOCAB.add(t)
    dis, agree, noext, unmatched = [], [], [], []
    listed = {fold(p["author"]): p["slug"] for p in index.get("pieces", [])}
    for en in parse_digest(digest_path):
        hits = match_extract(en, exts)
        dnums = [(p, c) for p, c in digit_phrases(en["text"]) if not is_year(p)]
        quotes = re.findall(r'"([^"]+)"', en["text"])
        if not hits and (dnums or quotes):
            unmatched.append({"line": en["line"], "digest": en["raw"][2:]})
        if not hits:
            missing = [n for n, _ in en["names"] if fold(n) in listed or not listed]
            if dnums or quotes:
                noext.append({"line": en["line"], "names": [n for n, _ in en["names"]], "digest": en["raw"][2:],
                              "note": "no extract for this author yet (pending); digest figures cannot be compared"})
            continue
        for k in hits:
            ext = exts[k]
            # name and organisation
            for n, org in en["names"]:
                if fold(n).split()[-1:] == fold(ext["author"]).split()[-1:] or fold(n) == fold(ext["author"]):
                    if n != ext["author"] and fold(n) == fold(ext["author"]):
                        dis.append(row(en, k, "low", "name", f"digest spells '{n}', extract '{ext['author']}' (diacritics)"))
                    elif n != ext["author"]:
                        dis.append(row(en, k, "low", "name", f"digest '{n}', extract '{ext['author']}'"))
                    if org:
                        bio = fold(ext.get("author_role"))
                        parts = [fold(p) for p in re.split(r"/", org)]
                        miss = [p for p in parts if p not in bio and ORG_ALIASES.get(p, "@@") not in bio]
                        if miss:
                            dis.append(row(en, k, "low", "organisation",
                                           f"digest gives '{org}'; extract bio: '{ext.get('author_role')}'"))
            if len(hits) > 1 and len(en["names"]) > 1:
                # multi-author line: only compare figures against the extract that holds them
                pass
            evid_text = " ".join(f"{e['figure']} {e['measures']}" for e in ext.get("evidence", []))
            body_text = " ".join([ext.get("thesis") or ""] + ext.get("claims", []) + ext.get("predictions", []) + ext.get("recommendations", []))
            enums = numbers_in(evid_text)
            bnums = numbers_in(body_text)
            segs = re.split(r";|->", en["text"])
            for phrase, cores in dnums:
                if cores & enums:
                    held = [e for e in ext.get("evidence", []) if cores & numbers_in(f"{e['figure']} {e['measures']}")]
                    seg = next((g for g in segs if re.search(r"(?<![\d,.])" + re.escape(phrase) + r"(?![\d,])", g)), en["text"])
                    agree.append({"slug": k, "digest": phrase, "digest_context": seg.strip(),
                                  "extract": [f"{e['figure']} | {e['measures']} | {e.get('source')}" for e in held]})
                    named = {t for t in SOURCE_VOCAB if re.search(r"\b" + re.escape(t) + r"\b", seg)}
                    for t in named:
                        if not any(t.lower() in (e.get("source") or "").lower() for e in held):
                            dis.append(row(en, k, "medium", "source",
                                           f"digest ties '{phrase}' to {t} ('{seg.strip()}'); extract source: "
                                           + "; ".join(f"'{e['figure']}' <- {e.get('source')}" for e in held)))
                    continue
                if len(hits) > 1:
                    continue  # attributed to a group; checked against whichever extract holds it below
                sev = "medium" if cores & bnums else "high"
                where = "in the extract's paraphrase but not its evidence list" if cores & bnums else "not in the extract at all"
                dis.append(row(en, k, sev, "figure", f"digest figure '{phrase}' is {where}"))
            # sources the digest names in brackets
            for src in re.findall(r"\(([^)]*\d{4}[^)]*|[^)]*(?:study|Gallup|Pew|Reuters|Chartbeat)[^)]*)\)", en["text"]):
                if not re.search(r"[A-Z][A-Za-z]{2,}|study", src):
                    continue
                src_x = src.replace("DNR", "Digital News Report")
                srcs = " ".join(e.get("source") or "" for e in ext.get("evidence", []))
                toks = [t for t in re.findall(r"[A-Za-z]{3,}", src_x) if t.lower() not in ("unnamed", "study")]
                if "unnamed" in src.lower():
                    if not re.search(r"unnamed", srcs, re.I):
                        dis.append(row(en, k, "medium", "source", f"digest says source '{src}'; extract sources: {srcs}"))
                elif toks and not all(fold(t) in fold(srcs) for t in toks):
                    dis.append(row(en, k, "medium", "source", f"digest names source '{src}'; extract sources: '{srcs}'"))
            for q in quotes:
                eq = ext.get("quote") or ""
                allt = eq + " " + body_text
                if fold(q).strip(" .") in fold(eq):
                    continue
                if len(q.split()) <= 3 and fold(q) in fold(allt):
                    continue  # a key phrase the digest quotes, present in the extract
                dis.append(row(en, k, "low", "quote",
                               f"digest quotes \"{q}\"; extract quote is \"{eq}\"" + ("" if fold(q) in fold(allt) else "; the digest's words are not in the extract")))
        if len(hits) > 1 and len(en["names"]) > 1:
            for phrase, cores in dnums:
                holders = [k for k in hits if cores & numbers_in(" ".join(f"{e['figure']} {e['measures']}" for e in exts[k].get("evidence", [])))]
                if not holders:
                    dis.append(row(en, ",".join(hits), "medium", "figure",
                                   f"digest figure '{phrase}' (group line) is in none of these extracts' evidence"))
                elif len(holders) < len(hits):
                    agree.append({"slug": ",".join(holders), "digest": phrase, "note": "group line; held by this extract only"})
    for d in dis:
        for k in d["slug"].split(","):
            if k in slugs:
                slugs[k].add("digest", d["severity"], f"digest:{d['kind']}", d["message"], digest_line=d["line"])
    for k in slugs:
        slugs[k].ran("digest")
    noext += [dict(u, note="no extract matched by slug or name") for u in unmatched if u["line"] not in {n["line"] for n in noext}]
    return dis, agree, noext


def row(en, k, sev, kind, msg):
    return {"line": en["line"], "slug": k, "severity": sev, "kind": kind, "message": msg}


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extracts", default=str(NOTES / "extracts"))
    ap.add_argument("--digest", default=str(NOTES / "digest.md"))
    a = ap.parse_args()
    exdir = Path(a.extracts)
    exts = {json.loads(f.read_text())["slug"]: json.loads(f.read_text())
            for f in sorted(exdir.glob("*.json")) if f.name != "index.json"}
    index = json.loads((exdir / "index.json").read_text()) if (exdir / "index.json").exists() else {}
    recs = {f.stem: json.loads(f.read_text()) for f in sorted(RECORDS.glob("*.json"))}
    commits = sorted({m.group(1) for r in recs.values()
                      for m in [re.search(r"@([0-9a-f]+):", r.get("verification", {}).get("extract", ""))] if m})
    commit = ",".join(commits) or "unknown"
    slugs = {}
    for k, rec in recs.items():
        s = slugs[k] = Slug(k)
        ext = exts.get(k)
        if ext is None:
            s.add("fidelity", "high", "slug", "no extract for this record")
        else:
            check_fidelity(s, rec, ext)
        check_numbers(s, rec, ext)
        check_style(s, rec)
        check_people(s, rec, ext)
    orphans = sorted(set(exts) - set(recs))
    dis, agree, noext = compare_digest(a.digest, exts, slugs, index)

    counts = Counter(i["severity"] for s in slugs.values() for i in s.issues)
    by_check = defaultdict(Counter)
    for s in slugs.values():
        for i in s.issues:
            by_check[i["check"]][i["severity"]] += 1
    rewrites = [{"slug": s.slug, **r} for s in slugs.values() for r in s.rewrites]
    report = {
        "generated_by": "tools/factcheck.py",
        "inputs": {"records": str(RECORDS.relative_to(CELL)), "extracts": str(exdir), "digest": a.digest,
                   "extract_commit": commit},
        "summary": {"records": len(recs), "extracts": len(exts), "listed_in_index": len(index.get("pieces", [])),
                    "extracts_without_record": orphans,
                    "issues_by_severity": {k: counts.get(k, 0) for k in SEV_ORDER},
                    "issues_by_check": {k: dict(v) for k, v in sorted(by_check.items())},
                    "slugs_clean": sorted(k for k, s in slugs.items() if not s.issues),
                    "style_rewrites": len(rewrites)},
        "digest": {"disagreements": dis, "agreements": agree, "not_comparable": noext},
        "slugs": {k: {"checks": {c: ("pass" if ok else "issues") for c, ok in sorted(s.checks.items())},
                      "passed": sorted(c for c, ok in s.checks.items() if ok),
                      "issues": sorted(s.issues, key=lambda i: SEV_ORDER[i["severity"]]),
                      "style_rewrites": s.rewrites}
                  for k, s in sorted(slugs.items())},
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    (OUT / "report.md").write_text(markdown(report, slugs, rewrites))
    print(json.dumps(report["summary"]["issues_by_severity"]), f"digest disagreements {len(dis)}")


def md_escape(t):
    return (t or "").replace("|", "\\|").replace("\n", " ")


def markdown(report, slugs, rewrites):
    sm = report["summary"]
    c = sm["issues_by_severity"]
    L = ["# Fact-check: Predictions 2027 records", "",
         f"Records {sm['records']}, extracts {sm['extracts']} (commit {report['inputs']['extract_commit']}), listed on the collection page {sm['listed_in_index']}. "
         "Checked against the lead's extracts and digest only; no page was fetched. The records keep no quotes and no copied bios (cl-6.rights, 12 Dec 2026).", "",
         f"Issues: high {c['high']}, medium {c['medium']}, low {c['low']}, info {c['info']}. "
         f"Records with no issues: {len(sm['slugs_clean'])}.", "",
         "| Check | high | medium | low | info |", "|---|---|---|---|---|"]
    for k, v in sm["issues_by_check"].items():
        L.append(f"| {k} | {v.get('high', 0)} | {v.get('medium', 0)} | {v.get('low', 0)} | {v.get('info', 0)} |")
    L += ["", "## High and medium issues", ""]
    for k, s in sorted(slugs.items()):
        hm = [i for i in s.issues if i["severity"] in ("high", "medium") and i["check"] != "digest"]
        if not hm:
            continue
        L.append(f"**{k}**")
        for i in sorted(hm, key=lambda i: SEV_ORDER[i["severity"]]):
            extra = ""
            if "before" in i:
                extra = f" ('{i['before']}' -> '{i['after']}')"
            L.append(f"- {i['severity']}, {i['field']}: {i['message']}{extra}")
        L.append("")
    L += ["## Digest against extracts", "",
          "Figures, sources and quotes in the lead's digest that do not match the extract. Each is a lead to re-check on the page.", ""]
    for d in sorted(report["digest"]["disagreements"], key=lambda d: (SEV_ORDER[d["severity"]], d["line"])):
        L.append(f"- {d['severity']}, {d['slug']} (digest line {d['line']}), {d['kind']}: {d['message']}")
    L += ["", f"Digest figures that agree with an extract: {len(report['digest']['agreements'])}.", ""]
    if report["digest"]["not_comparable"]:
        L.append("Digest lines with figures or quotes but no extract yet:")
        for n in report["digest"]["not_comparable"]:
            L.append(f"- line {n['line']}: {md_escape(n['digest'])}")
        L.append("")
    L += ["## Pronouns to confirm", ""]
    for k, s in sorted(slugs.items()):
        for i in s.issues:
            if i["check"] == "style" and i["message"].startswith("pronoun"):
                L.append(f"- {k}, {i['field']}: {i['message'].split(':')[0]} in \"{i['text']}\"")
    L += ["", "## Style rewrites (before -> after)", "",
          "Applied by tools/import_extracts.py from corpus/style-overrides.json. Skim for changed meaning.", ""]
    for r in rewrites:
        L.append(f"- {r['slug']}, {r['field']}:  ")
        L.append(f"  before: {r['before']}  ")
        L.append(f"  after: {r['after']}")
    L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    main()
