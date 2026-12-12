#!/usr/bin/env python3
"""Assemble the Predictions 2027 vault working tree.

Copies the cell's data into OUT_DIR in the vault layout and injects a compact data bundle into
vault/index.html's FALLBACK placeholder, then runs the vault-app contract checks:
  - no <link href>, <script src>, <img src>, <iframe src>, <source src> or @import against vault paths;
  - the inlined script parses (node --check);
  - the injected JSON has no raw newline and cannot close the script tag.

Layout written:
  index.html  app.json  README.md  RECOUNT.md (each headline number, its file and a recount command)
  data/corpus.json  data/records/<slug>.json
  data/graphs/{prediction,author}/<id>.json  data/graphs/corpus.json
  data/rdf/{prediction,author}/<id>.ttl  data/rdf/corpus.ttl  data/rdf/*.rq (SPARQL examples)
  data/schema/*            the record schema and the graph vocabulary
  analysis/*               the analyst's files, as written
  visuals/infographics/<slug>.png  visuals/charts/*.svg
  build/                   how the vault was built: vault/build/* (README, metadata.json with the cell commit
                           added, brief, digest-note, prompts) plus the cell's tools/*.py, analysis/build.py,
                           analysis/judgement/, articles/check.py and promptugal/check.mjs, copied now
  reviews/                 vault/reviews/: the external review records and the newsroom's answers (copied
                           there by tools/fetch_reviews.py), with a README on how the cell answered

Only these managed paths are replaced in OUT_DIR; anything else there (for example sgit's own
metadata) is left alone. Does not commit or push.

Usage: python3 tools/build_vault.py OUT_DIR [--cell DIR] [--app DIR] [--charts] [--max-bundle-mb N]
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

PLACEHOLDER = "const FALLBACK = /*__DATA__*/{};"
NOT_IN_VAULT = ["digest.md"]  # build/ files kept out of the vault (cl-6.rights, 12 Dec 2026)
MANAGED = ["index.html", "app.json", "README.md", "RECOUNT.md", "data", "analysis", "visuals", "articles", "video", "promptugal",
           "build", "reviews"]


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        if os.path.exists(path):
            print("  warning: could not read %s: %s" % (path, e))
        return None


def copy_glob(pattern, dest_dir, written):
    n = 0
    for src in sorted(glob.glob(pattern)):
        if os.path.isfile(src):
            os.makedirs(dest_dir, exist_ok=True)
            shutil.copy2(src, os.path.join(dest_dir, os.path.basename(src)))
            written.append(os.path.join(dest_dir, os.path.basename(src)))
            n += 1
    return n


def cell_commit(cell):
    """The cell's git commit, and whether the cell folder has uncommitted changes."""
    try:
        head = subprocess.run(["git", "-C", cell, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "-C", cell, "status", "--porcelain", "--", "."], capture_output=True, text=True).stdout.strip())
        return head, dirty
    except (OSError, subprocess.CalledProcessError):
        return None, None


def write_build(cell, src_vault, out, written):
    """build/: the files in vault/build/, plus the tools and judgement the data was built with."""
    b = os.path.join(out, "build")
    n = copy_glob(os.path.join(src_vault, "build", "*"), b, written)
    # cl-6.rights (T-0003, 12 Dec 2026): the lead's digest holds short quoted phrases and never goes into the
    # vault; build/digest-note.md says where it is kept.
    for name in NOT_IN_VAULT:
        p = os.path.join(b, name)
        if os.path.exists(p):
            os.remove(p)
            written.remove(p)
            n -= 1
    n += copy_glob(os.path.join(cell, "tools", "*.py"), os.path.join(b, "tools"), written)
    n += copy_glob(os.path.join(cell, "analysis", "build.py"), os.path.join(b, "analysis"), written)
    n += copy_glob(os.path.join(cell, "analysis", "judgement", "*.json"), os.path.join(b, "analysis", "judgement"), written)
    n += copy_glob(os.path.join(cell, "articles", "check.py"), os.path.join(b, "articles"), written)
    n += copy_glob(os.path.join(cell, "promptugal", "check.mjs"), os.path.join(b, "promptugal"), written)
    meta_path = os.path.join(b, "metadata.json")
    meta = load(meta_path)
    if meta is not None:
        head, dirty = cell_commit(cell)
        meta["vault_built_from"] = {"repo": "PrompTugal/AgileCell__News__Newsroom", "commit": head,
                                    "uncommitted_changes": dirty}
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
            f.write("\n")
    return n


