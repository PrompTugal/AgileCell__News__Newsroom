#!/usr/bin/env python3
"""Export the Predictions 2027 graphs to RDF Turtle.

Writes a .ttl beside every graph JSON in graphs/ (prediction/*.json, author/*.json,
corpus.json), schema/vocabulary.ttl from schema/vocabulary.json, and graphs/all.ttl
(the vocabulary plus every graph, merged).

IRIs (see schema/README.md):
  piece-scoped node 'x' in a prediction graph, or '<slug>/x' elsewhere -> <article URL>#x
  'person:<id>'  -> https://promptugal.news/id/pred/person/<id>
  'theme:<id>'   -> https://promptugal.news/id/pred/theme/<id>
  'org:<key>'    -> https://promptugal.news/id/pred/org/<key>

Usage:
  python3 tools/to_turtle.py [--graphs DIR]
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from rdflib import OWL, RDF, RDFS, XSD, BNode, Graph, Literal, Namespace, URIRef

CELL = Path(__file__).resolve().parent.parent
SCHEMA = CELL / "schema"
SCHEMA_ORG = Namespace("https://schema.org/")
PROV = Namespace("http://www.w3.org/ns/prov#")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
DCT = Namespace("http://purl.org/dc/terms/")
ANNOTATIONS = {
    "summary": "A one or two sentence summary of the node, in our paraphrase.",
    "kind": "The node kind as written in the graph JSON (claim, evidence, ...).",
    "note": "Free text on an edge, such as why two pieces agree or disagree; attached to an rdf:Statement.",
    "built-from": "The verification status of the record a piece node was built from: unverified-digest, extracted, read or fact-checked.",
    "reason": "The analyst's one-line reason for an incompatible, tension or complementary edge; attached to an rdf:Statement.",
    "previousLabel": "Provenance: the edge type an edge had before it was re-labelled (for example contradicts); attached to an rdf:Statement.",
    "relabelledOn": "Provenance: the date an edge was re-labelled (xsd:date); attached to an rdf:Statement.",
    "linkName": "On a piece: the original's headline, used only as the text of the link to it (schema:url); never a label (cl-6.rights, 12 Dec 2026).",
}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def new_graph(pred):
    g = Graph()
    g.bind("pred", pred)
    g.bind("schema", SCHEMA_ORG)
    g.bind("prov", PROV)
    g.bind("skos", SKOS)
    g.bind("owl", OWL)
    g.bind("dcterms", DCT)
    return g


def vocabulary_graph(vocab):
    pred = Namespace(vocab["namespace"])
    g = new_graph(pred)
    onto = URIRef(vocab["namespace"].rstrip("#"))
    g.add((onto, RDF.type, OWL.Ontology))
    g.add((onto, RDFS.label, Literal(vocab["title"], lang="en")))
    g.add((onto, OWL.versionInfo, Literal(vocab["version"])))
    for kind, k in vocab["node_kinds"].items():
        c = pred[k["class"]]
        g.add((c, RDF.type, OWL.Class))
        g.add((c, RDFS.label, Literal(k["label"], lang="en")))
        g.add((c, RDFS.comment, Literal(k["comment"], lang="en")))
        g.add((c, RDFS.isDefinedBy, onto))
        for s in k["see_also"]:
            g.add((c, RDFS.seeAlso, URIRef(s)))
    for rel, r in vocab["edge_types"].items():
        p = pred[r["property"]]
        g.add((p, RDF.type, OWL.ObjectProperty))
        g.add((p, RDFS.label, Literal(r["label"], lang="en")))
        pairs = "; ".join(f"{a} to {b}" for a, b in r["allowed"])
        g.add((p, RDFS.comment, Literal(f"{r['comment']} Joins: {pairs}.", lang="en")))
        g.add((p, RDFS.isDefinedBy, onto))
        for s in r["see_also"]:
            g.add((p, RDFS.seeAlso, URIRef(s)))
    for rel, r in vocab.get("retired_edge_types", {}).items():
        p = pred[r["property"]]
        g.add((p, RDF.type, OWL.ObjectProperty))
        g.add((p, RDFS.label, Literal(r["label"], lang="en")))
        g.add((p, RDFS.comment, Literal(f"{r['comment']} Retired {r['retired']}: {r['note']}", lang="en")))
        g.add((p, OWL.deprecated, Literal(True)))
        g.add((p, RDFS.isDefinedBy, onto))
        for new in r["replaced_by"]:
            g.add((p, DCT.isReplacedBy, pred[vocab["edge_types"][new]["property"]]))
    for name, comment in ANNOTATIONS.items():
        p = pred[name]
        g.add((p, RDF.type, OWL.DatatypeProperty))
        g.add((p, RDFS.label, Literal(name.replace("-", " "), lang="en")))
        g.add((p, RDFS.comment, Literal(comment, lang="en")))
        g.add((p, RDFS.isDefinedBy, onto))
    return g


def piece_bases(vocab, pred_graphs):
    """The IRI base for each piece: its article URL, unless that URL is missing, is the
    collection page, or is shared by two records (placeholders); then an id under id_base."""
    count = {}
    for g in pred_graphs:
        count[g["source_url"]] = count.get(g["source_url"], 0) + 1
    bases, fallback = {}, []
    for g in pred_graphs:
        url = g["source_url"]
        if not url or "/collection/" in url or count[url] > 1:
            fallback.append(g["id"])
            url = f"{vocab['id_base']}piece/{g['id']}"
        bases[g["id"]] = url
    if fallback:
        print(f"warning: {len(fallback)} pieces have no article URL of their own (e.g. '{fallback[0]}'); "
              f"their IRIs are under {vocab['id_base']}piece/", file=sys.stderr)
    return bases


class IriMaker:
    def __init__(self, vocab, slug_urls):
        self.base = vocab["id_base"]
        self.urls = slug_urls

    def __call__(self, graph, nid):
        if ":" in nid:
            space, rest = nid.split(":", 1)
            return URIRef(f"{self.base}{space}/{rest}")
        if "/" in nid:
            slug, local = nid.split("/", 1)
            if slug not in self.urls:
                raise SystemExit(f"graph '{graph['id']}': no prediction graph for slug '{slug}'")
            return URIRef(f"{self.urls[slug]}#{local}")
        if graph["kind"] != "prediction":
            raise SystemExit(f"graph '{graph['id']}': local id '{nid}' outside a prediction graph")
        return URIRef(f"{self.urls[graph['id']]}#{nid}")


def graph_to_rdf(graph, vocab, iri, pred, rdf):
    classes = {k: pred[v["class"]] for k, v in vocab["node_kinds"].items()}
    props = {k: pred[v["property"]] for k, v in vocab["edge_types"].items()}
    for n in graph["nodes"]:
        s = iri(graph, n["id"])
        rdf.add((s, RDF.type, classes[n["kind"]]))
        rdf.add((s, RDFS.label, Literal(n["label"], lang="en")))
        rdf.add((s, pred.summary, Literal(n["summary"], lang="en")))
        rdf.add((s, pred.kind, Literal(n["kind"])))
        if n.get("link_name"):
            rdf.add((s, pred.linkName, Literal(n["link_name"], lang="en")))
            rdf.add((s, SCHEMA_ORG.url, URIRef(n["link"])))
        if graph["kind"] == "prediction":
            if n["kind"] == "piece":
                rdf.add((s, pred["built-from"], Literal(graph["built_from"])))
                if graph["source_url"]:
                    rdf.add((s, SCHEMA_ORG.url, URIRef(graph["source_url"])))
            if n["kind"] == "organisation" and n["id"].startswith("org-"):
                rdf.add((s, RDFS.seeAlso, URIRef(f"{vocab['id_base']}org/{n['id'][4:]}")))
    for e in graph["edges"]:
        s, p, o = iri(graph, e["from"]), props[e["rel"]], iri(graph, e["to"])
        rdf.add((s, p, o))
        if e.get("note") or e.get("was") or e.get("reason"):
            st = BNode("st" + hashlib.sha1(f"{s} {p} {o}".encode()).hexdigest()[:16])
            rdf.add((st, RDF.type, RDF.Statement))
            rdf.add((st, RDF.subject, s))
            rdf.add((st, RDF.predicate, p))
            rdf.add((st, RDF.object, o))
            if e.get("note"):
                rdf.add((st, pred.note, Literal(e["note"], lang="en")))
            if e.get("reason"):
                rdf.add((st, pred.reason, Literal(e["reason"], lang="en")))
            if e.get("was"):
                rdf.add((st, pred.previousLabel, Literal(e["was"])))
            if e.get("relabelled"):
                rdf.add((st, pred.relabelledOn, Literal(e["relabelled"], datatype=XSD.date)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--graphs", default=CELL / "graphs")
    args = ap.parse_args(argv)
    gdir = Path(args.graphs)

    vocab = load(SCHEMA / "vocabulary.json")
    pred = Namespace(vocab["namespace"])
    vg = vocabulary_graph(vocab)
    vg.serialize(SCHEMA / "vocabulary.ttl", format="turtle")

    paths = sorted((gdir / "prediction").glob("*.json")) + sorted((gdir / "author").glob("*.json"))
    if (gdir / "corpus.json").exists():
        paths.append(gdir / "corpus.json")
    graphs = [(p, load(p)) for p in paths]
    slug_urls = piece_bases(vocab, [g for _, g in graphs if g["kind"] == "prediction"])
    iri = IriMaker(vocab, slug_urls)

    everything = new_graph(pred)
    everything += vg
    for path, graph in graphs:
        rdf = new_graph(pred)
        graph_to_rdf(graph, vocab, iri, pred, rdf)
        rdf.serialize(path.with_suffix(".ttl"), format="turtle")
        everything += rdf
    if graphs:
        everything.serialize(gdir / "all.ttl", format="turtle")
    print(f"vocabulary.ttl {len(vg)} triples; {len(graphs)} graphs; all.ttl {len(everything) if graphs else 0} triples")
    return 0


if __name__ == "__main__":
    sys.exit(main())
