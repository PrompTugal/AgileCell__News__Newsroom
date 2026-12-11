#!/usr/bin/env python3
"""Build the phase 3 analysis files from the corpus and the analyst's hand judgement.

Reads:
  corpus/corpus.json                    the records (mechanical source of truth)
  analysis/judgement/themes.json        theme labels, summaries and per-piece assignments
  analysis/judgement/relations.json     between-piece edges (supports, extends, and the three disagreement
                                        types: incompatible, tension, complementary)
  analysis/judgement/disagreements.json the nine disagreements, side by side, each with a type and a reason
  analysis/judgement/evidence.json      corrections to a record's evidence_type, with notes
  analysis/judgement/stakes.json        where the author's stated organisation gains
  analysis/judgement/checkable.json     how to check each checkable prediction

Writes, in analysis/:
  themes.json, relations.json, disagreements.json, evidence.json, stakes.json,
  checkable.json, checkable.md, and the counts block in README.md.

Counts are mechanical; judgement stays in the judgement files. When new records arrive, run
this again: pieces with no judgement yet fall back to the record's own values and are listed
as pending in the output and on stderr. Edges or sides that name a slug not in the corpus are
dropped with a warning.

  python3 analysis/build.py [--cell DIR] [--strict]
"""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

CELL = Path(__file__).resolve().parent.parent
THEME_IDS = ["ai-must-pay", "agents-as-readers", "builders-and-open-models",
             "provenance-and-proof-of-human", "sceptics-and-offline", "business-models", "the-rest"]
EVIDENCE_TYPES = ["data", "mixed", "anecdote", "opinion"]  # the type of evidence, not its quality
DISAGREE = ["incompatible", "tension", "complementary"]  # until 2026-12-11 one type, "contradicts"
RELS = {"supports", "extends", *DISAGREE}
BANNED = re.compile(r"\b(perfect|perfectly|best|most|largest|unusually|simple|almost|mostly)\b", re.I)
UNSOURCED = ("author", "unnamed", "not stated")

warnings = []


def warn(msg):
    warnings.append(msg)
    print("warning:", msg, file=sys.stderr)


