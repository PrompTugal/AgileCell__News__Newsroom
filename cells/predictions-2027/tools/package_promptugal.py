#!/usr/bin/env python3
"""Package the Predictions 2027 articles for PrompTugal.news (a proposal for cl-6.editor; nothing is published).

Reads promptugal/manifest.json (one line per article) and promptugal/edits.json (exact text edits that keep the
site's rules: no quotes, no repository paths, no banned words), then writes to promptugal/:
  entries.json       proposed entries for the Editor's lets/articles.json (publish false)
  <slug>.md          the reader version of each article, in PrompTugal.news's voice
  images/            the infographics each article uses, and the corpus charts rendered to PNG (Playwright)

The site renders a story body as plain text split into paragraphs on blank lines (build/render.mjs `paras`), so
the body is the full article as plain paragraphs: headings become their own short paragraph, list items and table
rows become sentences, links become their text (every link is listed under References instead).

Usage: python3 tools/package_promptugal.py [--cell DIR] [--no-images] [--out DIR] [--manifest FILE]
Then:  node promptugal/check.mjs   (the site's own validator, plus the style check)
"""
import argparse
import json
import os
import re
import shutil
import sys

DATE = "2026-12-11"
GITHUB_FOLDER = "https://github.com/PrompTugal/AgileCell__News__Newsroom/tree/dev/cells/predictions-2027"
COLLECTION = "https://www.niemanlab.org/collection/predictions-2027/"
RIGHTS = "pending cl-6.rights: Nieman Lab Predictions 2027, our words and a link"
DATE_NOTE = "The page date was not recorded; this is the date we read the collection (11 December 2026)."
CREDIT = ("Source: Nieman Lab, Predictions for Journalism 2027, summarised and analysed by PrompTugal.news in our "
          "own words; no text is quoted, and each piece is linked under References.")
QUOTES_NOTE = ("No quotes: the authors' words are paraphrased. Facts only from Nieman Lab's Predictions for "
               "Journalism 2027, in our own words with a link to each piece.")
WHERE_FROM = ("PrompTugal.news writes in its own words. This article summarises pieces from Nieman Lab's Predictions "
              "for Journalism 2027, read on 11 December 2026; every piece we cite is listed under References. The "
              "records, graphs and analysis were made with the SGit newsroom's analysis tools, a beta service, and "
              "are open to read in the vault.")
IMAGE_NOTE = ("AI-generated summary images, each labelled Summary by PrompTugal. They carry only our paraphrase and "
              "figures from our records; the linked piece is the source.")
DROP_SECTIONS = {"Infographics and graph", "Where this comes from", "For the lead", "De onde vem isto", "Para o lead"}
# Portuguese (pt-PT) drafts: machine-translated, so the site texts are in Portuguese and say so.
PT = {
    "credit": ("Fonte: Nieman Lab, Predictions for Journalism 2027, resumidas e analisadas pelo PrompTugal.news por "
               "palavras nossas; nenhum texto é citado, e cada texto tem a sua ligação nas Referências."),
    "quotes_note": ("Sem citações: as palavras dos autores são parafraseadas. Tradução automática do original em "
                    "inglês, a aguardar revisão humana."),
    "where_from_head": "De onde vem isto",
    "where_from": ("O PrompTugal.news escreve por palavras suas. Este texto é uma tradução automática do original em "
                   "inglês, a aguardar revisão humana. Os registos, grafos e análises foram feitos com as ferramentas "
                   "de análise da redação SGit, um serviço em beta, e estão abertos para leitura no cofre."),
    "status": ("machine-translated (pt-PT) from the English entry, awaiting human review; proposed by "
               "cl-1.newsroom.predictions-2027; not signed off"),
}
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def front_matter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise SystemExit("no front matter")
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, text[m.end():]


def apply_edits(slug, text, edits):
    for old, new in edits.get("_all", []):
        text = text.replace(old, new)
    for old, new in edits.get(slug, []):
        n = text.count(old)
        if n != 1:
            raise SystemExit(f"{slug}: edit matches {n} times, expected 1: {old[:70]!r}")
        text = text.replace(old, new)
    return text


def drop_sections(text):
    out, keep = [], True
    for line in text.splitlines():
        if line.startswith("## "):
            keep = line[3:].strip() not in DROP_SECTIONS
        if keep:
            out.append(line)
    return "\n".join(out).strip() + "\n"


