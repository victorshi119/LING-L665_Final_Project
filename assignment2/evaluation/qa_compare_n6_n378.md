# External exam run: N=6 vs N=378

Model: `qwen3.8-27b` on REALLMS, temperature 0. Mode: `compare`.  
Questions: 14 items with a published key from `external_questions.csv`.  
Procedure: `expand_and_qa_procedure.md`. Runner: `scripts/run_qa_eval.py --mode compare`.

## Summary

| System | Graph size | Exam correct | Exam accuracy | Abstained |
|---|---:|---:|---:|---:|
| `text_closed` | — | 12/14 | 0.857 | 0 |
| `graph_spacy_n6` | 29 triples / 6 docs | 5/14 | 0.357 | 8 |
| `graph_llm_n6` | 186 triples / 6 docs | 2/14 | 0.143 | 9 |
| `graph_spacy_n378` | 1,712 triples / 363 docs | 4/14 | 0.286 | 9 |
| `graph_llm_n378` | 12,164 triples / 363 docs | **7/14** | **0.500** | 5 |

## What changed when we scaled

| Extractor | N=6 → N=378 exam score | Gained (now correct) | Lost (was correct) |
|---|---|---|---|
| spaCy | 5/14 → 4/14 | q04, q10 | q01, q02, q09 |
| LLM | 2/14 → **7/14** | q04, q06, q08, q09, q11, q12 | q02 |

- **LLM graph clearly benefits from scale** on these exams: more correct answers and fewer abstentions (9 → 5).
- **spaCy graph does not**: more triples also add retrieval noise. Overlap retrieval can surface unrelated corpus triples, so the model abstains or misses items it got with the small clean sample.
- **Closed-book text still leads** (12/14). The expanded graphs narrow the gap for the LLM arm but do not beat pretraining on textbook SLP items.
- Swallowing / dysphagia items (q16, q17) and chorea (q05) stay out of both graphs → honest `NOT_IN_GRAPH`.

## Per-question matrix

Legend: **Y** = exam correct, **A** = abstained (`NOT_IN_GRAPH`), **N** = answered wrong.

| Id | text_closed | spaCy n6 | LLM n6 | spaCy n378 | LLM n378 | Gold (short) |
|---|---|---|---|---|---|---|
| q01 | Y | Y | Y | A | Y | ataxic dysarthria |
| q02 | Y | Y | Y | A | A | hypokinetic dysarthria |
| q03 | Y | A | N | A | N | flaccid-spastic |
| q04 | Y | A | A | Y | Y | normal oral/pharyngeal strength… |
| q05 | Y | A | A | A | A | chorea |
| q06 | Y | Y | A | Y | Y | dysarthria = weakness/paralysis |
| q07 | N | N | N | N | N | forced inspirations… |
| q08 | Y | A | N | A | Y | apraxia of speech |
| q09 | Y | Y | A | A | Y | excess and equal stress |
| q10 | Y | A | A | Y | A | hypokinetic |
| q11 | Y | Y | A | Y | Y | hypokinetic |
| q12 | Y | A | A | A | Y | naturalness / efficiency |
| q16 | Y | A | A | A | A | oral phase |
| q17 | N | A | A | A | A | Masako |

## Presentation takeaway

Scaling the corpus helps the **LLM-extracted** graph on the same held-out exams (2/14 → 7/14). It does not automatically help the **spaCy cue** graph, and neither graph replaces closed-book text for Praxis-style textbook facts. The fair comparison for the slide is: same questions, same generator, evidence = none vs N=6 triples vs N=378 triples.

Detailed predictions: `qa_compare_n6_n378.csv`. Machine summary: `qa_compare_n6_n378_summary.json`.