def copy_tree(src, dest, written):
    n = 0
    for root, _, files in os.walk(src):
        for name in sorted(files):
            rel = os.path.relpath(os.path.join(root, name), src)
            os.makedirs(os.path.dirname(os.path.join(dest, rel)), exist_ok=True)
            shutil.copy2(os.path.join(root, name), os.path.join(dest, rel))
            written.append(os.path.join(dest, rel))
            n += 1
    return n


def read_graphs(cell, kind):
    out = {}
    for p in sorted(glob.glob(os.path.join(cell, "graphs", kind, "*.json"))):
        g = load(p)
        if isinstance(g, dict) and isinstance(g.get("nodes"), list):
            out[os.path.splitext(os.path.basename(p))[0]] = g
    return out


def build_bundle(cell, max_bytes):
    corpus = load(os.path.join(cell, "corpus", "corpus.json")) or {"records": []}
    analysis = {}
    for key, names in (("evidence", ["evidence.json", "evidence_strength.json", "evidence-strength.json"]),
                       ("disagreements", ["disagreements.json"]), ("themes", ["themes.json"])):
        for n in names:
            d = load(os.path.join(cell, "analysis", n))
            if d is not None:
                analysis[key] = d
                break
    infographics = sorted(os.path.splitext(os.path.basename(p))[0]
                          for p in glob.glob(os.path.join(cell, "visuals", "infographics", "*.png")))
    charts = {}
    for p in sorted(glob.glob(os.path.join(cell, "visuals", "charts", "*.svg"))):
        with open(p, encoding="utf-8") as f:
            charts[os.path.basename(p)] = f.read()
    bundle = {
        "built_at": corpus.get("built_at"),
        "corpus": corpus,
        "graphs": {"prediction": read_graphs(cell, "prediction"), "author": read_graphs(cell, "author"),
                   "corpus": load(os.path.join(cell, "graphs", "corpus.json"))},
        "analysis": analysis,
        "infographics": infographics,
        "charts": charts,
    }
    compact = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
    dropped = []
    # Keep the page light: drop bulk from the inlined copy, author graphs first. The app reads the full
    # files from the vault with sg.vfs.readText, so only a saved-out page loses them.
    for key in ("author", "prediction", "charts"):
        if len(compact.encode()) <= max_bytes:
            break
        if key == "charts":
            bundle["charts"] = {}
        else:
            bundle["graphs"][key] = {}
        dropped.append(key)
        compact = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
    return bundle, compact, dropped


def inject(html, compact):
    assert html.count(PLACEHOLDER) == 1, "FALLBACK placeholder not found exactly once in index.html"
    assert "\n" not in compact, "raw newline leaked into the bundle"
    safe = compact.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return html.replace(PLACEHOLDER, "const FALLBACK = /*__DATA__*/" + safe + ";")


CONTRACT = [
    (r"<link\b[^>]*\bhref\s*=\s*[\"']?(?!https?:|data:|#)[^\"'\s>]+", "<link href> against a vault path"),
    (r"<script\b[^>]*\bsrc\s*=", "<script src>"),
    (r"<img\b[^>]*\bsrc\s*=\s*[\"']?(?!data:|https?:)", "<img src> in markup"),
    (r"<iframe\b[^>]*\bsrc\s*=", "<iframe src>"),
    (r"<source\b[^>]*\bsrc\s*=", "<source src>"),
    (r"@import\b", "CSS @import"),
    (r"\bnew\s+Worker\s*\(", "new Worker()"),
    (r"\bfetch\s*\(", "fetch() (use sg.vfs.readText)"),
    (r"location\.hash\s*=", "location.hash routing"),
]