def collect_refs(text, corpus, vault_url):
    """Nieman Lab pieces in order of first mention; returns (refs, piece slug -> index)."""
    refs = [{
        "name": "Predictions for Journalism 2027, collection page (Nieman Lab)", "url": COLLECTION,
        "published": DATE, "date_kind": "feed_pubdate", "date_note": DATE_NOTE, "date_read": DATE,
        "use": "facts_only", "rights": RIGHTS,
    }]
    index, by_url = {}, {r["url"]: r for r in corpus}
    own, own_refs = [], []
    for label, url in LINK.findall(text):
        rec = by_url.get(url)
        if rec and rec["slug"] not in index:
            index[rec["slug"]] = len(refs)
            refs.append({
                "name": f"{rec['author']['name']} (Nieman Lab)", "url": url,
                "published": DATE, "date_kind": "feed_pubdate", "date_note": DATE_NOTE, "date_read": DATE,
                "use": "facts_only", "rights": RIGHTS, "note": rec["headline"].replace('"', ""),
            })
        elif not rec and url.startswith("https://newsroom.sgit.ai/") and url not in own:
            own.append(url)  # our own newsroom's articles (Our contribution): our record, listed after the pieces
            own_refs.append({
                "name": f"{label} (SGit newsroom, beta)", "url": url, "published": DATE, "date_kind": "read",
                "date_read": DATE, "use": "our_record", "rights": "our own record",
            })
        elif not rec and url.startswith("https://sovereignweb-site.github.io/") and url not in own:
            own.append(url)  # the cell's delivery site (F-0036), linked from the hub: our record
            own_refs.append({
                "name": "Predictions 2027 delivery site (beta)", "url": url, "published": DATE, "date_kind": "read",
                "date_read": DATE, "use": "our_record", "rights": "our own record",
            })
        elif not rec and url.startswith("http") and url not in (COLLECTION, vault_url) and url not in own:
            raise SystemExit(f"link outside the corpus: {url}")
    refs += own_refs
    refs.append({
        "name": "Predictions 2027 vault (beta)", "url": vault_url, "published": DATE, "date_kind": "read",
        "date_read": DATE, "use": "our_record", "rights": "our own record",
        "note": "Public-read sgit vault wh0vdu7y: records, graphs (JSON and RDF), analysis, charts, infographics.",
    })
    refs.append({
        "name": "Predictions 2027 cell, PrompTugal newsroom repository", "url": GITHUB_FOLDER, "published": DATE,
        "date_kind": "read", "date_read": DATE, "use": "our_record", "rights": "our own record",
        "note": "The cell's tools, records, fact-check and draft articles.",
    })
    return refs, index


def unlink(text):
    return LINK.sub(lambda m: m.group(1), text)


def plain(md):
    """Markdown (links already removed) to the site's plain-text body: paragraphs split by blank lines."""
    paras, rows, header = [], [], None
    def flush_table():
        nonlocal rows, header
        for cells in rows:
            paras.append("; ".join(f"{h}: {c}" for h, c in zip(header, cells)) + ".")
        rows, header = [], None
    for line in md.splitlines():
        s = re.sub(r"^>\s?", "", line.strip())  # a blockquote (the pt-PT translation notice) becomes a paragraph
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if header is None:
                header = cells
            elif not all(re.fullmatch(r":?-+:?", c) for c in cells):
                rows.append(cells)
            continue
        if header is not None:
            flush_table()
        if not s or s == "---" or s.startswith("# "):
            paras.append("")
            continue
        s = re.sub(r"^#{2,6}\s+", "", s)
        is_item = bool(re.match(r"^[-*]\s+", s))
        s = re.sub(r"^[-*]\s+", "", s)
        s = s.replace("***", "").replace("**", "").replace("`", "")
        s = re.sub(r"(?<![\w*])\*(?!\s)|(?<!\s)\*(?![\w*])", "", s)
        s = s.replace("Abstract: ", "", 1) if s.startswith("Abstract: ") else s
        if is_item or line.startswith("## ") or not paras or paras[-1] == "":
            paras.append(s)
        else:
            paras[-1] += " " + s
    if header is not None:
        flush_table()
    return "\n\n".join(p for p in paras if p.strip())


