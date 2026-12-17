#!/bin/bash
set -euo pipefail
ROOT=/N/project/CoRSAL/L665_Victor_Shintaro
CODE="$ROOT/code"
OUT="$ROOT/LING-L665_Final_Project_Victor_Shintaro_submission.zip"
STAGE=$(mktemp -d)
NAME=LING-L665_Final_Project_Victor_Shintaro
DEST="$STAGE/$NAME"
mkdir -p "$DEST"

# Core docs
cp "$CODE/final_project/report.md" "$DEST/"
cp "$CODE/final_project/README.md" "$DEST/final_project_README.md"
cp -r "$CODE/final_project/benchmark" "$DEST/benchmark"
cp -r "$CODE/final_project/paper_examples" "$DEST/paper_examples"
cp -r "$CODE/final_project/figures" "$DEST/figures"
# ACL paper (pdf + sources + figures used in the tex)
mkdir -p "$DEST/paper/figures"
cp "$CODE/final_project/paper/paper.tex" "$CODE/final_project/paper/paper.pdf" \
   "$CODE/final_project/paper/custom.bib" "$CODE/final_project/paper/acl.sty" \
   "$CODE/final_project/paper/acl_natbib.bst" "$DEST/paper/"
cp "$CODE/final_project/paper/figures/"*.png "$DEST/paper/figures/" 2>/dev/null || true

# Scripts + evaluation summaries (not huge checkpoints)
mkdir -p "$DEST/assignment2/scripts" "$DEST/assignment2/evaluation" "$DEST/assignment2/graphs" "$DEST/ner"
cp "$CODE/assignment2/scripts/"*.py "$DEST/assignment2/scripts/"
cp "$CODE/assignment2/"*.slurm "$DEST/assignment2/" 2>/dev/null || true
cp "$CODE/assignment2/README.md" "$DEST/assignment2/" 2>/dev/null || true
# evaluation: summaries and maps, not raw giant jsonl of every answer if too big — include both
cp "$CODE/assignment2/evaluation/"benchmark_results* "$DEST/assignment2/evaluation/" 2>/dev/null || true
cp "$CODE/assignment2/evaluation/"text_rag_results* "$DEST/assignment2/evaluation/" 2>/dev/null || true
cp "$CODE/assignment2/evaluation/"entity_* "$DEST/assignment2/evaluation/" 2>/dev/null || true
cp "$CODE/assignment2/evaluation/"qa_compare* "$DEST/assignment2/evaluation/" 2>/dev/null || true
cp "$CODE/assignment2/evaluation/"subgraph_notes.md "$DEST/assignment2/evaluation/" 2>/dev/null || true
# graphs: normalized + raw n378 jsonl and a few subgraphs (skip enormous full llm ttl if needed)
cp "$CODE/assignment2/graphs/"*_triples_n378*.jsonl "$DEST/assignment2/graphs/"
cp "$CODE/assignment2/graphs/"*_output_n378_norm*.ttl "$DEST/assignment2/graphs/" 2>/dev/null || true
cp "$CODE/assignment2/graphs/"*ataxic_subgraph.ttl "$DEST/assignment2/graphs/" 2>/dev/null || true
cp "$CODE/assignment2/graphs/"*cerebral_palsy_subgraph.ttl "$DEST/assignment2/graphs/" 2>/dev/null || true
# small n6 outputs if present
cp "$CODE/assignment2/graphs/spacy_output.ttl" "$DEST/assignment2/graphs/" 2>/dev/null || true
cp "$CODE/assignment2/graphs/llm_output.ttl" "$DEST/assignment2/graphs/" 2>/dev/null || true
cp "$CODE/ner/glossary.json" "$DEST/ner/"

cat > "$DEST/README.md" <<'README'
# LING-L665 Final Project — Victor Shi & Shintaro Sakai

Literature knowledge graphs for dysarthria research (spaCy + LLM extraction, 363-paper graphs,
69-question literature benchmark, Quizlet comparison, text RAG, entity normalization).

- ACL paper: `paper/paper.pdf` (LaTeX in `paper/`)
- Lab notes: `report.md`
- Benchmark: `benchmark/benchmark.json`
- Example triples for the paper: `paper_examples/triples.md`
- Figures: `figures/`
- Code: `assignment2/scripts/`
- Glossary used for normalization: `ner/glossary.json`

GitHub: https://github.com/victorshi119/LING-L665_Final_Project

## Reproduce the normalized-graph benchmark

Requires `REALLMS_API_KEY` (IU REALLMS) and the course texts under the paths in `common.py`.

```bash
cd assignment2/scripts
python normalize_entities.py --tag n378
python to_turtle.py --tag n378_norm
python run_benchmark.py --tag n378_norm --systems graph_spacy graph_llm --out-prefix benchmark_results_norm
```
README

rm -f "$OUT"
( cd "$STAGE" && zip -r "$OUT" "$NAME" -x '*.pyc' '*__pycache__*' )
echo "Wrote $OUT"
ls -lh "$OUT"
rm -rf "$STAGE"
