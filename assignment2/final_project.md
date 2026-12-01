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
| `graph_spacy` | Graph-based model over the spaCy KG | Retrieved spaCy triples only |
| `graph_llm` | Graph-based model over the LLM KG | Retrieved LLM triples only |

`text_closed` was not fine-tuned on our papers or on the exam keys. A high score can mean the pretrained model already knew the textbook fact. Abstained means the system answered `NOT_IN_GRAPH` instead of guessing.

Papers usually keep the questions fixed and change the evidence: closed-book text, open-book text/RAG over passages, and graph retrieval over triples. We have run the closed-book and both graph arms. An open-book text arm that retrieves from the six papers only is still open.

First run: `evaluation/qa_results.md`. Closed-book text 12/14, spaCy graph 5/14 with 8 abstentions, LLM graph 2/14 with 10 abstentions. Plan and definitions: `evaluation/qa_plan.md`. Rerun: `scripts/run_qa_eval.py`.

## What to train or build next

1. Open-book text baseline: retrieve passages from the six papers, or from a larger held-out slice of the corpus, and answer the same exam questions. That is the usual text RAG comparison.
2. Better graph answering: improve retrieval beyond label overlap, keep the two graphs separate, and report exam score and abstention separately.
3. Optional graph-aware NER: Damir's `code/NER/graph_ner_model.py` and `train_transformer_ner_graph_2.py` tune graph embeddings from spaCy vectors for NER. That is a training track for better entity spans, not the exam QA model itself.
4. Optional human NER correction: Ellf includes Prodigy. Free Solo is one person. Use it to correct Assignment 1 spans and rebuild a cleaner DocBin if we want a stronger NER model for the final presentation.
5. Hand-score the three Manipal prompts together for the presentation slide on free-response items.

## Presentation takeaway so far

The language model already knows many SLP textbook facts. Our current graphs store features and paper-specific relations from six documents, not lesion-site classification. On external exams the graphs abstain often, which is honest when the triples are missing, and they do not beat closed-book text on exam accuracy. The next final-project claim should either enrich the graph until it can support those questions, or evaluate on questions that the graph can answer and that the closed-book model cannot, or both.
