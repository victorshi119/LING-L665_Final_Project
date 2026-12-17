# Literature graph benchmark (L665 final project)

**ACL paper:** `paper/paper.pdf` (sources in `paper/`; repo link is a title footnote).  
**Lab notes:** `report.md` (longer working write-up; not the ACL layout).

Our knowledge graphs are built from 363 research papers on dysarthria. A published exam tests
textbook knowledge, so it cannot show what a graph built from papers is for. This benchmark asks
instead what the papers themselves say, and tests three things a literature graph should do better
than a language model alone.

## The benchmark

69 questions over the full corpus of 378 texts (363 in the graphs), in `benchmark/benchmark.json`:

| Strength | Question types (number) |
| --- | --- |
| Grounding in the papers | single fact (22), list from one paper (6), qualifier: negation, hedging, attribution (11), numbers (10) |
| Connecting facts | multi-hop (6), list across papers (8) |
| Honest gaps | not in the corpus (6): the right answer is `NOT_IN_CORPUS` |

Each question records its gold answer, the paper, line and exact supporting sentence, how the
answer was found, and the graph relation it would need. Not-in-corpus questions record their search
terms instead. For example:

```
{"id": "Q01", "type": "single_fact",
 "question": "In Kuschmann and Lowit's study of children with CP, which instrument was used to measure speech intelligibility?",
 "answer": "Children's Speech Intelligibility Measure (CSIM)",
 "evidence": [{"doc": "pubmed_32604092", "line": 83, "quote": "Speech intelligibility was measured using the Children's Speech Intelligibility Measure (CSIM) ..."}],
 "graph_relation": "measures", ...}
```

## How it was built

1. **Drafting.** Claude Code drafted the questions from the paper texts. The first 52 covered the
   six papers of our Assignment 2 sample. When the graphs were rebuilt over the full corpus, we
   added 24 questions from other papers, reworded 8 to name the papers they cover, and retired 7
   not-in-corpus questions that turned out to have answers elsewhere in the corpus.
2. **Automatic checks.** Scripts confirm that every quote occurs word for word, exactly once, in
   its paper, and search all 378 texts for the list and not-in-corpus questions.
3. **Independent review.** A separate AI agent that had not drafted the questions checked each
   one against the full papers. Its fixes were applied.
4. **Human verification.** Shintaro checked every question against its evidence; all were kept.

## Running the evaluation

`assignment2/scripts/run_benchmark.py` runs the benchmark on the closed-book model and the spaCy
and LLM graphs (363 papers), next to the exam script `run_qa_eval.py`. From `assignment2/scripts/`:
`python run_benchmark.py --dry-run` (no model calls), then `python run_benchmark.py`, with
`REALLMS_API_KEY` set as for `run_qa_eval.py`. Or: `sbatch assignment2/run_benchmark.slurm`.
Results go to `assignment2/evaluation/` (`benchmark_results.*`).

### First full runs (2026-12-05)

| System | Correct / 69 |
| --- | ---: |
| Closed-book | 9 |
| spaCy graph | 12 |
| LLM graph | 21 |
| Text RAG (15 holdouts only) | 6 |
| Text RAG (363 graph docs) | **52** |

Write-up: `report.md` §3.4–3.6. Text RAG: `../assignment2/scripts/run_text_rag.py`.

## Files

| Path | What it is |
| --- | --- |
| `benchmark/benchmark.json` | the benchmark |
| `../assignment2/scripts/run_benchmark.py` | the evaluation script, with `paper_metadata.csv` and `fetch_paper_metadata.py` |
| `../assignment2/evaluation/benchmark_results_summary.md` | scored results |
| `report.md` | report (includes benchmark results) |


## Entity normalization (final cleanup)

Post-hoc label merge with `../assignment2/scripts/normalize_entities.py` (glossary + hand clusters).
Outputs: `../assignment2/graphs/*_triples_n378_norm.jsonl`, `*_output_n378_norm.ttl`, merge maps under
`../assignment2/evaluation/entity_merge_*`. Re-score graphs with:

```bash
cd ../assignment2/scripts
python run_benchmark.py --tag n378_norm --systems graph_spacy graph_llm --out-prefix benchmark_results_norm
# or: sbatch ../run_benchmark_norm.slurm
```

Paper example triples: `paper_examples/triples.md`. Figures: `figures/`.

