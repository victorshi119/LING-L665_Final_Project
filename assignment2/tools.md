# Turtle, Turtle Graph Studio, Protégé, and Prodigy

Team: Victor Shi and Shintaro Sakai, L665 (Fall 2026).

These are three different things, plus the Turtle file format. Turtle and Protégé need no account and no license. Prodigy is the only paid tool, and Assignment 2 does not depend on it.

| Thing | What it is | Account or license |
|---|---|---|
| Turtle (`.ttl`) | A text file of RDF triples | None. The files are already in `graphs/`. |
| Turtle Graph Studio | The course web page that draws a `.ttl` file | None. It runs on your own computer. |
| Protégé | Stanford's free desktop app for RDF and OWL | None. Download it and open the file. |
| Prodigy | Explosion's app for correcting NER spans by hand | No key was sent. They pointed us to a free Ellf account, which includes Prodigy. See `prodigy_license.md`. |

The screenshots from this run are in `evaluation/screenshots/`. The Canvas zip is `/N/project/CoRSAL/L665_Assignment2_submit/assignment2_submission.zip`.

## Turtle files

`graphs/spacy_output.ttl` and `graphs/llm_output.ttl` are the two graphs. A `.ttl` file is the data. It is not a program and not a login. The same two files are in the submission zip under `assignment2/graphs/`.

## Turtle Graph Studio

This is the browser view used for the screenshots. The course copy is `code/graphs/turtle-visualizer` in `/N/project/ontology_learning/L665/L665/`. Copy that source folder to your laptop. Leave `node_modules` behind and install it locally.

These Turtle files contain `%` in some evidence sentences. The stock viewer then shows `Parse failed`. In `src/main.js`, inside `compactIri`, replace the `decodeURIComponent(...)` line with:

```javascript
const local = value.slice(Math.max(hash, slash) + 1) || value;
try { return decodeURIComponent(local); } catch { return local; }
```

Then:

```bash
npm install
npm run dev
```

Open the local address Vite prints, usually `http://127.0.0.1:5173/`.

1. Click **Open Turtle file** and choose `spacy_output.ttl`. The header should say `418 triples parsed successfully`.
2. Turn **Literals** off. Click the fit-graph button. Search `dysarthria` and click the pink **DISORDER** node. The inspector should list `has_feature` links such as harsh voice, intelligibility, and speech rate.
3. Repeat with `llm_output.ttl`. The header should say `2,407 triples parsed successfully`. Select `dysarthria` again.

Screenshot each window. That is what `turtle_studio_spacy_output.png` and `turtle_studio_llm_output.png` show.

## Protégé

Protégé is a desktop app, not a website. Download it from https://protege.stanford.edu. No account.

1. **File → Open** and choose `spacy_output.ttl`. Close the Automatic Update window if it appears.
2. Stay on **Active ontology**. The metrics should show 331 axioms and 68 individuals.
3. Open `llm_output.ttl` the same way. The metrics should show 1,849 axioms and 364 individuals.

Screenshot each window. That is what `protege_spacy_output.png` and `protege_llm_output.png` show. Opening the file here does not make it a finished OWL ontology. **Individuals by class** lists the entities if you want to scroll them.

## Prodigy

Prodigy is for a later NER step: load our spans, correct them by hand, and write the corrections back to a DocBin. The course example is `code/NER/prodigy_active_learning/` in the L665 course repo. It is not part of the Assignment 2 submission.

Explosion did not send a license key. They recommended Ellf, which includes Prodigy. A single account is free, and the annotation cluster can run on BigRed200. The reply, the Solo-plan limit, and the install command to use only if a key arrives later are in `prodigy_license.md`. Start at https://ellf.ai/prodigy.

## Continuing the project

Rerun the extractors from `README.md`. The model and the six papers are on BigRed200 at `/N/project/CoRSAL/L665_Assignment2_work/`, not in this repo.

- New Turtle output goes in `graphs/`. Open it in Turtle Graph Studio and Protégé the same way as above, and keep a screenshot with the notes.
- NER correction, once we use it, goes through Ellf rather than a standalone Prodigy key. Do not commit an account token.
- The external exam questions are drafted in `evaluation/external_questions.csv`. The comparison is in `evaluation/qa_plan.md`: a closed-book text model, the spaCy graph, and the LLM graph, scored separately. Those models have not been run.
- Graph-node embeddings with Damir's `code/NER/graph_ner_model.py` and `code/NER/train_transformer_ner_graph_2.py` are still not run. That code trains NER vectors. It does not answer the exam questions.
