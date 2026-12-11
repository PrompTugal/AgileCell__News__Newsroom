#!/usr/bin/env python3
"""Run SPARQL queries against graphs/all.ttl with rdflib and print the results.

Usage:
  python3 tools/run_sparql.py                 # every graphs/sparql/*.rq
  python3 tools/run_sparql.py q1.rq q2.rq     # chosen queries
  python3 tools/run_sparql.py --data other.ttl
"""
import argparse
import sys
from pathlib import Path

from rdflib import Graph

CELL = Path(__file__).resolve().parent.parent


def show(value, width=60):
    text = "" if value is None else str(value)
    return text if len(text) <= width else text[: width - 1] + "…"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("queries", nargs="*", type=Path)
    ap.add_argument("--data", type=Path, default=CELL / "graphs" / "all.ttl")
    ap.add_argument("--width", type=int, default=60, help="cut cells to this many characters (0: no cut)")
    args = ap.parse_args(argv)

    if not args.data.exists():
        print(f"{args.data} not found; run tools/build_graphs.py and tools/to_turtle.py first", file=sys.stderr)
        return 1
    g = Graph()
    g.parse(args.data, format="turtle")
    queries = args.queries or sorted((CELL / "graphs" / "sparql").glob("*.rq"))
    width = args.width or 10**6
    status = 0
    for q in queries:
        print(f"== {q.name}")
        try:
            result = g.query(q.read_text(encoding="utf-8"))
        except Exception as e:  # report and carry on with the next query
            print(f"   error: {e}")
            status = 1
            continue
        cols = [str(v) for v in result.vars]
        rows = [[show(r[c], width) for c in cols] for r in result]
        widths = [max([len(c)] + [len(r[i]) for r in rows]) for i, c in enumerate(cols)]
        print("   " + "  ".join(c.ljust(w) for c, w in zip(cols, widths)))
        for r in rows:
            print("   " + "  ".join(v.ljust(w) for v, w in zip(r, widths)))
        print(f"   ({len(rows)} rows)\n")
    return status


if __name__ == "__main__":
    sys.exit(main())
