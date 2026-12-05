Hey Shintaro — final-project update (not Assignment 2). A2 is still done; zip unchanged at `/N/project/CoRSAL/L665_Assignment2_submit/assignment2_submission.zip`. Code: https://github.com/victorshi119/LING-L665_Final_Project under `assignment2/`.

## What we did

We expanded the knowledge graphs from the **6 A2 papers** to the **full 378-text corpus** (363 used for the graph; **15 held out** for later open-book text RAG). Then we scored the **same 14 exam questions** on both sizes.

**Read this first:** `evaluation/expand_and_qa_procedure.md` (how to rerun) and `evaluation/qa_compare_n6_n378.md` (results).

## Headline scores (same exams, same model `qwen3.8-27b`)

| System | Score |
|---|---|
| Closed-book text (question only) | **12/14** |
| spaCy graph, 6 papers → full corpus | 5/14 → **4/14** |
| LLM graph, 6 papers → full corpus | 2/14 → **7/14** |

So: scaling helped the **LLM** graph a lot; it did **not** help the spaCy cue graph (more triples made retrieval noisier). Closed-book text still wins on these textbook items. Abstaining (`NOT_IN_GRAPH`) is still correct when the graph has no fact (e.g. swallowing questions).

## Where things live on BigRed200

| What | Path |
|---|---|
| Expanded texts (not in git) | `/N/project/CoRSAL/L665_Assignment2_work/texts_expand/` |
| A2 six texts + NER model + venv | `/N/project/CoRSAL/L665_Assignment2_work/` |
| Manifest (graph vs RAG holdout) | `sources_expand_n378.csv` |
| Graphs in git | `graphs/*_n378.*` plus the old six-paper `graphs/*_triples.jsonl` |
| REALLMS key | `~/.reallms_secrets` → `REALLMS_API_KEY` |

## Docs map

| File | What it is |
|---|---|
| `expand_corpus_plan.md` | Decisions (N=378, holdouts, Slurm) |
| `evaluation/expand_and_qa_procedure.md` | Step-by-step to reproduce |
| `evaluation/qa_compare_n6_n378.md` | N=6 vs N=378 table + takeaway |
| `final_project.md` | Overall final-project status |
| `evaluation/qa_plan.md` | How we define the exam systems |

## Rerun (short)

```bash
cd /N/project/CoRSAL/L665_Victor_Shintaro/code/assignment2
VENV=/N/project/CoRSAL/L665_Assignment2_work/venv
# spaCy / LLM already finished; to resume LLM if needed:
sbatch llm_extract_n378.slurm
# QA compare again:
set -a; source ~/.reallms_secrets; set +a
$VENV/bin/python scripts/run_qa_eval.py --mode compare --out-prefix qa_compare_n6_n378
```

## Literature benchmark (Shintaro) — we ran the eval

Shintaro added 69 paper-grounded questions in `final_project/`. Victor ran the scorer on 2026-12-05:

| System | Correct / 69 |
|---|---:|
| Closed-book | 9 |
| spaCy graph | 12 |
| LLM graph | **21** |

On this literature test the **LLM graph beats closed-book** (unlike Quizlet). Details: `final_project/report.md` §3.4 and `evaluation/benchmark_results_summary.md`.

## Text RAG (done)

Open-book passage RAG is in `evaluation/text_rag_results_summary.md`:

| System | Literature 69 | Quizlet 14 |
|---|---:|---:|
| Holdout-only (15 papers) | 6/69 | 3/14 |
| Graph-doc text RAG (363) | **52/69** | 7/14 |
| LLM graph (prior) | 21/69 | 7/14 |

Holdout RAG abstains when evidence is not in the holdouts (clean split). Graph-doc text beats both KGs on the literature benchmark.

## Still open for us

1. Spot-check a sample of automatic judge verdicts  
2. Turtle Studio / Protégé screenshots of subgraphs  
3. Hand-score the three Manipal prompts  
4. Optional: Damir’s graph-embedding NER; Neo4j/ArcadeDB store  

— Victor
