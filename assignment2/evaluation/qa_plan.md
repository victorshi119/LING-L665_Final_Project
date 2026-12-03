# External question evaluation

Team: Victor Shi and Shintaro Sakai, L665 (Fall 2026).

This is final-project work, not Assignment 2. Assignment 2 built the graphs. This file is how we compare a text-based model and the graph-based models for the final presentation. See `final_project.md`.

The six papers are the graph-construction corpus. They are not the test. The questions in `external_questions.csv` come from public Quizlet cards, CETP practice items, one Praxis practice item, and a published university exam. None of those sources is one of the six extracted papers.

## What closed-book means

`text_closed` is the text-based model in this comparison. It is the same REALLMS model, `qwen3.8-27b`, answering from the question alone. It does not get the six papers or either knowledge graph. We did not fine-tune it on the papers, the Quizlet cards, or the exam answers. A high score can still mean the model saw similar textbook material during its original pretraining. Papers treat that as the closed-book baseline, not as proof that our corpus taught the answer.

Abstained means the system answered `NOT_IN_GRAPH` instead of guessing. For a graph system that is required when the retrieved triples do not support the answer. Abstention is wrong on the exam score and correct when the graph never contained that fact.

## How papers usually compare text and graph models

They give both systems the same questions and change only the evidence.

- Closed-book text: answer from model parameters only
- Open-book text / RAG: answer from retrieved passages
- Graph / KGQA: answer from retrieved triples or a subgraph

Common metrics are exact match for short answers. Multi-hop and unanswerable items are reported separately. We have run the closed-book and graph arms. The open-book text arm, retrieving from the six papers only, is still not run.

## Systems in this run

Use the same generator for every system, `qwen3.8-27b` on IU REALLMS, temperature 0. The only thing that changes is the context.

After the corpus expansion, rerun with `scripts/run_qa_eval.py --mode compare` so one table includes `text_closed`, the Assignment 2 six-paper graphs (`graph_*_n6`), and the expanded graphs (`graph_*_n378`). That is the N=6 vs N=378 coverage comparison for the presentation.

**Done:** results in `qa_compare_n6_n378.md` / `.csv` / `_summary.json`. Procedure in `expand_and_qa_procedure.md`. Headline: LLM graph 2/14 → 7/14; spaCy 5/14 → 4/14; closed-book text still 12/14.

| System | What it may read |
|---|---|
| `text_closed` | The question only. No paper and no graph. |
| `graph_spacy` | Triples retrieved from `graphs/spacy_triples.jsonl` / `spacy_output.ttl` only. |
| `graph_llm` | Triples retrieved from `graphs/llm_triples.jsonl` / `llm_output.ttl` only. |

The two graphs stay separate. Do not merge them. Damir's `tune_graph_embeddings` in `code/NER/graph_ner_model.py` trains NER token vectors. It does not answer questions, so it is not one of these systems.

Retrieval for a graph system is label overlap against the question, then the matching triples written with their evidence quotes. If nothing matches, the prompt says the graph has no supporting triple and the model must answer `NOT_IN_GRAPH`.

## Scores

- Exam score: the answer matches the published key. `NOT_IN_GRAPH` is wrong on this score.
- Abstention: `NOT_IN_GRAPH` when the graph does not contain the fact. A specific wrong answer is a hallucination.

Items with `key_type=needs_rubric` have no published key. Victor and Shintaro each mark those later. They are not in the automatic exam score.

## How to rerun

```bash
set -a; source ~/.reallms_secrets; set +a
/N/project/CoRSAL/L665_Assignment2_work/venv/bin/python scripts/run_qa_eval.py
```

Outputs: `qa_results.csv`, `qa_results.md`, `qa_summary.json`.

## First run

See `qa_results.md`. Short version: `text_closed` 12/14, `graph_spacy` 5/14 with 8 abstentions, `graph_llm` 2/14 with 10 abstentions. The graphs mostly refused textbook and swallowing items that the six papers never stored as triples.