def image_list(article, corpus_by_slug):
    out = []
    for name in article.get("images", []):
        if name.startswith("chart:"):
            chart = name.split(":", 1)[1]
            out.append({"file": f"chart-{chart}.png", "chart": chart,
                        "alt": f"Chart by PrompTugal: {chart.replace('-', ' ')}, from our analysis of the 103 pieces"})
        else:
            rec = corpus_by_slug[name]
            out.append({"file": f"{name}.png", "infographic": name,
                        "alt": f"Summary by PrompTugal of the prediction by {rec['author']['name']}"})
    if len(out) > 6:
        raise SystemExit(f"{article['slug']}: more than 6 images")
    return out


def render_charts(cell, out_dir, charts):
    from playwright.sync_api import sync_playwright
    chrome = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"
    kw = {"executable_path": chrome} if os.path.exists(chrome) else {}
    with sync_playwright() as p:
        b = p.chromium.launch(**kw)
        for name in sorted(charts):
            with open(os.path.join(cell, "visuals/charts", name + ".svg"), encoding="utf-8") as f:
                svg = f.read()
            m = re.search(r'<svg[^>]*\bwidth="(\d+)"[^>]*\bheight="(\d+)"', svg)
            w, h = int(m.group(1)), int(m.group(2))
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2, color_scheme="light")
            pg.set_content("<!doctype html><html><body style='margin:0;background:#fff'>" + svg + "</body></html>")
            pg.wait_for_timeout(200)
            pg.screenshot(path=os.path.join(out_dir, f"chart-{name}.png"))  # viewport only, no fullPage
            pg.close()
        b.close()


