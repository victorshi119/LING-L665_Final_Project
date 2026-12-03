# Final project continuation

Team: Victor Shi and Shintaro Sakai, L665 (Fall 2026).

Assignment 2 is done. The Canvas zip is `/N/project/CoRSAL/L665_Assignment2_submit/assignment2_submission.zip`. This note is for the final project and the presentation: how we evaluate the knowledge graphs against a text baseline, what we train next, and what is still open.

## Starting point from Assignment 2

- Schema and extractors in this folder
- spaCy graph and LLM graph in `graphs/`
- Domain NER weights and the six sample papers on BigRed200 at `/N/project/CoRSAL/L665_Assignment2_work/`
- Turtle Graph Studio and Protégé screenshots in `evaluation/screenshots/`
- Explosion pointed us to Ellf for Prodigy: `prodigy_license.md`

## Evaluation exams

There is no public gold relation benchmark for CP dysarthria. For the final project we use human-made quizzes that already include answers:

- Quizlet chapter 9 dysarthria quiz
- CETP practice items
- One Praxis motor-speech practice item
- Three Manipal B.ASLP prompts without a published key

The draft set is `evaluation/external_questions.csv`. The six Assignment 2 papers are training or graph-construction data only. The exam questions are outside those papers.

## Models we compare

Same generator for every system: `qwen3.8-27b` on IU REALLMS, temperature 0. Only the context changes.

| System | Role | Context |
|---|---|---|
| `text_closed` | Text-based closed-book baseline | Question only |
| `graph_spacy_n6` / `graph_llm_n6` | Graphs from the A2 six-paper sample | Retrieved triples only |
| `graph_spacy_n378` / `graph_llm_n378` | Graphs from the expanded corpus (graph split; ~15 RAG holdouts excluded) | Retrieved triples only |

`text_closed` was not fine-tuned on our papers or on the exam keys. A high score can mean the pretrained model already knew the textbook fact. Abstained means the system answered `NOT_IN_GRAPH` instead of guessing.

The expansion is done (`expand_corpus_plan.md`, procedure `evaluation/expand_and_qa_procedure.md`). Same external exams on N=6 and N=378: `evaluation/qa_compare_n6_n378.md`.

| System | Score |
|---|---|
| `text_closed` | 12/14 |
| `graph_spacy_n6` → `n378` | 5/14 → 4/14 |
| `graph_llm_n6` → `n378` | 2/14 → **7/14** |

## What to train or build next

1. Open-book text baseline over the 15 `rag_holdout` papers (and optionally graph docs).
2. Better graph retrieval than token overlap (noise hurt spaCy at N=378).
3. Optional graph-aware NER: Damir's course `code/NER/graph_ner_model.py` / `train_transformer_ner_graph_2.py`.
4. Optional Ellf/Prodigy NER correction; hand-score the three Manipal prompts.

## Presentation takeaway so far

Closed-book text still wins on these Praxis-style items. Expanding the corpus **helps the LLM graph** (2/14 → 7/14) and does **not** help the spaCy cue graph (5/14 → 4/14) under overlap retrieval. Abstention remains the right behavior when triples do not encode the exam fact (e.g. swallowing items).
