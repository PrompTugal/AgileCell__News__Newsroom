#!/usr/bin/env python3
"""Build the Predictions 2027 graphs from corpus records.

Reads corpus/records/*.json (record.schema.json) and the optional
analysis/relations.json, and writes:

  graphs/prediction/<slug>.json   one graph per piece
  graphs/author/<author-id>.json  one graph per author
  graphs/corpus.json              themes, pieces, shared organisations, between-piece edges

Every graph is checked against schema/graph.schema.json and schema/vocabulary.json
(node kinds, relations, and which kinds each relation may join) before anything is
written. If one graph fails, nothing is written and the script exits with status 1.

Usage:
  python3 tools/build_graphs.py [--records DIR] [--relations FILE] [--out DIR] [--strict]
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

import jsonschema

CELL = Path(__file__).resolve().parent.parent
SCHEMA = CELL / "schema"
COLLECTION_URL = "https://www.niemanlab.org/collection/predictions-2027/"
STATUS_ORDER = ["unverified-digest", "extracted", "read", "fact-checked"]
PIECE_RELS = {"supports", "extends", "incompatible", "tension", "complementary"}  # contradicts split 2026-12-11
PROVENANCE = ("reason", "was", "relabelled")  # carried from analysis/relations.json onto the edge


class BuildError(Exception):
    pass


# ---------------------------------------------------------------- helpers

def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def entity_key(name):
    """Key used to match the same organisation across pieces and sources."""
    key = slugify(name)
    return re.sub(r"^the-", "", key) or key


def short(text, limit=90):
    """First sentence of text, cut at a word boundary, for node labels."""
    text = " ".join(text.split())
    first = re.split(r"(?<=[.!?])\s", text, maxsplit=1)[0]
    if len(first) <= limit:
        return first.rstrip(".")
    cut = first[:limit].rsplit(" ", 1)[0]
    return cut.rstrip(",;:") + "…"


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def weakest(statuses):
    return min(statuses, key=STATUS_ORDER.index) if statuses else "unverified-digest"


# ---------------------------------------------------------------- validation

def validate_graph(graph, vocab, graph_schema):
    where = f"{graph.get('kind')} graph '{graph.get('id')}'"
    try:
        jsonschema.validate(graph, graph_schema)
    except jsonschema.ValidationError as e:
        raise BuildError(f"{where}: {e.message} at {'/'.join(map(str, e.absolute_path))}")
    kinds = {}
    for n in graph["nodes"]:
        if n["kind"] not in vocab["node_kinds"]:
            raise BuildError(f"{where}: node kind '{n['kind']}' not in vocabulary")
        if n["id"] in kinds:
            raise BuildError(f"{where}: duplicate node id '{n['id']}'")
        kinds[n["id"]] = n["kind"]
    seen = set()
    for e in graph["edges"]:
        rel = vocab["edge_types"].get(e["rel"])
        if rel is None:
            raise BuildError(f"{where}: relation '{e['rel']}' not in vocabulary")
        for end in ("from", "to"):
            if e[end] not in kinds:
                raise BuildError(f"{where}: edge {e['from']} -{e['rel']}-> {e['to']} has no node '{e[end]}'")
        pair = [kinds[e["from"]], kinds[e["to"]]]
        if pair not in rel["allowed"]:
            raise BuildError(f"{where}: '{e['rel']}' may not join {pair[0]} to {pair[1]} ({e['from']} -> {e['to']})")
        if e["from"] == e["to"]:
            raise BuildError(f"{where}: self edge on '{e['from']}'")
        key = (e["from"], e["rel"], e["to"])
        if key in seen:
            raise BuildError(f"{where}: duplicate edge {key}")
        seen.add(key)


# ---------------------------------------------------------------- graph pieces

class Graph:
    def __init__(self, gid, kind, title, source_url, built_from):
        self.data = {"id": gid, "kind": kind, "title": title, "source_url": source_url,
                     "built_from": built_from, "nodes": [], "edges": []}
        self._ids = set()
        self._edges = set()

    def node(self, nid, label, kind, summary):
        if nid not in self._ids:
            self._ids.add(nid)
            self.data["nodes"].append({"id": nid, "label": label, "kind": kind, "summary": summary})
        return nid

    def add_node(self, node):
        nid = self.node(node["id"], node["label"], node["kind"], node["summary"])
        if node.get("link_name") and self.data["nodes"][-1]["id"] == nid and "link_name" not in self.data["nodes"][-1]:
            self.data["nodes"][-1].update({"link": node["link"], "link_name": node["link_name"]})
        return nid

    def edge(self, src, rel, dst, note=None, extra=None):
        key = (src, rel, dst)
        if key in self._edges or src == dst:
            return
        self._edges.add(key)
        e = {"from": src, "to": dst, "rel": rel}
        if note:
            e["note"] = note
        for k in PROVENANCE:
            if extra and extra.get(k):
                e[k] = extra[k]
        self.data["edges"].append(e)


def author_id(record):
    return record["author"].get("id") or slugify(record["author"]["name"])


def build_prediction(rec):
    slug, author = rec["slug"], rec["author"]
    aid = author_id(rec)
    # cl-6.rights (T-0003, 12 Dec 2026): the headline is only ever the text of the link to the original
    # (link_name on the piece node, beside link); labels and titles are ours. No quote in any summary.
    title = f"{author['name']}'s prediction for 2027"
    g = Graph(slug, "prediction", title, rec["url"], rec["verification"]["status"])

    # the piece and its author
    summary = rec.get("thesis") or "Thesis not yet recorded."
    g.node("piece", f"{author['name']}'s prediction", "piece", summary)
    if rec.get("headline") and rec.get("url"):
        g.data["nodes"][-1].update({"link": rec["url"], "link_name": rec["headline"]})
    bio = author.get("note") or ", ".join(x for x in (author.get("role"), author.get("organisation")) if x)
    person = g.node(f"person:{aid}", author["name"], "person", bio or "Author of the piece.")
    g.edge("piece", "authored-by", person)

    # the thesis claim
    thesis = rec.get("thesis")
    claim_label = short(thesis) if thesis else title
    g.node("claim", claim_label, "claim", thesis or "Thesis not yet recorded.")
    g.edge("piece", "states", "claim")

    # supporting claims
    for i, text in enumerate(rec.get("claims") or [], 1):
        nid = g.node(f"claim-{i}", short(text), "claim", text)
        g.edge("piece", "states", nid)
        g.edge(nid, "supports", "claim")

    # organisations and products named in the piece
    ent_ids = {}
    for ent in rec.get("entities", []):
        key = entity_key(ent["name"])
        if key in ent_ids:
            continue
        nid = ("org-" if ent["kind"] == "organisation" else "prod-") + key
        ent_ids[key] = (nid, ent["kind"])
        g.node(nid, ent["name"], ent["kind"], ent["said"])
        g.edge("claim", "cites", nid)

    # the author's organisation
    if author.get("organisation"):
        key = entity_key(author["organisation"])
        if key in ent_ids and ent_ids[key][1] == "organisation":
            org = ent_ids[key][0]
        else:
            org = g.node(f"org-{key}", author["organisation"], "organisation",
                         "The author's organisation, as stated on the page.")
        g.edge(person, "affiliated-with", org)

    # predictions
    for i, p in enumerate(rec.get("predictions") or [], 1):
        bits = []
        if p.get("checkable"):
            bits.append("Checkable")
        if p.get("by"):
            bits.append(f"by {p['by']}")
        text = p["text"].rstrip()
        summary = f"{text.rstrip('.')} ({', '.join(bits).lower()})." if bits else text
        nid = g.node(f"prediction-{i}", short(p["text"]), "prediction", summary)
        g.edge("piece", "states", nid)
        g.edge("claim", "supports", nid)

    # evidence: one node per number
    for i, num in enumerate(rec.get("numbers", []), 1):
        src = num["source"]
        cited = f", as cited by {num['as_cited_by']}" if num.get("as_cited_by") else ""
        flag = " Illustrative, not a measurement." if num.get("illustrative") else ""
        nid = g.node(f"evidence-{i}", num["value"], "evidence",
                     f"{num['measures'][:1].upper()}{num['measures'][1:].rstrip('.')}. Source: {src}{cited}.{flag}")
        g.edge(nid, "example-of" if num.get("illustrative") else "supports", "claim")
        src_slug = f"-{slugify(src)}-"
        for key, (eid, _) in ent_ids.items():
            if f"-{key}-" in src_slug:
                g.edge(nid, "cites", eid)

    # recommendations
    for i, text in enumerate(rec.get("recommendations") or [], 1):
        nid = g.node(f"recommendation-{i}", short(text), "recommendation", text)
        g.edge("piece", "states", nid)
        g.edge(nid, "answers", "claim")
    return g.data


def prefixed(slug, node):
    """A prediction-graph node as it appears in author and corpus graphs."""
    if ":" in node["id"]:  # global ids (person:...) keep their id
        return dict(node)
    return dict(node, id=f"{slug}/{node['id']}")


def build_author(aid, recs, pred_graphs, relations, by_slug):
    recs = sorted(recs, key=lambda r: r["slug"])
    name = recs[0]["author"]["name"]
    url = recs[0]["url"] if len(recs) == 1 else COLLECTION_URL
    g = Graph(aid, "author", f"{name}: predictions for 2027", url,
              weakest([r["verification"]["status"] for r in recs]))
    mine = {r["slug"] for r in recs}
    for r in recs:
        pg = pred_graphs[r["slug"]]
        for n in pg["nodes"]:
            g.add_node(prefixed(r["slug"], n))
        for e in pg["edges"]:
            src = e["from"] if ":" in e["from"] else f"{r['slug']}/{e['from']}"
            dst = e["to"] if ":" in e["to"] else f"{r['slug']}/{e['to']}"
            g.edge(src, e["rel"], dst, e.get("note"), e)
    for rel in relations:
        a, b = rel["from_slug"], rel["to_slug"]
        if a not in mine and b not in mine:
            continue
        for s in (a, b):
            if s not in mine:
                piece = next(n for n in pred_graphs[s]["nodes"] if n["kind"] == "piece")
                g.add_node(prefixed(s, piece))
                person = next(n for n in pred_graphs[s]["nodes"] if n["kind"] == "person")
                g.add_node(person)
                g.edge(f"{s}/piece", "authored-by", person["id"])
        g.edge(f"{a}/piece", rel["rel"], f"{b}/piece", rel.get("why"), rel)
        pa, pb = f"person:{author_id(by_slug[a])}", f"person:{author_id(by_slug[b])}"
        if pa != pb:
            g.edge(pa, rel["rel"], pb, rel.get("why"), rel)
    return g.data


def build_corpus(records, pred_graphs, relations, vocab):
    g = Graph("corpus", "corpus", "Nieman Lab Predictions for Journalism 2027, mapped", COLLECTION_URL,
              weakest([r["verification"]["status"] for r in records]))
    for tid, t in vocab["themes"].items():
        g.node(f"theme:{tid}", t["label"], "theme", t["summary"])

    # organisations named by two or more pieces
    named = defaultdict(dict)   # key -> {slug: entity}
    spellings = defaultdict(lambda: defaultdict(int))
    for r in records:
        for ent in r.get("entities", []):
            if ent["kind"] != "organisation":
                continue
            key = entity_key(ent["name"])
            named[key].setdefault(r["slug"], ent)
            spellings[key][ent["name"]] += 1
    shared = {k: v for k, v in named.items() if len(v) >= 2}

    for r in records:
        piece = next(n for n in pred_graphs[r["slug"]]["nodes"] if n["kind"] == "piece")
        pid = g.add_node(prefixed(r["slug"], piece))
        for tid in r.get("themes", []):
            g.edge(pid, "example-of", f"theme:{tid}")
    for key in sorted(shared):
        label = sorted(spellings[key].items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        slugs = sorted(shared[key])
        oid = g.node(f"org:{key}", label, "organisation", f"Named in {len(slugs)} pieces.")
        for s in slugs:
            g.edge(f"{s}/piece", "cites", oid, shared[key][s]["said"])
    for rel in relations:
        g.edge(f"{rel['from_slug']}/piece", rel["rel"], f"{rel['to_slug']}/piece", rel.get("why"), rel)
    return g.data


# ---------------------------------------------------------------- main

def load_records(records_dir, record_schema):
    records, errors = [], []
    for path in sorted(Path(records_dir).glob("*.json")):
        try:
            rec = load_json(path)
            jsonschema.validate(rec, record_schema)
            if rec["slug"] != path.stem:
                raise BuildError(f"slug '{rec['slug']}' does not match the file name")
            records.append(rec)
        except (json.JSONDecodeError, jsonschema.ValidationError, BuildError) as e:
            msg = e.message if isinstance(e, jsonschema.ValidationError) else str(e)
            errors.append(f"{path.name}: {msg}")
    if errors:
        raise BuildError("invalid records:\n  " + "\n  ".join(errors))
    return records


def load_relations(path, by_slug, strict):
    if not path or not Path(path).exists():
        return []
    rels, kept = load_json(path), []
    if not isinstance(rels, list):
        raise BuildError(f"{path}: expected a list")
    for i, r in enumerate(rels):
        if not isinstance(r, dict) or r.get("rel") not in PIECE_RELS:
            raise BuildError(f"{path}[{i}]: rel must be one of {sorted(PIECE_RELS)}")
        missing = [s for s in (r.get("from_slug"), r.get("to_slug")) if s not in by_slug]
        if missing:
            msg = f"{path}[{i}]: no record for {missing}"
            if strict:
                raise BuildError(msg)
            print(f"warning: {msg}; skipped", file=sys.stderr)
            continue
        if r["from_slug"] == r["to_slug"]:
            raise BuildError(f"{path}[{i}]: a piece cannot relate to itself")
        kept.append(r)
    return kept


def write_all(out, graphs):
    out = Path(out)
    for sub in ("prediction", "author"):
        (out / sub).mkdir(parents=True, exist_ok=True)
        keep = {g["id"] for g in graphs if g["kind"] == sub}
        for old in (out / sub).iterdir():
            if old.suffix in (".json", ".ttl") and old.stem not in keep:
                old.unlink()
    for g in graphs:
        path = out / "corpus.json" if g["kind"] == "corpus" else out / g["kind"] / f"{g['id']}.json"
        path.write_text(json.dumps(g, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--records", default=CELL / "corpus" / "records")
    ap.add_argument("--relations", default=CELL / "analysis" / "relations.json")
    ap.add_argument("--out", default=CELL / "graphs")
    ap.add_argument("--strict", action="store_true", help="refuse relations that name a missing record")
    args = ap.parse_args(argv)

    vocab = load_json(SCHEMA / "vocabulary.json")
    graph_schema = load_json(SCHEMA / "graph.schema.json")
    try:
        props = graph_schema["properties"]
        if (set(props["nodes"]["items"]["properties"]["kind"]["enum"]) != set(vocab["node_kinds"])
                or set(props["edges"]["items"]["properties"]["rel"]["enum"]) != set(vocab["edge_types"])):
            raise BuildError("graph.schema.json and vocabulary.json disagree on node kinds or relations")
        records = load_records(args.records, load_json(SCHEMA / "record.schema.json"))
        if not records:
            print(f"no records in {args.records}; nothing built")
            return 0
        by_slug = {r["slug"]: r for r in records}
        relations = load_relations(args.relations, by_slug, args.strict)
        preds = {r["slug"]: build_prediction(r) for r in records}
        authors = defaultdict(list)
        for r in records:
            authors[author_id(r)].append(r)
        graphs = list(preds.values())
        graphs += [build_author(a, rs, preds, relations, by_slug) for a, rs in sorted(authors.items())]
        graphs.append(build_corpus(records, preds, relations, vocab))
        for g in graphs:
            validate_graph(g, vocab, graph_schema)
    except BuildError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 1
    write_all(args.out, graphs)
    count = lambda k, f: sum(len(g[f]) for g in graphs if g["kind"] == k)
    for k in ("prediction", "author", "corpus"):
        n = sum(1 for g in graphs if g["kind"] == k)
        print(f"{k:10} graphs {n:4}  nodes {count(k, 'nodes'):5}  edges {count(k, 'edges'):5}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
