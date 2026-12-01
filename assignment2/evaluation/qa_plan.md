# External question evaluation

Team: Victor Shi and Shintaro Sakai, L665 (Fall 2026).

The six papers are the training corpus. They are not the test. The questions in `external_questions.csv` come from public Quizlet cards, CETP practice items, one Praxis practice item, and a published university exam. None of those sources is one of the six extracted papers.

## Systems

Use the same generator for every system, `qwen3.8-27b` on IU REALLMS, temperature 0. The only thing that changes is the context.

| System | What it may read |
|---|---|
| `text_closed` | The question only. No paper and no graph. |
| `graph_spacy` | Triples retrieved from `graphs/spacy_output.ttl` only. |
| `graph_llm` | Triples retrieved from `graphs/llm_output.ttl` only. |

The two graphs stay separate. Do not merge them. Damir's `tune_graph_embeddings` in `code/NER/graph_ner_model.py` trains NER token vectors. It does not answer questions, so it is not one of these systems.

Retrieval for a graph system is label overlap against the question, then the matching triples written out as sentences with their evidence quotes. If nothing matches, the prompt says the graph has no supporting triple and the model must answer `NOT_IN_GRAPH`. The text system gets the same instruction when it does not know: answer `NOT_IN_GRAPH` rather than guess. A closed-book text model will still know many textbook facts. That is the comparison.

Giving the text model the six papers would not supply these answers. The exam items ask for lesion sites, type names, and treatment goals. The graphs store speech features, assessments, technologies, and datasets from the papers, not the textbook classification.

## Scores

Score each system twice.

- Exam score: the answer matches the published key. `NOT_IN_GRAPH` is wrong on this score.
- Abstention score: `NOT_IN_GRAPH` on an item whose fact is not in that graph. A specific answer that contradicts the key is a hallucination.

Report specific items and big-picture items separately. Items with `key_type=needs_rubric` have no published key. Victor and Shintaro each mark those as correct, partial, unsupported, or abstained. They do not go into the automatic exam score.

## What this can show

A high exam score for `text_closed` means the language model already knows the clinical fact. A high abstention score for a graph means the model did not invent a textbook fact from a graph that does not contain it. Neither number says the graph is medically complete. The graph can still be right about a feature it extracted, such as a pitch break with ataxic dysarthria, and unable to answer which lesion causes that type.