def check_contract(html):
    problems = []
    # Check the page with the inlined data blanked, so text inside the data cannot trip the scan.
    shell = re.sub(r"const FALLBACK = /\*__DATA__\*/.*?;\n", "const FALLBACK = {};\n", html, count=1, flags=re.S)
    for pat, what in CONTRACT:
        for m in re.finditer(pat, shell, flags=re.I):
            problems.append("%s: %s" % (what, shell[m.start():m.start() + 80]))
    scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", html, flags=re.S | re.I)
    if len(scripts) != 1:
        problems.append("expected one inline <script>, found %d" % len(scripts))
    node = shutil.which("node")
    if not node:
        problems.append("node not found; script syntax not checked")
    else:
        for body in scripts:
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
                f.write(body)
                tmp = f.name
            try:
                r = subprocess.run([node, "--check", tmp], capture_output=True, text=True)
                if r.returncode != 0:
                    problems.append("script syntax: " + (r.stderr or r.stdout).strip()[:400])
            finally:
                os.unlink(tmp)
    if "sg-app-ready" not in html:
        problems.append("no sg-app-ready message")
    return problems


def human(n):
    return "%.1f KB" % (n / 1024) if n < 1024 * 1024 else "%.2f MB" % (n / 1024 / 1024)


def dir_size(path):
    total = 0
    for root, _, files in os.walk(path):
        total += sum(os.path.getsize(os.path.join(root, f)) for f in files)
    return total


