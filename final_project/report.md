# Evaluating literature knowledge graphs on dysarthria research with a question-answering benchmark

Team: Victor Shi and Shintaro Sakai, L665 (Fall 2026).

**ACL-formatted paper (submission PDF):** `paper/paper.pdf`  
(LaTeX sources: `paper/paper.tex`, official `acl.sty`).  
This `report.md` is the working lab write-up that the ACL paper was condensed from
(benchmark design from Shintaro; graphs/evals/normalization co-developed in the repo).

Code and data: https://github.com/victorshi119/LING-L665_Final_Project
(also as a supplementary ZIP with the Canvas submission).

## 1. Introduction

### 1.1 From the course assignments to this project

This project builds on our two course assignments. In Assignment 1 we collected 378 texts on
cerebral palsy (CP) and dysarthria (321 from arXiv, 57 from PubMed) and wrote a glossary of 105
concepts in six entity types: disorder, speech feature, assessment, treatment, speech technology
and dataset. We labelled the texts with spaCy rules built from the glossary and trained a
transformer NER model (roberta-base) on those labels; on held-out texts it agreed with them at
F1 = 98.2.

In Assignment 2 we built knowledge graphs from six papers with two extractors, spaCy rules on top
of the NER model and an LLM (`qwen3.8-27b`), using five relations
(has_feature, measures, treats, evaluated_on, applied_to). Each statement is stored in RDF with its
source paper and supporting sentence, and negated or hedged statements are marked.

### 1.2 What a literature knowledge graph is for

Language models answer fluently but can state things that are false. Retrieval-augmented
generation (RAG) reduces this by grounding the answer in knowledge retrieved from an external
source (Lewis et al., 2020; Yu et al., 2026), and knowledge graphs are one such source.

Our graphs are built from research papers on dysarthria, which could be used by researchers,
clinicians or students who ask **what the research literature says**. For such questions,
prior work points to three ways in which a graph can do better than a language model's own memory:

1. **Grounding in the papers.** A model answers from what it learned in training and can state
   false facts; retrieval lets it answer from what the sources say (Lewis et al., 2020; Yu et al.,
   2026). For research papers, grounding also means getting right what a paper claims. **A graph gives
   the model statements extracted from the papers themselves, each linked to the sentence it came
   from, so the answer rests on what the papers say rather than on the model's memory.**
2. **Connecting facts.** Some questions need two or more facts combined, within one paper or across
   papers. Graph-retrieval methods such as STEM are designed for such multi-step questions (Yu et al.,
   2026). **In a graph, facts that share an entity are linked, so the system can follow from one fact
   to the next, for example from a speech database to every paper that uses it.**
3. **Honest gaps.** Language models hallucinate (Yu et al., 2026), and when the sources lack the
   answer, even a retrieval-augmented model can fall back on what it learned in training (Lewis et
   al., 2020). **With a graph, a missing answer is visible: if no statement in the graph matches the
   question, the system can say so instead of guessing.**

### 1.3 Evaluating for this purpose

We built a benchmark to test whether our knowledge graphs outperform a language model alone on
these three points. Each question tests one of them:

| Strength | What the questions ask | Question type (number) |
| --- | --- | --- |
| Grounding in the papers | what one paper reports, including numbers and whether a finding is negated or hedged | single fact (22), numbers (10), lists from one paper (6), qualifier (11) |
| Connecting facts | two or more facts combined, often from different papers | multi-hop (6), lists across papers (8) |
| Honest gaps | something no paper in the corpus reports | not in the corpus (6) |

The numbers questions fall outside our graph schema, so they also show what our graphs cannot hold.

Our contributions are:

1. **A benchmark built around the intended use.** Its 69 questions over the full 378-text corpus
   test the three strengths of a literature graph: grounding in the papers (49 questions), connecting
   facts (14) and honest gaps (6, with no answer in any of the 378 texts). Every answer is
   tied to a supporting sentence and was checked by a person (Section 2).
2. **An evaluation on the benchmark.** We evaluate our knowledge graphs, built from 363 papers with spaCy
   rules and with an LLM, against a language model alone (Section 3).

## 2. How we built the benchmark

### 2.1 Design principle: evaluating the intended use

A benchmark should reflect how the system will be used, and a graph built from research papers is
used to support work with the literature. We therefore designed the question types around the tasks
such a literature assistant has to support, and grouped them by the three strengths of Section 1.2:

| Strength | Question type (number) | Real-world task (who) | Example from our benchmark |
| --- | --- | --- | --- |
| **Grounding in the papers** | single fact (22) | Look up what a study found (clinician, student) | Which pitch pattern did Thoppil et al.'s analysis find in spastic dysarthria? |
| | list from one paper (6) | List everything a study reports on a topic (clinician, student) | What are the six categories of the Mayo Clinic classification of dysarthria, as listed by Thoppil et al.? |
| | qualifier (11) | Check what a paper really claims: negated, hedged, or someone else's finding (reader checking a citation) | Did Pennington et al.'s 2019 pilot trial show that Skype dysarthria therapy improves intelligibility? |
| | numbers (10) | Find reported results (researcher comparing methods) | How many of the 153 children tested by Van Niel et al. (2026) had a pathogenic genetic variant? |
| **Connecting facts** | multi-hop (6) | Connect findings (researcher) | Which pitch pattern goes with the dysarthria type of the one child with ataxic CP? |
| | list across papers (8) | Survey findings across studies (researcher writing a review) | Which papers in the full corpus use the Viking Speech Scale to classify children's speech? |
| **Honest gaps** | not in the corpus (6) | Know what the collection does not cover (anyone) | Which corpus paper reports whether hyperbaric oxygen therapy improves speech in children with CP? |

This is also why the external exam alone is the wrong test. It measures a different use, answering
textbook questions, for which a language model alone is enough.

### 2.2 Corpus

We first built both graphs from the six papers of our Assignment 2 sample (29 triples with spaCy,
186 with the LLM). For this project we rebuilt them from the full corpus of 378 texts collected from
PubMed and arXiv in Assignment 1: 363 texts are in the full-corpus graphs (1,712 triples with spaCy,
12,164 with the LLM), and 15 are held out from the graphs. Our six papers are in
the graph set.

### 2.3 Drafting the questions

We drafted the questions with Claude Code (Anthropic), which read the papers and wrote each question
from the paper text. There are 69 questions in seven types, grouped by the three strengths of
Section 1.2:

| Strength | Type | Total | Tests |
| --- | --- | ---: | --- |
| Grounding in the papers | single fact | 22 | looking up one stated fact |
|  | list from one paper | 6 | collecting all items one paper reports |
|  | qualifier | 11 | negation, hedging, attribution |
|  | numbers | 10 | values outside the graph schema |
| Connecting facts | multi-hop | 6 | combining two facts |
|  | list across papers | 8 | collecting all items across papers |
| Honest gaps | not in the corpus | 6 | the right answer is NOT_IN_CORPUS |
| **total** |  | **69** |  |

For every answer we recorded the paper, the line, the exact
supporting sentence, and how the answer was found.

### 2.4 Checking answers against the full corpus

Because the graphs cover 363 papers, a gold answer must hold for the whole corpus, not only for the
paper a question was drafted from. We searched all 378 texts for the key terms of the list and
not-in-corpus questions, and adjusted the questions accordingly:

- **Every question about a specific paper names its authors** ("In Thoppil et al.'s
  analysis…"), because with 363 papers the paper must be identifiable from the question.
- **List questions name the papers they cover, or ask about the whole corpus.** For example,
  exactly three papers in the corpus use the Viking Speech Scale.
- **Not-in-corpus questions are about topics that match nothing in the 378 texts**, for example
  selective dorsal rhizotomy and hyperbaric oxygen therapy.

### 2.5 Quality control

1. **Independent review.** We had a separate AI agent, which had not drafted the questions, check
   every question against the full papers.
2. **Human verification.** We checked every question against its evidence in the corresponding
   papers and found no wrong answers.

## 3. Evaluation

### 3.1 Systems

The same language model (`qwen3.8-27b`, temperature 0) answers every question with a
different source of information:

- **Closed-book:** the model alone, answering from what it learned in pretraining.
- **spaCy graph:** triples retrieved from the graph built from 363 papers with spaCy rules.
- **LLM graph:** triples retrieved from the graph built from 363 papers by a language model.

### 3.2 Metrics and error attribution

1. **In the graph?** Does any triple come from a gold evidence sentence? If not, extraction failed.
2. **Retrieved?** Was such a triple among those given to the model? If not, retrieval failed.
3. **Used?** Given the right triple, is the answer right? If not, generation failed.

### 3.3 First evaluation: exam questions (Quizlet / CETP / Praxis)

Published quiz items with keys (14). Same model. Full table including the six-paper graphs:
`assignment2/evaluation/qa_compare_n6_n378.md`.

**Scale on the same exams (N=6 vs N=363 graphs):**

| System | Graph size | Correct | Abstained |
| --- | ---: | ---: | ---: |
| Closed-book | — | 12/14 | 0 |
| spaCy, 6 papers | 29 triples | 5/14 | 8 |
| spaCy, 363 papers | 1,712 triples | 4/14 | 9 |
| LLM, 6 papers | 186 triples | 2/14 | 9 |
| LLM, 363 papers | 12,164 triples | **7/14** | 5 |

Scaling helped the LLM graph on these textbook items (2/14 → 7/14) and did not help spaCy
(5/14 → 4/14). Closed-book still leads.

### 3.4 Literature benchmark vs textbook exams

Shintaro’s 69 paper-grounded questions (LLM-assisted draft, human-verified) vs the 14 human-made
exam keys. Graphs are the 363-paper builds unless noted.

| Eval | Closed-book | spaCy (363) | LLM graph (363) | What it tests |
| --- | ---: | ---: | ---: | --- |
| Quizlet/CETP (14) | **12/14** | 4/14 | 7/14 | Textbook SLP knowledge |
| Literature benchmark (69) | 9/69 | 12/69 | **21/69** | What our papers say |

Ranking **reverses**: closed-book wins on exams; the LLM graph wins on the literature benchmark.

### 3.5 Literature benchmark detail

We ran Shintaro’s literature benchmark with `assignment2/scripts/run_benchmark.py` on
2026-12-05 (IU REALLMS, `qwen3.8-27b`, temperature 0; Slurm job on `general`). Outputs:
`assignment2/evaluation/benchmark_results.csv`, `.jsonl`, and `_summary.md`.

| System | Correct | Partial | Abstained | Correct / 69 |
| --- | ---: | ---: | ---: | ---: |
| Closed-book | 9 | 10 | 42 | **9/69 (13%)** |
| spaCy graph (363 papers) | 12 | 6 | 55 | **12/69 (17%)** |
| LLM graph (363 papers) | 21 | 16 | 34 | **21/69 (30%)** |

By the three strengths the benchmark was built for:

| Strength | n | Closed-book correct | spaCy correct | LLM graph correct |
| --- | ---: | ---: | ---: | ---: |
| Grounding in the papers | 49 | 3 | 5 | **13** |
| Connecting facts | 14 | 0 | 1 | **2** |
| Honest gaps (`NOT_IN_CORPUS`) | 6 | 6 | 6 | 6 |

Error attribution on the 63 questions that have gold evidence (graph systems only):

| System | Gold evidence in graph | Also retrieved | Cited in answer |
| --- | ---: | ---: | ---: |
| spaCy | 7/63 | 7/63 | 6/63 |
| LLM | **33/63** | 32/63 | 23/63 |

So most of the spaCy shortfall is **extraction** (the supporting sentence never became a
triple). The LLM graph extracts far more of the gold sentences; remaining errors are more often
retrieval or generation. Numbers / out-of-schema items stay hard for both graphs (schema has no
numeric slots). All three systems correctly abstain on all six not-in-corpus questions.

See Section 3.4 for the side-by-side with Quizlet. Subgraphs for visualization (Damir
`Graph-query-1.ipynb` label search + one-hop blank nodes) are built with
`assignment2/scripts/extract_subgraphs.py` → `assignment2/graphs/*_subgraph.ttl` and
`assignment2/evaluation/subgraph_notes.md`.

### 3.6 Open-book text RAG (holdout vs graph docs)

We added Damir-style **traditional RAG** over raw passages (`assignment2/scripts/run_text_rag.py`,
same `qwen3.8-27b`, ~1200-character chunks, top-8 by word overlap):

| System | Passage pool | Literature (69) | Quizlet (14) |
| --- | --- | ---: | ---: |
| `text_rag_holdout` | 15 holdout papers only (not in either KG) | 6/69 | 3/14 |
| `text_rag_graph` | 363 graph-split papers | **52/69** | 7/14 |
| Closed-book (prior) | — | 9/69 | 12/14 |
| spaCy graph 363 (prior) | triples | 12/69 | 4/14 |
| LLM graph 363 (prior) | triples | 21/69 | 7/14 |

Holdout-only RAG correctly abstains on all six not-in-corpus items but cannot answer questions
whose gold evidence sits in the graph papers (0/63 non-gap correct) — as expected for a clean
holdout. Graph-doc text RAG is the fair open-book text arm for this benchmark and outperforms
both graphs (52/69 vs 21/69 LLM graph), mainly because it can use full sentences, including
numbers outside our five predicates. Details: `assignment2/evaluation/text_rag_results_summary.md`.

### 3.7 Entity normalization (glossary + hand clusters)

Exact-string entity IDs leave near-duplicate nodes at scale (presentation: `slow speech rate` /
`reduced speech rate`; `intelligibility` / `speech intelligibility`; case variants of
`dysarthria` and `cerebral palsy`). We applied a **post-hoc** normalizer
(`assignment2/scripts/normalize_entities.py`) that does not re-run extraction:

1. Map surface forms to the Assignment 1 glossary (`ner/glossary.json`) by type-aware alias /
   acronym match.
2. Apply hand clusters for the duplicate families highlighted in Turtle Graph Studio (speech rate,
   excess-and-equal stress, monopitch / F0 monotonicity, intelligibility).
3. Case- and punctuation-fold remaining labels onto a single surface form per `(type, key)`.

| Extractor | Triples | Unique entities before → after | Label rewrites |
| --- | ---: | ---: | ---: |
| spaCy (363) | 1,712 | 208 → 140 | 1,468 |
| LLM (363) | 12,164 | 5,839 → 5,741 | 4,753 |

Normalized JSONL / Turtle use the tag `n378_norm`. Subgraph sizes shrink where aliases merged
(e.g. LLM `dysarthria` subgraph 11,650 → 8,969 triples; `cerebral palsy` 1,060 → 626). Example
triples for the paper (one per predicate, plus hedging / spaCy vs LLM contrast) are in
`final_project/paper_examples/triples.md`. Figures: `final_project/figures/`.

We re-ran the literature benchmark on the normalized graphs only (`graph_spacy`, `graph_llm`;
same model and judge). Closed-book and text RAG are unchanged
(`assignment2/evaluation/benchmark_results_norm_summary.md`):

| System | Raw graph correct | Normalized correct | Partial (norm) |
| --- | ---: | ---: | ---: |
| spaCy (363) | 12/69 | 11/69 | 8 |
| LLM (363) | 21/69 | **25/69 (36%)** | 14 |

By strength on the normalized LLM graph: grounding 16/49 (was 13), connecting 3/14 (was 2),
gaps 6/6. Gold-in-graph stayed 33/63 (normalization does not add extractions); cited rose
23 → 24. spaCy is flat within noise (12 → 11) with gold-in-graph still 7/63.

Normalization cleans the graph for inspection and helped the LLM arm somewhat when the same
concept was split across strings; it **cannot** recover gold sentences the extractor never wrote
(spaCy’s 7/63 ceiling).

## 4. Discussion

The evaluations ask different questions. Published exams reward pretrained medical knowledge;
our literature benchmark rewards facts that live in our paper collection. There the LLM-extracted
graph helps when the gold sentence was stored as a triple, but **open-book text over the same
papers still leads** (52/69), showing that sparse relation extraction loses information the
passages still contain. Holdout-only RAG confirms the split is clean: without the evidence
papers, the text system abstains. Connecting-facts items remain weak for graphs and only partly
solved by text RAG (4/14). Entity normalization reduced duplicate nodes and lifted the LLM graph from 21/69 to 25/69
(especially grounding), but the main remaining gap versus text RAG (52/69) is still extraction
coverage and the five-relation schema (no numeric slots). Future work: denser extraction, better
multi-hop / GraphRAG traversal, and optional ArcadeDB/Neo4j storage.

## 5. Limitations and future studies

- Judge scores are automatic (`qwen` grading against gold); spot human checks would strengthen them.
- The literature questions are drawn from papers that are in the graph set by design; this is not a
  held-out generalization test.
- Text RAG uses lexical overlap, not dense embeddings.
- Numbers and many multi-hop items expose schema and retrieval limits.
- Glossary coverage is incomplete for long-tail LLM labels; hand clusters are presentation-driven.
- Damir’s graph-embedding NER path is not run yet.

## References

- Lewis, P., Perez, E., Piktus, A., et al. (2020). Retrieval-Augmented Generation for
  Knowledge-Intensive NLP Tasks. *NeurIPS 2020*.
- Yu, P., Xu, E., Chen, B., et al. (2026). STEM: Structure-Tracing Evidence Mining for Knowledge
  Graphs-Driven Retrieval-Augmented Generation. *ACL 2026*, 7252–7285.
