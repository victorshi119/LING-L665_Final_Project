# Procedure: expand corpus (N=378) and compare N=6 vs N=378 QA

Team: Victor Shi and Shintaro Sakai, L665 (Fall 2026).  
For a short teammate summary, see `../team_note.md`. Plan: `../expand_corpus_plan.md`. Results: `qa_compare_n6_n378.md`.

## Goal

Build spaCy and LLM knowledge graphs over the full Assignment 1 text set (graph split), keep the Assignment 2 six-paper graphs as baselines, and score the same held-out external exams on both scales so the presentation can show the coverage difference.

**Already finished on BigRed200 (2026-12-01 … 2026-12-03).** You only need this file if you want to reproduce or extend the run.

## Inputs (not in GitHub)

| Item | Path |
|---|---|
| Full texts (378) | `/N/project/CoRSAL/L665_Assignment2_work/texts_expand/` (from A1 `submission.zip`) |
| Domain NER | `/N/project/CoRSAL/L665_Assignment2_work/model-best` |
| A2 six texts | `/N/project/CoRSAL/L665_Assignment2_work/texts/` |
| REALLMS key | `REALLMS_API_KEY` via `~/.reallms_secrets` |
| Venv | `/N/project/CoRSAL/L665_Assignment2_work/venv` |

## Manifest and holdout

```bash
cd /N/project/CoRSAL/L665_Victor_Shintaro/code/assignment2
# texts already unpacked into texts_expand/
$VENV/bin/python scripts/prepare_expand.py
```

Produces `sources_expand_n378.csv`:

- **363** documents with `split=graph` (used for extraction)
- **15** documents with `split=rag_holdout` (held out of both graphs for open-book text later)
- Original six A2 ids marked `a2_baseline=yes` and kept in the graph split

## spaCy extraction (N=378)

```bash
sbatch spacy_extract_n378.slurm
# partition was gpu-interactive, walltime 4h; job 9249525 COMPLETED in ~1h09m
```

Command inside the job:

```bash
python scripts/spacy_extract.py \
  --sources sources_expand_n378.csv \
  --text-dir /N/project/CoRSAL/L665_Assignment2_work/texts_expand \
  --tag n378 --split graph --resume
python scripts/to_turtle.py --tag n378 --extractors spacy
```

Outputs:

- `graphs/checkpoints/spacy_n378/{doc_id}.jsonl` (per-doc resume)
- `graphs/spacy_triples_n378.jsonl`
- `graphs/spacy_output_n378.ttl`

## LLM extraction (N=378)

First pass on `gpu-interactive` (4h) timed out at 146/363 docs (job 9250299).  
Resume on **`gpu`** with **16h** walltime:

```bash
sbatch llm_extract_n378.slurm
# job 9270636 COMPLETED in ~8h39m; processed 217 new + skipped 146
```

Same flags as spaCy (`--tag n378 --split graph --resume`). Model: `qwen3.8-27b` on IU REALLMS, temperature 0.

Outputs:

- `graphs/checkpoints/llm_n378/{doc_id}.jsonl`
- `graphs/llm_triples_n378.jsonl`
- `graphs/llm_output_n378.ttl`

A2 baselines remain untouched: `graphs/spacy_triples.jsonl`, `graphs/llm_triples.jsonl`.

## External-exam QA compare

Same 14 published-key items in `external_questions.csv`. Generator always `qwen3.8-27b`, temperature 0.

| System | Evidence |
|---|---|
| `text_closed` | Question only |
| `graph_spacy_n6` | Retrieved triples from A2 spaCy graph |
| `graph_llm_n6` | Retrieved triples from A2 LLM graph |
| `graph_spacy_n378` | Retrieved triples from expanded spaCy graph |
| `graph_llm_n378` | Retrieved triples from expanded LLM graph |

```bash
# Prefer general (no GPU); REALLMS is HTTPS-only. Or run on a login node:
sbatch qa_compare_n6_n378.slurm
# or:
set -a; source ~/.reallms_secrets; set +a
$VENV/bin/python scripts/run_qa_eval.py --mode compare --out-prefix qa_compare_n6_n378
```

This compare was run on 2026-12-03 from the assignment2 directory (~6 minutes).

Writes:

- `evaluation/qa_compare_n6_n378.csv`
- `evaluation/qa_compare_n6_n378_summary.json`
- `evaluation/qa_compare_n6_n378.md` (interpreted results)

Graph systems must answer from retrieved triples only or reply `NOT_IN_GRAPH`.

### Headline results

| System | Score |
|---|---|
| `text_closed` | 12/14 |
| `graph_spacy_n6` → `n378` | 5/14 → 4/14 |
| `graph_llm_n6` → `n378` | 2/14 → **7/14** |

## What we do not do

- Merge spaCy and LLM graphs
- Put Quizlet/CETP keys into the graph or training data
- Commit paper texts, NER weights, or API keys
- Overwrite the six-paper A2 artifacts

## Results

See `qa_compare_n6_n378.md` after the QA job finishes. Triple counts at extraction time:

| Graph | Docs in graph | Triples (JSONL lines) |
|---|---:|---:|
| spaCy n6 | 6 | 29 |
| LLM n6 | 6 | 186 |
| spaCy n378 | 363 | 1712 |
| LLM n378 | 363 | 12164 |
