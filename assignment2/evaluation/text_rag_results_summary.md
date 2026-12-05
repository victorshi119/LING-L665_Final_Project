# Text RAG results

Model: `qwen3.8-27b`. Chunks ~1200 chars, top-8.

## Literature benchmark

| System | Group | n | Correct | Partial | Abstained | Gold doc hit | Quote hit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| text_rag_holdout | single_fact | 22 | 0 | 0 | 22 | 0 | 0 |
| text_rag_holdout | list_one_paper | 6 | 0 | 0 | 6 | 0 | 0 |
| text_rag_holdout | qualifier | 11 | 0 | 0 | 11 | 0 | 0 |
| text_rag_holdout | numbers | 10 | 0 | 0 | 10 | 0 | 0 |
| text_rag_holdout | multi_hop | 6 | 0 | 0 | 6 | 0 | 0 |
| text_rag_holdout | list_across_papers | 8 | 0 | 0 | 8 | 0 | 0 |
| text_rag_holdout | not_in_corpus | 6 | 6 | 0 | 6 | 0 | 0 |
| text_rag_holdout | strength: grounding | 49 | 0 | 0 | 49 | 0 | 0 |
| text_rag_holdout | strength: connecting | 14 | 0 | 0 | 14 | 0 | 0 |
| text_rag_holdout | strength: gaps | 6 | 6 | 0 | 6 | 0 | 0 |
| text_rag_holdout | all | 69 | 6 | 0 | 69 | 0 | 0 |
| text_rag_graph | single_fact | 22 | 18 | 3 | 1 | 22 | 22 |
| text_rag_graph | list_one_paper | 6 | 5 | 1 | 0 | 6 | 6 |
| text_rag_graph | qualifier | 11 | 9 | 2 | 0 | 11 | 10 |
| text_rag_graph | numbers | 10 | 10 | 0 | 0 | 10 | 10 |
| text_rag_graph | multi_hop | 6 | 2 | 3 | 1 | 6 | 6 |
| text_rag_graph | list_across_papers | 8 | 2 | 3 | 3 | 8 | 7 |
| text_rag_graph | not_in_corpus | 6 | 6 | 0 | 6 | 0 | 0 |
| text_rag_graph | strength: grounding | 49 | 42 | 6 | 1 | 49 | 48 |
| text_rag_graph | strength: connecting | 14 | 4 | 6 | 4 | 14 | 13 |
| text_rag_graph | strength: gaps | 6 | 6 | 0 | 6 | 0 | 0 |
| text_rag_graph | all | 69 | 52 | 12 | 11 | 63 | 61 |


## Quizlet / CETP exams

| System | Correct | Abstained | n |
| --- | ---: | ---: | ---: |
| text_rag_holdout | 3/14 | 10 | 14 |
| text_rag_graph | 7/14 | 5 | 14 |

Holdout RAG uses only the 15 `rag_holdout` papers (not in either KG). Graph-doc RAG uses the 363 graph-split papers — the fair open-book text arm for the literature benchmark.

## Headline

| System | Literature (69) correct | Quizlet (14) correct |
| --- | ---: | ---: |
| text_rag_holdout | 6/69 | 3/14 |
| text_rag_graph | **52/69** | 7/14 |
| closed_book (prior) | 9/69 | 12/14 |
| graph_spacy 363 (prior) | 12/69 | 4/14 |
| graph_llm 363 (prior) | 21/69 | 7/14 |