def load(path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def named_sources(rec):
    return sorted({n["source"] for n in rec.get("numbers") or []
                   if n.get("source") and not n["source"].lower().startswith(UNSOURCED)})


def clean(text):
    return re.sub(r"\s+\.$", ".", (text or "").strip())


def build_themes(records, judge):
    labels = {t["id"]: t for t in judge.get("themes", [])}
    assign = judge.get("assignments", {})
    final, pending, changed = OrderedDict(), [], []
    for r in records:
        s = r["slug"]
        if s in assign:
            ids = assign[s]
        else:
            ids = [t for t in r.get("themes") or [] if t in THEME_IDS][:2] or ["the-rest"]
            pending.append(s)
        bad = [t for t in ids if t not in THEME_IDS]
        if bad or not 1 <= len(ids) <= 2:
            raise SystemExit(f"themes: {s} has invalid assignment {ids}")
        final[s] = ids
        if sorted(ids) != sorted(r.get("themes") or []):
            changed.append({"slug": s, "import": r.get("themes") or [], "now": ids})
    for s in assign:
        if s not in final:
            warn(f"themes: assignment for {s}, which is not in the corpus; ignored")
    if pending:
        warn(f"themes: {len(pending)} piece(s) without a theme judgement, using the record's themes: {pending}")
    themes = []
    for tid in THEME_IDS:
        t = labels.get(tid, {"label": tid, "summary": ""})
        slugs = [s for s, ids in final.items() if tid in ids]
        themes.append({"id": tid, "label": t["label"], "summary": t["summary"], "slugs": slugs, "count": len(slugs)})
    return {"note": "Membership re-judged from content; a piece sits in one or two themes, so counts sum to more than the pieces.",
            "pieces": len(records), "themes": themes, "assignments": final,
            "changed_from_import": changed, "pending_judgement": pending}, final


def build_relations(rels, by_slug):
    kept = []
    for i, r in enumerate(rels):
        if r.get("rel") not in RELS:
            raise SystemExit(f"relations[{i}]: bad rel {r.get('rel')}")
        missing = [x for x in (r.get("from_slug"), r.get("to_slug")) if x not in by_slug]
        if missing:
            warn(f"relations[{i}]: {missing} not in the corpus; skipped")
            continue
        if r["from_slug"] == r["to_slug"]:
            raise SystemExit(f"relations[{i}]: a piece cannot relate to itself")
        if r["rel"] in DISAGREE and not r.get("reason"):
            raise SystemExit(f"relations[{i}]: a {r['rel']} edge needs a one-line reason")
        kept.append({k: r[k] for k in ("from_slug", "to_slug", "rel", "why", "reason", "was", "relabelled") if k in r})
    pairs = Counter(tuple(sorted((r["from_slug"], r["to_slug"]))) for r in kept)
    for p, n in pairs.items():
        if n > 1:
            warn(f"relations: {n} edges between {p}")
    return kept


def build_disagreements(judge, by_slug):
    out = []
    for c in judge.get("disagreements", []):
        c = json.loads(json.dumps(c))
        if c.get("type") not in DISAGREE or not c.get("reason"):
            raise SystemExit(f"disagreements/{c.get('id')}: needs a type ({', '.join(DISAGREE)}) and a reason")
        for side in ("a", "b"):
            keep = [s for s in c[side]["slugs"] if s in by_slug]
            for s in set(c[side]["slugs"]) - set(keep):
                warn(f"disagreements/{c['id']}/{side}: {s} not in the corpus; dropped")
            c[side]["slugs"] = keep
            c[side]["authors"] = [by_slug[s]["author"]["name"] for s in keep]
        out.append(c)
    return {"note": judge.get("note", ""), "types": {
                "incompatible": "both cannot be true",
                "tension": "pull in different directions but can coexist",
                "complementary": "different approaches that can coexist and even help each other"},
            "disagreements": out}


def build_evidence(records, judge, themes_of):
    over = judge.get("overrides", {})
    rows, flags = [], []
    for r in records:
        s, recorded = r["slug"], r.get("evidence_type")
        src = named_sources(r)
        nums = len(r.get("numbers") or [])
        if s in over:
            etype, note = over[s]["evidence_type"], over[s]["note"]
        else:
            etype = recorded
            note = (f"As recorded: {nums} figure(s), {len(src)} with a named source"
                    + (f" ({'; '.join(src)})." if src else "."))
            if recorded in ("opinion", "anecdote") and src:
                flags.append(s)
        if etype not in EVIDENCE_TYPES:
            raise SystemExit(f"evidence: {s} has evidence_type {etype}")
        rows.append({"slug": s, "author": r["author"]["name"], "evidence_type": etype,
                     "recorded": recorded, "corrected": etype != recorded, "note": note})
    if flags:
        warn(f"evidence: rated opinion/anecdote but cite a named source, no judgement yet: {flags}")
    by_theme = OrderedDict((t, OrderedDict((k, 0) for k in EVIDENCE_TYPES)) for t in THEME_IDS)
    for row in rows:
        for t in themes_of[row["slug"]]:
            by_theme[t][row["evidence_type"]] += 1
    summary = {"pieces": len(rows),
               "by_type": OrderedDict((k, sum(1 for x in rows if x["evidence_type"] == k)) for k in EVIDENCE_TYPES),
               "corrected": sum(1 for x in rows if x["corrected"]),
               "by_theme": by_theme,
               "to_review": flags}
    return {"note": "The type of evidence a piece offers, not a measure of its quality. Types: data (rests on named figures), mixed (some named sources plus argument or own experience), "
                    "anecdote (examples and own experience), opinion (argument). A piece citing a named study or report is at least mixed.",
            "records": rows, "summary": summary}


def build_stakes(records, judge):
    st = judge.get("stakes", {})
    rows, pending = [], []
    for r in records:
        gain = st.get(r["slug"])
        if gain is None:
            pending.append(r["slug"])
            gain = "pending judgement"
        rows.append({"slug": r["slug"], "author": r["author"]["name"],
                     "role_as_stated": r["author"].get("role_as_stated"), "gain": gain})
    if pending:
        warn(f"stakes: {len(pending)} piece(s) without a judgement: {pending}")
    return {"note": judge.get("note", ""), "stakes": rows,
            "summary": {"pieces": len(rows), "none_evident": sum(1 for x in rows if x["gain"] == "none evident"),
                        "pending": pending}}


FROZEN_KEYS = ("slug", "prediction", "criterion", "deadline", "evidence_allowed", "operationalised")


def frozen_digest(items):
    """sha256 of the frozen content: per item, the keys in FROZEN_KEYS, as compact sorted JSON (UTF-8)."""
    canon = [{k: it.get(k) for k in FROZEN_KEYS} for it in items]
    return hashlib.sha256(json.dumps(canon, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def build_checkable(records, judge):
    how = judge.get("how", {})
    frozen = judge.get("frozen", {})
    items = []
    for r in records:
        for i, p in enumerate(r.get("predictions") or []):
            if not p.get("checkable"):
                continue
            key = f"{r['slug']}#{i}"
            fz = frozen.get(key, {})
            items.append({"slug": r["slug"], "author": r["author"]["name"], "prediction": clean(p["text"]),
                          "how_to_check": how.get(key, "pending: method not yet written"),
                          "criterion": fz.get("criterion"), "deadline": fz.get("deadline"),
                          "evidence_allowed": fz.get("evidence_allowed"), "operationalised": fz.get("operationalised"),
                          "link": r["url"], "score_in": "December 2027", "result": None})
            if key not in how:
                warn(f"checkable: no method for {key}")
            if not (fz.get("criterion") and fz.get("deadline") and fz.get("evidence_allowed")):
                warn(f"checkable: {key} has no frozen criterion, deadline and evidence allowed")
    for key in how:
        s, _, i = key.partition("#")
        if not any(x["slug"] == s for x in items):
            warn(f"checkable: method for {key}, which is not a checkable prediction in the corpus")
    digest = frozen_digest(items)
    if judge.get("frozen_sha256") != digest:
        warn(f"checkable: frozen content has sha256 {digest}, judgement records {judge.get('frozen_sha256')}; "
             "a frozen criterion, deadline, evidence rule or prediction text changed")
    return {"note": "Every prediction the records flag as checkable, to score in December 2027. Criterion, deadline and "
                    "evidence allowed were frozen on " + str(judge.get("frozen_on")) + ", before any result; "
                    "'operationalised' says where we made a vague prediction measurable (our choice).",
            "frozen": {"on": judge.get("frozen_on"), "sha256": digest, "scoring_rules": judge.get("scoring_rules"),
                       "digest_of": "sha256 of compact, key-sorted UTF-8 JSON of [{" + ", ".join(FROZEN_KEYS) + "} per item, in order]"},
            "count": len(items), "items": items}


def checkable_md(chk):
    fz = chk["frozen"]
    lines = ["# Checkable predictions, to score in December 2027", "",
             f"{chk['count']} predictions the records flag as checkable. Generated by `analysis/build.py` from "
             "`corpus/corpus.json` and `analysis/judgement/checkable.json`; do not edit by hand.", "",
             f"**Frozen on {fz['on']}**, before any result: each prediction's criterion, deadline and the evidence "
             f"allowed. sha256 of the frozen content: `{fz['sha256']}` ({fz['digest_of']}). "
             "Where a prediction is vague, \"Our choice\" says how we made it measurable; that is our reading, "
             "not the author's.", "", fz["scoring_rules"] or "", "",
             "| # | Author | Prediction | Criterion | Deadline | Evidence allowed | Result |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    for n, it in enumerate(chk["items"], 1):
        cell = lambda x: (x or "").replace("|", "\\|")
        crit = cell(it["criterion"]) + (" Our choice: " + cell(it["operationalised"]).removeprefix("Our choice: ") if it.get("operationalised") else "")
        lines.append(f"| {n} | [{it['author']}]({it['link']}) | {cell(it['prediction'])} | {crit} | {it['deadline']} | "
                     f"{cell(it['evidence_allowed'])} | |")
    return "\n".join(lines) + "\n"


def counts_block(records, themes, rels, contra, ev, stakes, chk):
    rc = Counter(r["rel"] for r in rels)
    lines = ["<!-- counts:start (generated by analysis/build.py) -->",
             f"- Pieces in the corpus: {len(records)}.",
             "- Themes (a piece may sit in two): " + ", ".join(f"{t['label']} {t['count']}" for t in themes["themes"]) + ".",
             f"- Theme assignments changed from the import: {len(themes['changed_from_import'])}.",
             f"- Relations: {len(rels)} ({rc['supports']} supports, {rc['extends']} extends, "
             f"{sum(rc[t] for t in DISAGREE)} disagreements: {rc['incompatible']} incompatible, {rc['tension']} tension, "
             f"{rc['complementary']} complementary).",
             f"- Disagreements: {len(contra['disagreements'])} ("
             + ", ".join(f"{sum(1 for c in contra['disagreements'] if c['type'] == t)} {t}" for t in DISAGREE) + ").",
             "- Type of evidence: " + ", ".join(f"{k} {v}" for k, v in ev["summary"]["by_type"].items())
             + f"; {ev['summary']['corrected']} corrected from the record.",
             f"- Stakes: {stakes['summary']['none_evident']} none evident; {len(stakes['summary']['pending'])} pending.",
             f"- Checkable predictions: {chk['count']}.",
             "<!-- counts:end -->"]
    return "\n".join(lines)


def style_check(cell):
    texts = []
    for name in ("themes.json", "relations.json", "disagreements.json", "evidence.json", "stakes.json", "checkable.json"):
        d = load(cell / "analysis" / "judgement" / name)
        if d is None:
            continue
        def walk(x, key=None):
            if isinstance(x, dict):
                for k, v in x.items():
                    walk(v, k)
            elif isinstance(x, list):
                for v in x:
                    walk(v, key)
            elif isinstance(x, str) and key not in ("from_slug", "to_slug", "id", "slugs", "was") and not re.fullmatch(r"[a-z0-9-]+", x):
                texts.append((name, x))
        walk(d)
    for name in ("gaps.md", "README.md"):
        p = cell / "analysis" / name
        if p.exists():
            body = re.sub(r"https?://\S+|`[^`]*`|\([a-z0-9/#.-]+\)", "", p.read_text(encoding="utf-8"))
            texts.append((name, body))
    for name, t in texts:
        if "—" in t:
            warn(f"style: em dash in {name}: {t[:80]}")
        for m in BANNED.finditer(t):
            warn(f"style: '{m.group(0)}' in {name}: ...{t[max(0, m.start() - 40):m.end() + 40]}...")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cell", type=Path, default=CELL)
    ap.add_argument("--strict", action="store_true", help="exit non-zero on any warning")
    a = ap.parse_args()
    cell, an = a.cell, a.cell / "analysis"
    j = lambda n: load(an / "judgement" / n, {})
    records = load(cell / "corpus" / "corpus.json")["records"]
    by_slug = {r["slug"]: r for r in records}

    themes, themes_of = build_themes(records, j("themes.json"))
    rels = build_relations(load(an / "judgement" / "relations.json", []), by_slug)
    contra = build_disagreements(j("disagreements.json"), by_slug)
    ev = build_evidence(records, j("evidence.json"), themes_of)
    stakes = build_stakes(records, j("stakes.json"))
    chk = build_checkable(records, j("checkable.json"))

    write_json(an / "themes.json", themes)
    write_json(an / "relations.json", rels)
    write_json(an / "disagreements.json", contra)
    write_json(an / "evidence.json", ev)
    write_json(an / "stakes.json", stakes)
    write_json(an / "checkable.json", chk)
    (an / "checkable.md").write_text(checkable_md(chk), encoding="utf-8")

    readme = an / "README.md"
    block = counts_block(records, themes, rels, contra, ev, stakes, chk)
    if readme.exists():
        body = readme.read_text(encoding="utf-8")
        new = re.sub(r"<!-- counts:start.*?<!-- counts:end -->", block, body, flags=re.S)
        if new == body and block not in body:
            warn("README.md has no counts markers; counts not written")
        readme.write_text(new, encoding="utf-8")
    style_check(cell)
    print(block)
    if a.strict and warnings:
        sys.exit(1)


if __name__ == "__main__":
    main()
