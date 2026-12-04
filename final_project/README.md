# Literature graph benchmark (L665 final project)

Team: Victor Shi and Shintaro Sakai, Fall 2026.

Our knowledge graphs are built from 363 research papers on dysarthria. A published exam tests
textbook knowledge, so it cannot show what a graph built from papers is for. This benchmark asks
instead what the papers themselves say, and tests three things a literature graph should do better
than a language model alone.

## The benchmark

69 questions over the full corpus of 378 texts (363 in the graphs), in `benchmark/benchmark_v2.json`:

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
   not-in-corpus questions that turned out to have answers elsewhere in the corpus
   (`benchmark/retired_questions.json`).
2. **Automatic checks.** Scripts confirm that every quote occurs word for word, exactly once, in
   its paper, and search all 378 texts for the list and not-in-corpus questions.
3. **Independent review.** A separate AI agent that had not drafted the questions checked each
   one against the full papers (`benchmark/review_by_agent.md`,
   `benchmark/expansion/review_by_agent_expansion.md`). Its fixes were applied.
4. **Human verification.** Shintaro checked every question against its evidence; all were kept.

Status: version 2 is frozen (SHA-256 in `benchmark/README.md`). It differs from version 1 in nine
expansion questions, revised after the second agent review and re-checked by hand.

## Running the evaluation

`assignment2/scripts/run_benchmark.py` runs the benchmark on the closed-book model and the spaCy
and LLM graphs (363 papers), next to the exam script `run_qa_eval.py`. From `assignment2/scripts/`:
`python run_benchmark.py --dry-run`, then `python run_benchmark.py`. Details in
`benchmark/runner/README.md`.

## Files

| Path | What it is |
| --- | --- |
| `benchmark/benchmark_v2.json` | the benchmark (version 2; use this one) |
| `../assignment2/scripts/run_benchmark.py` | the evaluation script, with `paper_metadata.csv` (authors, year and title of the 378 papers) and `fetch_paper_metadata.py`, which built it |
| `benchmark/runner/README.md` | how to run the evaluation |
| `benchmark/README.md` | the full build record: decisions, checks, review rounds |
| `benchmark/expansion/` | the 24 full-corpus questions and their checks |
| `report.md` | report draft |

Not included: the paper texts (licences; the benchmark holds only short quotes), the generated
check outputs that contain search-hit snippets from the papers (`candidates.json`,
`expansion/expansion_candidates.json`), and the human review records. The checking scripts expect the
texts locally (`benchmark/texts/` for the six papers, `ner_assignment1/texts/` for all 378).