def main(argv=None):
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description="Assemble the Predictions 2027 vault working tree.")
    ap.add_argument("out", help="vault working tree to write into (created if missing)")
    ap.add_argument("--cell", default=os.path.dirname(here), help="the cell folder (default: parent of tools/)")
    ap.add_argument("--app", default=os.path.join(os.path.dirname(here), "vault"),
                    help="folder holding index.html, app.json, README.md and RECOUNT.md (default: <tools>/../vault)")
    ap.add_argument("--charts", action="store_true", help="run tools/charts.py first")
    ap.add_argument("--max-bundle-mb", type=float, default=4.0, help="cap for the inlined data copy")
    a = ap.parse_args(argv)
    cell, out = os.path.abspath(a.cell), os.path.abspath(a.out)
    src_vault = os.path.abspath(a.app)
    if out == src_vault or out == cell:
        sys.exit("refusing to build into the cell or its vault/ source folder")
    if a.charts:
        sys.path.insert(0, here)
        import charts
        charts.main(["--cell", cell])

    os.makedirs(out, exist_ok=True)
    for name in MANAGED:
        p = os.path.join(out, name)
        if os.path.isdir(p):
            shutil.rmtree(p)
        elif os.path.exists(p):
            os.remove(p)

    written = []
    for name in ("app.json", "README.md", "RECOUNT.md"):
        shutil.copy2(os.path.join(src_vault, name), os.path.join(out, name))
        written.append(os.path.join(out, name))
    d = os.path.join(out, "data")
    counts = {
        "corpus": copy_glob(os.path.join(cell, "corpus", "corpus.json"), d, written),
        "records": copy_glob(os.path.join(cell, "corpus", "records", "*.json"), os.path.join(d, "records"), written),
        "graphs/prediction": copy_glob(os.path.join(cell, "graphs", "prediction", "*.json"), os.path.join(d, "graphs", "prediction"), written),
        "graphs/author": copy_glob(os.path.join(cell, "graphs", "author", "*.json"), os.path.join(d, "graphs", "author"), written),
        "graphs/corpus": copy_glob(os.path.join(cell, "graphs", "*.json"), os.path.join(d, "graphs"), written),
        "rdf/prediction": copy_glob(os.path.join(cell, "graphs", "prediction", "*.ttl"), os.path.join(d, "rdf", "prediction"), written),
        "rdf/author": copy_glob(os.path.join(cell, "graphs", "author", "*.ttl"), os.path.join(d, "rdf", "author"), written),
        "rdf/corpus": copy_glob(os.path.join(cell, "graphs", "*.ttl"), os.path.join(d, "rdf"), written),
        "rdf/sparql": copy_glob(os.path.join(cell, "graphs", "*.rq"), os.path.join(d, "rdf"), written)
                      + copy_glob(os.path.join(cell, "graphs", "sparql", "*"), os.path.join(d, "rdf", "sparql"), written),
        "schema": copy_glob(os.path.join(cell, "schema", "*"), os.path.join(d, "schema"), written),
        "analysis": copy_glob(os.path.join(cell, "analysis", "*"), os.path.join(out, "analysis"), written),
        "infographics": copy_glob(os.path.join(cell, "visuals", "infographics", "*.png"), os.path.join(out, "visuals", "infographics"), written),
        "charts": copy_glob(os.path.join(cell, "visuals", "charts", "*.svg"), os.path.join(out, "visuals", "charts"), written),
        "video": copy_glob(os.path.join(cell, "video", "explainer.*"), os.path.join(out, "video"), written)
                 + copy_glob(os.path.join(cell, "video", "*.md"), os.path.join(out, "video"), written)
                 + copy_glob(os.path.join(cell, "video", "frames", "*.png"), os.path.join(out, "video", "frames"), written),
        "promptugal": copy_glob(os.path.join(cell, "promptugal", "*.*"), os.path.join(out, "promptugal"), written)
                      + copy_glob(os.path.join(cell, "promptugal", "images", "*"), os.path.join(out, "promptugal", "images"), written)
                      + copy_glob(os.path.join(cell, "promptugal", "pt", "*"), os.path.join(out, "promptugal", "pt"), written),
        "articles": copy_glob(os.path.join(cell, "articles", "*.md"), os.path.join(out, "articles"), written),
        "build": write_build(cell, src_vault, out, written),
        "reviews": copy_tree(os.path.join(src_vault, "reviews"), os.path.join(out, "reviews"), written),
    }

    with open(os.path.join(src_vault, "index.html"), encoding="utf-8") as f:
        html = f.read()
    bundle, compact, dropped = build_bundle(cell, int(a.max_bundle_mb * 1024 * 1024))
    page = inject(html, compact)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)

    # every infographic the bundle lists must be on disk in the vault
    missing = [s for s in bundle["infographics"] if not os.path.exists(os.path.join(out, "visuals", "infographics", s + ".png"))]
    problems = check_contract(page) + ["infographic listed but missing: " + m for m in missing]

    print("vault: %s" % out)
    for k, v in counts.items():
        print("  %-18s %4d file(s)" % (k, v))
    print("  records in corpus  %4d" % len(bundle["corpus"].get("records", [])))
    print("  inlined bundle     %s%s" % (human(len(compact.encode())), (" (dropped from inline copy: %s)" % ", ".join(dropped)) if dropped else ""))
    print("  index.html         %s" % human(len(page.encode())))
    for sub in ("data", "analysis", "visuals"):
        p = os.path.join(out, sub)
        if os.path.isdir(p):
            print("  %-18s %s" % (sub + "/", human(dir_size(p))))
    print("  total              %s" % human(sum(os.path.getsize(p) for p in written) + len(page.encode())))
    if problems:
        print("contract: FAIL")
        for p in problems:
            print("  - " + p)
        return 1
    print("contract: pass (no vault-relative link/script/img src, script parses, sg-app-ready present)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
