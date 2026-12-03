# Plan: expand beyond the six-paper sample

Team: Victor Shi and Shintaro Sakai, L665 (Fall 2026).

This is final-project work. Assignment 2 asked for a manageable sample and allowed starting small; we used six documents. The full Assignment 1 package has **378** texts. Those six stay as the A2 baseline. This plan grows the graph-construction set for the final project and presentation.

## Why expand

The closed-book text model beat both graphs on external SLP exams (12/14 vs 5/14 and 2/14) mostly because those exams ask textbook facts the six-paper graphs never stored. A larger graph will not invent lesion-site tables, but it should:

- cover more disorders, features, assessments, and technologies from our corpus
- support an open-book text baseline over more passages
- show the extraction pipeline scales past the A2 demo

## Decisions (locked)

| Choice | Decision |
|---|---|
| Size | **All 378**. Keep the original 6 as the A2 baseline; do not overwrite those artifacts. |
| Extractors | **spaCy + LLM** on the graph split |
| Launch | spaCy finished on `gpu-interactive`. LLM continues on **`gpu`** with **`--time=16:00:00`** (partition max 2 days), resumable checkpoints. |
| Eval / holdout | **Both**: keep external Quizlet/CETP exams held out, **and** hold out **~15 corpus papers** from the graph for open-book text RAG |
| Main slide goal | **(b) fairer text-vs-graph comparison** (scaling is supporting evidence, not the headline) |
| Sample vs full | **Also compare N=6 vs N=378** on the same external exam questions (`graph_*_n6` vs `graph_*_n378`) so the presentation shows the coverage gap |
| Graphs | Keep **spaCy and LLM graphs separate**; do not merge |
| Storage | New `*_n378` filenames only; texts under `/N/project/CoRSAL/L665_Assignment2_work/` |

### Runtime reality (why we checkpoint)

Corpus estimate from `submission.zip` texts: **~2,705 LLM chunks** at `CHUNK_CHARS=6000` (~14M chars total). At ~10–40 s/chunk that is roughly **~8–30 hours** of REALLMS wall time — **not one 4-hour job**. spaCy on 378 should fit comfortably in a single 4-hour job.

Plan:

1. Write **per-doc checkpoints** (JSONL/ partial TTL) so a killed job resumes without redoing finished docs.
2. Chain multiple `sbatch -p gpu-interactive -t 4:00:00` jobs over the 48-hour window until LLM finishes.
3. Prefer **spaCy first** so the fairer comparison always has a complete graph even if LLM is still catching up.
4. Note: LLM extraction is an HTTPS client to REALLMS; it does not use the GPU for inference. We still submit on `gpu-interactive` as requested for the shorter queue/limit.

## What normal KG papers do (scale)

Published literature KGs are usually **“use the whole domain corpus you have,”** not a tiny demo:

| Kind of paper | Typical scale | Example |
|---|---|---|
| Big biomedical / PubMed KGs | **millions** of abstracts | PKG (~29M), GLKB (~33M), PKG 2.0 (~36M papers) |
| NLP / ACL Anthology KGs | **tens of thousands** of papers | SciNLP-KG (~30k), NLP-AKG (~61k), ACLBot (~106k) |
| Course / pilot / domain slice | **hundreds** of docs | common when the corpus is already filtered to a niche |

So **378 is normal for a domain-specific project** (our whole CP/dysarthria text set). What papers emphasize more than raw N:

1. **Provenance** — every triple points back to a paper/span.
2. **Separate extractors or stages** — cheap NER/rules first; LLM or curation for harder relations.
3. **Quality sampling** — manual review of a triple sample, not hand-labeling everything.
4. **Holdout / eval design** — questions or docs not used to build the graph.
5. **They rarely LLM-extract every full-text chunk of millions of papers** without a cheap first pass; full LLM extraction is usually on abstracts, tables, or a filtered subset.

**Practical takeaway for us:** spaCy over all 378 is the standard “scale the pipeline” move. LLM over all 378 is ambitious but defensible if we budget REALLMS and keep spaCy as the always-complete graph.

## Document selection

Source pool: **all 378** texts inside `/N/project/CoRSAL/L665_Assignment1_submit/submission.zip` (`cp_dysarthria_ner/texts/`), with metadata from Assignment 1 `sources.csv` / splits where available.

Rules:

1. Keep the original six ids forever as the A2 baseline (separate files).
2. Use the full 378 for the expansion; no further downsampling unless REALLMS budget forces an LLM subset.
3. Cap very long papers via the existing LLM chunker (`CHUNK_CHARS=6000`).
4. Write `sources_expand_n378.csv` with id, title, source URL, license, and `split=graph|rag_holdout`.
5. Never put `rag_holdout` documents into either knowledge graph.

## Pipeline steps (after you approve)

1. **Unzip / copy texts** into `/N/project/CoRSAL/L665_Assignment2_work/texts_expand/` (or a dated subfolder). Keep licenses in the manifest. Do not commit the paper texts to GitHub.
2. **Point the extractors at the new manifest and text dir** via arguments or a small config, without breaking the six-paper paths in `common.py`.
3. **Run spaCy extraction** on graph docs (378 minus ~15 RAG holdouts) via `sbatch -p gpu-interactive -t 4:00:00` (extend `spacy_extract.slurm`). Expect one job to finish.
4. **Run LLM extraction** the same way: HTTPS client to REALLMS `qwen3.8-27b`, temperature 0, **checkpoint after each document**, resume on requeue. Expect **several chained 4-hour jobs** within the 48-hour window (~2.7k chunks; see runtime note above).
5. **Write Turtle + JSONL** as `*_n378.*`. Re-run SPARQL / label search for `dysarthria`.
6. **Human review**: sample ~16–24 triples (8–12 per extractor) into `reviewed_sample_n378.csv`.
7. **Open-book text baseline**: retrieve passages from graph docs + holdout docs separately; answer the same 14 keyed exam questions; compare to `text_closed`, `graph_spacy`, `graph_llm`.
8. **Optional**: Turtle Graph Studio / Protégé screenshots of a subgraph (full 378-doc graph will be a hairball).
9. **Document and push** code/manifests/results only (no paper texts, no model weights, no API keys), authored as Victor.

## What we will not do

- Merge spaCy and LLM triples into one graph
- Claim the expanded graph is a medical reference
- Put Quizlet/CETP answers into the training or graph data
- Fine-tune `qwen3.8-27b` on the exams
- Commit licensed paper full texts to GitHub
- Overwrite the A2 six-paper graph files

## Risks

- **LLM cost / time**: 378 papers × chunks can be hundreds to thousands of REALLMS calls. spaCy-first is mandatory; LLM-all-378 needs an explicit budget answer.
- **Noise**: more documents means more false triples. Keep the reviewed sample and abstention metric.
- **Exam mismatch**: even 378 papers may not encode “Parkinson’s → hypokinetic” as a textbook triple. Graph gains may show up more on corpus-grounded questions than on Praxis-style items.
- **Storage / licenses**: texts stay on BigRed200; manifests record license URLs.

## Success criteria for the presentation

- Manifest of 378 documents with clear graph vs RAG-holdout split
- Separate spaCy and LLM graphs for N=378, plus the original N=6 baselines
- QA table comparing **N=6 vs N=378** on the same exams (`text_closed`, `graph_*_n6`, `graph_*_n378`), plus open-book text when ready
- Short write-up of what improved with the larger graph and what still abstains

## Implementation status

- Texts unpacked to `/N/project/CoRSAL/L665_Assignment2_work/texts_expand/`
- Manifest: `sources_expand_n378.csv` (363 `graph`, 15 `rag_holdout`)
- spaCy job **9249525** COMPLETED → 1,712 triples + Turtle
- LLM: first pass TIMEOUT on `gpu-interactive`; resume job **9270636** on `gpu` 16h COMPLETED → 12,164 triples + Turtle
- QA compare run finished: `evaluation/qa_compare_n6_n378.md` (LLM 2/14 → 7/14; spaCy 5/14 → 4/14; text_closed 12/14)
- Full procedure write-up: `evaluation/expand_and_qa_procedure.md`

## Open questions

**None blocking.** All planning questions answered. Ready to implement when you say go.

Recorded answers:

1. Size → **378**
2. Extractors → **spaCy + LLM**, `sbatch` on **`gpu-interactive`** (4h MaxTime), checkpoint/resume
3. Holdout → **both** (external exams + ~15 corpus RAG holdouts)
4. Slide goal → **fairer text-vs-graph comparison**
5. Budget → **48h overall window**; per job capped at **4h**; save checkpoints so incomplete 4h runs are not wasted
6. Overwrite → **`*_n378` only**; keep A2 six-paper graphs
