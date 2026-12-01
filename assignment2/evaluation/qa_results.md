# External exam run

Model: `qwen3.8-27b` on REALLMS, temperature 0. Script: `scripts/run_qa_eval.py`. Questions: the 14 items with a published key in `external_questions.csv`. The three Manipal prompts were left out.

| System | Exam correct | Exam accuracy | Abstained |
|---|---:|---:|---:|
| `text_closed` | 12/14 | 0.857 | 0 |
| `graph_spacy` | 5/14 | 0.357 | 8 |
| `graph_llm` | 2/14 | 0.143 | 10 |

## What the numbers mean

The closed-book text model answers from pretraining. It got the textbook classification items right and missed two: the forced-inspiration symptom card and the Masako dysphagia maneuver.

The graph systems may only use retrieved triples. `NOT_IN_GRAPH` is required when those triples do not support the answer. Both graphs abstained on the swallowing items and on most lesion-site and differential-diagnosis items. That is the intended behavior for facts the six papers never stored as triples.

The spaCy graph still answered five items correctly, usually when a retrieved type label such as `ataxic dysarthria` or `hypokinetic dysarthria` sat near the question wording. The LLM graph abstained more often and once invented `moderate mixed dysarthria` for ALS instead of `flaccid-spastic`.

Neither graph score says the knowledge graph is a better medical reference than the language model. It says the current triples do not encode the exam facts, and that abstaining is safer than guessing from unrelated evidence.

Detailed answers are in `qa_results.csv`.
