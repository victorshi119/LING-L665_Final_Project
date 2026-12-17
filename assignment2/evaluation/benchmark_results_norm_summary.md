| System | Group | n | Correct | Partial | Abstained | List F1 | Gold in graph | Retrieved | Cited |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| graph_spacy | single_fact | 22 | 4 | 1 | 16 | — | 3 | 3 | 3 |
| graph_spacy | list_one_paper | 6 | 0 | 1 | 5 | 0.25 | 0 | 0 | 0 |
| graph_spacy | qualifier | 11 | 0 | 2 | 9 | — | 3 | 3 | 2 |
| graph_spacy | numbers | 10 | 0 | 0 | 9 | — | 0 | 0 | 0 |
| graph_spacy | multi_hop | 6 | 0 | 0 | 6 | — | 0 | 0 | 0 |
| graph_spacy | list_across_papers | 8 | 1 | 4 | 3 | 0.653 | 1 | 1 | 1 |
| graph_spacy | not_in_corpus | 6 | 6 | 0 | 6 | — | 0 | 0 | 0 |
| graph_spacy | strength: grounding | 49 | 4 | 4 | 39 | 0.25 | 6 | 6 | 5 |
| graph_spacy | strength: connecting | 14 | 1 | 4 | 9 | 0.653 | 1 | 1 | 1 |
| graph_spacy | strength: gaps | 6 | 6 | 0 | 6 | — | 0 | 0 | 0 |
| graph_spacy | all | 69 | 11 | 8 | 54 | 0.586 | 7 | 7 | 6 |
| graph_llm | single_fact | 22 | 9 | 6 | 7 | — | 13 | 12 | 11 |
| graph_llm | list_one_paper | 6 | 3 | 0 | 3 | 1.0 | 3 | 3 | 3 |
| graph_llm | qualifier | 11 | 3 | 2 | 6 | — | 6 | 6 | 3 |
| graph_llm | numbers | 10 | 1 | 0 | 9 | — | 2 | 2 | 1 |
| graph_llm | multi_hop | 6 | 0 | 2 | 3 | — | 4 | 4 | 2 |
| graph_llm | list_across_papers | 8 | 3 | 4 | 1 | 0.729 | 5 | 4 | 4 |
| graph_llm | not_in_corpus | 6 | 6 | 0 | 6 | — | 0 | 0 | 0 |
| graph_llm | strength: grounding | 49 | 16 | 8 | 25 | 1.0 | 24 | 23 | 18 |
| graph_llm | strength: connecting | 14 | 3 | 6 | 4 | 0.729 | 9 | 8 | 6 |
| graph_llm | strength: gaps | 6 | 6 | 0 | 6 | — | 0 | 0 | 0 |
| graph_llm | all | 69 | 25 | 14 | 35 | 0.81 | 33 | 31 | 24 |

Correct and Partial come from the judge (blank verdicts if run with --no-judge). Gold in graph / Retrieved / Cited count questions with a triple extracted from a gold evidence sentence anywhere in the graph / among the retrieved triples / among the triples the answer cited (not-in-corpus questions have no evidence, so they count 0).
