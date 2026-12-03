"""Write Turtle files from the JSONL triple files."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import SOURCES, SOURCES_EXPAND, write_turtle


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", default=None, help="e.g. n378")
    parser.add_argument("--sources", type=Path, default=None)
    parser.add_argument("--split", default=None)
    parser.add_argument("--extractors", nargs="+", default=["spacy", "llm"])
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    sources = args.sources
    if sources is None:
        sources = SOURCES_EXPAND if args.tag == "n378" else SOURCES
    split = args.split
    if split is None and args.tag == "n378":
        split = "graph"
    for extractor in args.extractors:
        path = write_turtle(extractor, tag=args.tag, sources_path=sources, split=split)
        print(path)


if __name__ == "__main__":
    main()
