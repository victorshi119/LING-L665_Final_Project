# Benchmark runner

`run_benchmark.py` runs our 69-question benchmark on three systems with the same model
(`qwen3.8-27b` on REALLMS, temperature 0): `closed_book`, `graph_spacy` and `graph_llm` (the
363-paper graphs, `*_triples_n378.jsonl`). It works like `assignment2/scripts/run_qa_eval.py` (the
exam run) and reuses `common.py` and `llm_extract.py` from there, with four changes needed for this
benchmark:

1. **Papers.** 61 of the 69 questions name a paper ("In Kuschmann and Lowit's study ..."). Each
   triple is now shown with its paper (`[Kuschmann & Lowit 2021: <title>]`), and a question that
   names papers retrieves from those papers' triples only (up to 12 per paper). Authors come from
   `paper_metadata.csv` (built by `fetch_paper_metadata.py` from the arXiv and PubMed APIs; the
   manifest has no authors).
2. **Abstention.** All systems answer `NOT_IN_CORPUS` when they cannot answer. That is the right
   answer for the six not-in-corpus questions; elsewhere it counts as abstained.
3. **Scoring.** A judge call (same model) grades each answer against the gold answer and its
   evidence (correct / partial / wrong; gold items found and extra items for lists, giving set F1).
   The CSV has an empty `human_verdict` column for spot checks.
4. **Evidence.** For the graph systems the script records whether a triple from a gold evidence
   sentence exists in the graph, was retrieved, and was cited by the answer. This shows whether an
   error comes from extraction, retrieval or answering.

## How to run

The script is `assignment2/scripts/run_benchmark.py`, with `paper_metadata.csv` beside it. By
default it reads `final_project/benchmark/benchmark_v2.json`. From `assignment2/scripts/`, with
`REALLMS_API_KEY` set as for `run_qa_eval.py`:

```
# no model calls: which papers each question names, and whether the gold evidence is in the graph
python run_benchmark.py --dry-run

# a quick test on three questions
python run_benchmark.py --ids Q01 E17 E18 --out-prefix bench_test

# the full run
python run_benchmark.py
```

The full run makes 207 answer calls (69 questions x 3 systems) and up to about 190 judge calls.
Results are appended to `evaluation/benchmark_results.jsonl` as they come, so an interrupted run
resumes where it stopped. At the end the script writes `benchmark_results.csv` and
`benchmark_results_summary.md` / `.json`: one table per system with correct, partial, abstained
and list F1 per question type and per strength (grounding, connecting, gaps), and the evidence
counts for the graph systems.

Options: `--systems graph_llm` (a subset), `--no-judge` (grade by hand), `--per-paper 12`,
`--limit 20` (triples when a question names no paper).

## Checked without the model (dry run, 2026-12-04, benchmark_v2.json)

- Every question that names authors is matched to the right paper. "Korzekwa et al." matches the
  2019 paper and not Korzekwa's 2022 thesis.
- Q04, Q05, M04 and R02 name the mPASS platform instead of the authors. Only Calvo et al. (2021)
  mentions mPASS, so these retrieve from the whole graph by word overlap.
- A triple extracted from a gold evidence sentence exists for 33 of the 63 answerable questions in
  the LLM graph (32 of them retrieved) and for 7 in the spaCy graph. That is the most each graph can
  answer from its own evidence.
