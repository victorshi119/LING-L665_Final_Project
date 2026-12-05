"""Extract label-search subgraphs the way Graph-query-1.ipynb does (Damir / L665).

For each Turtle graph and each search term: find resources whose rdfs:label
contains the term, keep triples where that resource is subject or object, and
include directly connected blank nodes. Write
graphs/<stem>_<term>_subgraph.ttl for presentation / Protégé / Turtle Studio.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from rdflib import BNode, Graph
from rdflib.namespace import RDFS

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT

DEFAULT_TERMS = [
    "dysarthria",
    "cerebral palsy",
    "hypokinetic",
    "ataxic",
    "intelligibility",
    "UA-Speech",
]


def slug(term: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", term.lower()).strip("_")


def matching_resources(graph: Graph, search_text: str) -> set:
    needle = search_text.casefold()
    return {
        resource
        for resource, _, label in graph.triples((None, RDFS.label, None))
        if needle in str(label).casefold()
    }


def extract_subgraph(graph: Graph, resources: set) -> Graph:
    """Damir notebook §6: incident triples + blank-node objects expanded one hop."""
    subgraph = Graph()
    for prefix, namespace in graph.namespaces():
        subgraph.bind(prefix, namespace)
    for resource in resources:
        for triple in graph.triples((resource, None, None)):
            subgraph.add(triple)
            if isinstance(triple[2], BNode):
                for nested in graph.triples((triple[2], None, None)):
                    subgraph.add(nested)
        for triple in graph.triples((None, None, resource)):
            subgraph.add(triple)
    return subgraph


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--graphs",
        nargs="+",
        default=[
            "spacy_output.ttl",
            "llm_output.ttl",
            "spacy_output_n378.ttl",
            "llm_output_n378.ttl",
        ],
        help="Turtle filenames under assignment2/graphs/",
    )
    ap.add_argument("--terms", nargs="+", default=DEFAULT_TERMS)
    ap.add_argument("--max-triples", type=int, default=0, help="0 = no cap; else skip writing if larger")
    args = ap.parse_args()

    graphs_dir = ROOT / "graphs"
    notes = ["# Subgraph extraction (Graph-query-1 style)", ""]
    for name in args.graphs:
        path = graphs_dir / name
        if not path.exists():
            print(f"skip missing {path}", flush=True)
            continue
        print(f"load {path}", flush=True)
        graph = Graph()
        graph.parse(path, format="turtle")
        notes.append(f"## {name}")
        notes.append("")
        notes.append(f"Full graph: {len(graph):,} triples")
        notes.append("")
        for term in args.terms:
            resources = matching_resources(graph, term)
            print(f"  {term!r}: {len(resources)} matching resources", flush=True)
            if not resources:
                notes.append(f"- `{term}`: 0 matching labels")
                continue
            subgraph = extract_subgraph(graph, resources)
            out = path.with_name(f"{path.stem}_{slug(term)}_subgraph.ttl")
            if args.max_triples and len(subgraph) > args.max_triples:
                notes.append(
                    f"- `{term}`: {len(subgraph):,} triples (not written; over --max-triples={args.max_triples})"
                )
                print(f"    {len(subgraph)} triples > max; skip write", flush=True)
                continue
            subgraph.serialize(destination=out, format="turtle")
            notes.append(f"- `{term}`: {len(resources)} resources → {len(subgraph):,} triples → `{out.name}`")
            print(f"    wrote {len(subgraph)} triples → {out.name}", flush=True)
        notes.append("")

    out_md = ROOT / "evaluation" / "subgraph_notes.md"
    out_md.write_text("\n".join(notes) + "\n", encoding="utf-8")
    print(f"wrote {out_md}")


if __name__ == "__main__":
    main()
