| System | Group | n | Correct | Partial | Abstained | List F1 | Gold in graph | Retrieved | Cited |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| closed_book | single_fact | 22 | 2 | 0 | 13 | — | — | — | — |
| closed_book | list_one_paper | 6 | 1 | 3 | 1 | 0.59 | — | — | — |
| closed_book | qualifier | 11 | 0 | 3 | 5 | — | — | — | — |
| closed_book | numbers | 10 | 0 | 0 | 10 | — | — | — | — |
| closed_book | multi_hop | 6 | 0 | 2 | 2 | — | — | — | — |
| closed_book | list_across_papers | 8 | 0 | 2 | 5 | 0.267 | — | — | — |
| closed_book | not_in_corpus | 6 | 6 | 0 | 6 | — | — | — | — |
| closed_book | strength: grounding | 49 | 3 | 6 | 29 | 0.59 | — | — | — |
| closed_book | strength: connecting | 14 | 0 | 4 | 7 | 0.267 | — | — | — |
| closed_book | strength: gaps | 6 | 6 | 0 | 6 | — | — | — | — |
| closed_book | all | 69 | 9 | 10 | 42 | 0.469 | — | — | — |
| graph_spacy | single_fact | 22 | 4 | 1 | 16 | — | 3 | 3 | 3 |
| graph_spacy | list_one_paper | 6 | 0 | 1 | 5 | 0.0 | 0 | 0 | 0 |
| graph_spacy | qualifier | 11 | 1 | 1 | 9 | — | 3 | 3 | 2 |
| graph_spacy | numbers | 10 | 0 | 0 | 10 | — | 0 | 0 | 0 |
| graph_spacy | multi_hop | 6 | 0 | 0 | 5 | — | 0 | 0 | 0 |
| graph_spacy | list_across_papers | 8 | 1 | 3 | 4 | 0.717 | 1 | 1 | 1 |
| graph_spacy | not_in_corpus | 6 | 6 | 0 | 6 | — | 0 | 0 | 0 |
| graph_spacy | strength: grounding | 49 | 5 | 3 | 40 | 0.0 | 6 | 6 | 5 |
| graph_spacy | strength: connecting | 14 | 1 | 3 | 9 | 0.717 | 1 | 1 | 1 |
| graph_spacy | strength: gaps | 6 | 6 | 0 | 6 | — | 0 | 0 | 0 |
| graph_spacy | all | 69 | 12 | 6 | 55 | 0.573 | 7 | 7 | 6 |
| graph_llm | single_fact | 22 | 8 | 6 | 6 | — | 13 | 12 | 9 |
| graph_llm | list_one_paper | 6 | 3 | 0 | 3 | 1.0 | 3 | 3 | 3 |
| graph_llm | qualifier | 11 | 1 | 4 | 6 | — | 6 | 6 | 3 |
| graph_llm | numbers | 10 | 1 | 0 | 8 | — | 2 | 2 | 1 |
| graph_llm | multi_hop | 6 | 0 | 1 | 4 | — | 4 | 4 | 2 |
| graph_llm | list_across_papers | 8 | 2 | 5 | 1 | 0.738 | 5 | 5 | 5 |
| graph_llm | not_in_corpus | 6 | 6 | 0 | 6 | — | 0 | 0 | 0 |
| graph_llm | strength: grounding | 49 | 13 | 10 | 23 | 1.0 | 24 | 23 | 16 |
| graph_llm | strength: connecting | 14 | 2 | 6 | 5 | 0.738 | 9 | 9 | 7 |
| graph_llm | strength: gaps | 6 | 6 | 0 | 6 | — | 0 | 0 | 0 |
| graph_llm | all | 69 | 21 | 16 | 34 | 0.817 | 33 | 32 | 23 |

Correct and Partial come from the judge (blank verdicts if run with --no-judge). Gold in graph / Retrieved / Cited count questions with a triple extracted from a gold evidence sentence anywhere in the graph / among the retrieved triples / among the triples the answer cited (not-in-corpus questions have no evidence, so they count 0).