def reader_md(article, meta, md_body, refs, images, vault):
    lines = ["---", f"title: {meta['title']}", f"teaser: {meta['teaser']}", f"kind: {article['kind']}"]
    if article.get("author"):
        lines.append(f"author: {article['author']}")
    lines += [f"date: {DATE}", "lang: en-GB", "site: PrompTugal.news", "status: proposed, not yet signed off", "---", ""]
    kicker = f"Opinion · {article['author']}" if article["kind"] == "opinion" else "International · Nieman Lab"
    lines += [f"*{kicker}*", "", f"# {meta['title']}", "", f"**{meta['teaser']}**", "",
              f"*PrompTugal.news · 11 December 2026*", ""]
    body = re.sub(r"^# .*\n+", "", md_body, count=1, flags=re.M)
    body = re.sub(r"\*\*\*Abstract:\*\* ", "*", body)
    lines.append(body.strip())
    lines += ["", "## Images", ""]
    for im in images:
        lines += [f"![{im['alt']}](images/{im['file']})", ""]
    lines += [f"*{IMAGE_NOTE}*" if any("infographic" in i for i in images) else
              "*Charts drawn by PrompTugal from our own analysis of the 103 pieces.*", ""]
    lines += ["## Open the map", "",
              f"Open the map: [the Predictions 2027 vault (beta)]({vault['browser_url']}), with every record, graph, "
              f"chart and infographic. Read key: `{vault['read_key']}`. It is a read key; it cannot change the vault.",
              "", "## Where this comes from", "", WHERE_FROM, "", "## References", ""]
    for i, r in enumerate(refs, 1):
        label = "Our record: " + r["name"] if r["use"] == "our_record" else r["name"]
        when = "read" if r["date_kind"] == "read" else "collection read"
        lines.append(f"{i}. [{label}]({r['url']}), {when} {r['date_read']}")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    ap.add_argument("--no-images", action="store_true")
    ap.add_argument("--out", help="output folder (default <cell>/promptugal)")
    ap.add_argument("--manifest", help="manifest file (default <cell>/promptugal/manifest.json)")
    a = ap.parse_args()
    cell = os.path.abspath(a.cell)
    home = os.path.join(cell, "promptugal")
    out = os.path.abspath(a.out) if a.out else home
    manifest = load(a.manifest or os.path.join(home, "manifest.json"))
    edits = load(os.path.join(home, "edits.json"))
    vault = load(os.path.join(cell, "cell.json"))["vault"]
    corpus = load(os.path.join(cell, "corpus/corpus.json"))["records"]
    by_slug = {r["slug"]: r for r in corpus}
    os.makedirs(os.path.join(out, "images"), exist_ok=True)

    entries, ids, charts, wanted = [], {}, set(), set()
    for art in manifest["articles"]:
        ids[art["slug"]] = "pred27-" + art["slug"]
    for art in manifest["articles"]:
        slug = art["slug"]
        meta, text = front_matter(open(os.path.join(cell, art["source"]), encoding="utf-8").read())
        text = drop_sections(apply_edits(slug, text, edits))
        refs, index = collect_refs(text, corpus, vault["browser_url"])
        md_body = unlink(text)
        images = image_list(art, by_slug)
        for im in images:
            (charts.add(im["chart"]) if "chart" in im else wanted.add(im["infographic"]))
        pt = PT if art.get("lang") == "pt-PT" else None
        body = plain(md_body) + (f"\n\n{pt['where_from_head']}\n\n{pt['where_from']}" if pt else "\n\nWhere this comes from\n\n" + WHERE_FROM)
        standfirst = meta["teaser"]
        if len(standfirst) > 300:
            raise SystemExit(f"{slug}: standfirst over 300 characters")
        e = {
            "id": ids[slug], "slug": slug, "headline": meta["title"], "standfirst": standfirst, "body": body,
            "region": "International", "regions": ["International"], "town": "international", "town_name": None,
            "latest_source_date": DATE, "published_by_us": None, "quotes": [], "quotes_note": pt["quotes_note"] if pt else QUOTES_NOTE,
            "credit": pt["credit"] if pt else CREDIT, "references": refs, "kind": art["kind"],
        }
        if art.get("author"):
            e["author"] = art["author"]
        if art.get("key_figure"):
            k = dict(art["key_figure"])
            piece = k.pop("piece")
            if piece not in index:
                raise SystemExit(f"{slug}: key_figure piece {piece} is not among its references")
            k["source_ref"] = index[piece]
            e["key_figure"] = k
        others = [ids[s] for s in manifest["order"] if s != slug and s in ids]
        e["connects_ids"] = others if slug == "hub" else list(dict.fromkeys(ids[s] for s in ("hub", "our-view", "the-contradictions", art.get("translation_of")) if s and s != slug and s in ids))
        e["connects"] = "Part of PrompTugal.news's map of Nieman Lab's Predictions for Journalism 2027."
        e["images"] = [f"images/{im['file']}" for im in images]
        e["images_note"] = IMAGE_NOTE if any("infographic" in i for i in images) else "Charts drawn by PrompTugal from our own analysis."
        e["status"] = "proposed by cl-1.newsroom.predictions-2027; not signed off; Dinis approved publishing this work on PrompTugal.news"
        if pt:
            e["lang"], e["translation_of"], e["status"] = "pt-PT", ids.get(art.get("translation_of")), pt["status"]
        e["publish"] = False
        e["verification"] = {"level": 1, "steps": [
            {"step": "drafted", "by": "predictions cell", "kind": "agent", "at": DATE, "ref": "pending"}]}
        entries.append(e)
        if not art.get("keep_reader_version"):  # e.g. our-contribution.md, written in promptugal/ by its author
            with open(os.path.join(out, f"{slug}.md"), "w", encoding="utf-8") as f:
                f.write(reader_md(art, meta, md_body, refs, images, vault))

    if not a.no_images:
        for name in sorted(wanted):
            shutil.copyfile(os.path.join(cell, "visuals/infographics", name + ".png"), os.path.join(out, "images", name + ".png"))
        if charts:
            render_charts(cell, os.path.join(out, "images"), charts)

    order = [ids[s] for s in manifest["order"] if s in ids]
    doc = {
        "about": "Proposed entries for the Editor's lets/articles.json from the Predictions 2027 cell, not yet signed off. publish is false on every entry; cl-6.editor flips it.",
        "by": "cl-1.newsroom.predictions-2027", "generated": DATE, "count": len(entries),
        "proposed_order": order, "lead_suggestion": order[0] if order else None, "articles": entries,
    }
    with open(os.path.join(out, "entries.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")
    written = sum(1 for x in manifest["articles"] if not x.get("keep_reader_version"))
    print(f"wrote {len(entries)} entries, {written} reader versions, {len(wanted)} infographics, {len(charts)} charts to {out}")


if __name__ == "__main__":
    sys.exit(main())
