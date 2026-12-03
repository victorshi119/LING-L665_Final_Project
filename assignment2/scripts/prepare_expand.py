"""Build the N=378 expansion manifest and RAG holdout split.

Writes assignment2/sources_expand_n378.csv. Texts must already live under
/N/project/CoRSAL/L665_Assignment2_work/texts_expand/{doc_id}.txt.
"""

from __future__ import annotations

import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, WORK

A1_SOURCES = ROOT.parent / "ner" / "sources.csv"
SAMPLE = ROOT / "sources_sample.csv"
OUT = ROOT / "sources_expand_n378.csv"
TEXT_DIR = WORK / "texts_expand"
HOLDOUT_N = 15
SEED = 20261201


def main() -> None:
    if not A1_SOURCES.exists():
        raise SystemExit(f"Missing A1 sources at {A1_SOURCES}")
    with A1_SOURCES.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    with SAMPLE.open(newline="", encoding="utf-8") as handle:
        sample_ids = {row["doc_id"] for row in csv.DictReader(handle)}

    missing = [row["doc_id"] for row in rows if not (TEXT_DIR / f"{row['doc_id']}.txt").exists()]
    if missing:
        raise SystemExit(f"{len(missing)} texts missing under {TEXT_DIR}, e.g. {missing[:5]}")

    # Hold out corpus papers that are not the A2 six-paper baseline.
    candidates = [row["doc_id"] for row in rows if row["doc_id"] not in sample_ids]
    rng = random.Random(SEED)
    # Prefer shorter/medium docs for a fair RAG slice; still mix sources.
    candidates.sort(key=lambda doc_id: (TEXT_DIR / f"{doc_id}.txt").stat().st_size)
    mid = candidates[len(candidates) // 4 : -len(candidates) // 10 or None]
    holdout = set(rng.sample(mid, k=min(HOLDOUT_N, len(mid))))

    fieldnames = list(rows[0].keys()) + ["split", "a2_baseline"]
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            doc_id = row["doc_id"]
            out = dict(row)
            out["a2_baseline"] = "yes" if doc_id in sample_ids else "no"
            out["split"] = "rag_holdout" if doc_id in holdout else "graph"
            writer.writerow(out)

    n_graph = sum(1 for row in rows if row["doc_id"] not in holdout)
    print(f"wrote {OUT}")
    print(f"total={len(rows)} graph={n_graph} rag_holdout={len(holdout)}")
    print("holdout ids:")
    for doc_id in sorted(holdout):
        print(f"  {doc_id}")


if __name__ == "__main__":
    main()
