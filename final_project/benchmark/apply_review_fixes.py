#!/usr/bin/env python
"""
Apply the corrections from the independent review (review_by_agent.md) to draft_questions.json.

Every change is listed here, so the edit is reproducible and auditable. Run once:
    python apply_review_fixes.py        (rewrites draft_questions.json in place)

Also replaces the relation labels, which came from Shintaro's Assignment 2 schema, with
`graph_relation`: the relation in Victor's schema (assignment2/schema.md: has_feature, measures,
treats, evaluated_on, applied_to) that a graph would need to answer the question, or null when the
question is outside that schema. Four questions inside Victor's schema are added (Q17, L10, L11,
L12), because only 10 of the 48 drafts fell inside it.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PATH = HERE / "draft_questions.json"

GRAPH_RELATION = {
    "Q01": "measures", "Q02": "has_feature", "Q07": "evaluated_on", "Q10": "evaluated_on",
    "Q14": "evaluated_on", "Q15": "measures", "L01": "evaluated_on", "L09": "has_feature",
    "M01": "evaluated_on", "M02": "has_feature",
    "Q17": "has_feature", "L10": "has_feature", "L11": "measures", "L12": "applied_to",
}


def ev(doc, quote):
    return {"doc": doc, "quote": quote}


def main() -> None:
    qs = {q["id"]: q for q in json.loads(PATH.read_text(encoding="utf-8"))}
    order = [q for q in qs]

    # L04: add the two causes stated with "due to", state an inclusion rule, fix the CP evidence
    q = qs["L04"]
    q["answer"] += ["hereditary ataxia", "lower motor neuron (LMN) paralysis"]
    q["evidence"] = [e for e in q["evidence"] if "30 and 90%" not in e["quote"]] + [
        ev("pubmed_32604092", "Pausing and Sentence Stress in Children with Dysarthria due to Cerebral Palsy"),
        ev("pubmed_32604092", "a group of 10 adults with dysarthria due to hereditary ataxia"),
        ev("pubmed_29184336", "5. Flaccid dysarthria due to lower motor neuron (LMN) paralysis of vocal cord shows harsh voice, low volume with inspirational stridency")]
    q["search_terms"] = ["caus*", "due to", "seen in"]
    q["notes"] = ("Inclusion rule: a named disease or condition that a paper links to dysarthria with causal wording "
                  "('caused by', 'due to', 'causes of', 'seen in'). Several are background statements attributed to "
                  "cited work. Acceptable but not required, because the text lists them only as groups who have "
                  "dysarthria: brain injuries (pubmed_32604092) and parkinsonism (pubmed_29184336). Not acceptable: "
                  "'motor neuron diseases' (pubmed_33190131 says they affect limb motor function, not speech) and the "
                  "general mechanism 'damage of the central or peripheral nervous system'. 'Seen in' (Parkinson's and "
                  "Huntington's disease in Thoppil et al.) is weaker than 'caused by'.")

    # Q02: ask for the study's own finding (the background, citing Darley, says pitch break in spastic)
    q = qs["Q02"]
    q["question"] = "In Thoppil et al.'s own acoustic analysis, which pitch pattern was found in spastic dysarthria?"
    q["notes"] = ("The paper's background section, citing Darley et al., says 'Pitch break can be seen' in spastic "
                  "dysarthria; that is cited work, not the study's own result.")

    # M02: make the system find the CP subtype itself; restrict to the study's own finding
    q = qs["M02"]
    q["question"] = ("In Kuschmann and Lowit's study, only one child had a particular type of cerebral palsy. Which pitch "
                     "pattern did Thoppil et al.'s own analysis identify for the corresponding type of dysarthria?")
    q["answer"] = "pitch break (F0 break), found in 6 of 7 cases of ataxic dysarthria; the child had ataxic CP"
    q["evidence"].append(ev("pubmed_29184336", "In ataxic dysarthria, pitch break was found in 6 out of 7 subjects."))
    q["notes"] = ("Requires two steps: find the CP type with one child (ataxic), then Thoppil et al.'s pattern for ataxic "
                  "dysarthria. Not correct: 'pronounced pitch fluctuations' (cited from Ackermann) and monotonicity "
                  "(found in 57% of ataxic cases, but the study identifies it as the extrapyramidal pattern). Neither "
                  "paper states the link between ataxic CP and ataxic dysarthria; the question links them by name.")

    # Q03: gold = formant range only
    q = qs["Q03"]
    q["answer"] = "formant range"
    q["notes"] = ("The paper also reports that the F2/F1 range decreases and speech duration increases with severity, "
                  "without calling either significant. Answers naming formant range are correct.")

    # Q08: ask what was added to the baseline
    q = qs["Q08"]
    q["question"] = ("What optimization did Rughani and Shivakrishna add to their baseline hybrid system, and what was "
                     "its effect?")
    q["answer"] = "a genetic algorithm, which improved recognition (word recognition accuracy) for all four systems"
    q["notes"] = ("The paper names the optimized parameters differently ('posterior probability', 'HMM parameter', "
                  "'observation probabilities'); any of these is fine. The hybrid approach and fewer feature vectors "
                  "are also said to help, but they are not additions to the baseline.")

    # Q09: do not claim '12-coefficient'
    qs["Q09"]["answer"] = ("Log RASTA PLP (Log RASTA Perceptive Linear Prediction; the paper calls the selected setting "
                           "'12-Log RASTA PLP'), hybridized with an artificial neural network")
    qs["Q09"]["notes"] = "The paper's own arithmetic is inconsistent (it says 13 features x 12 frames = 126)."

    # L02: support every detail with a quote; simplify the answer
    q = qs["L02"]
    q["answer"] = ["pubmed_32604092: its own recordings of children with CP and typically developing children (English sentence material)",
                   "pubmed_29184336: its own recordings of 70 subjects reading a Malayalam paragraph",
                   "pubmed_33190131: its own recordings of Italian words and sentences (35 people recorded, 34 analysed)",
                   "arxiv_1506.02170: UA-Speech", "arxiv_1811.11101: TORGO", "arxiv_1907.04743: UA-Speech"]
    q["evidence"] += [
        ev("pubmed_29184336", "Speech of seventy subjects were recorded, both normal subjects and the dysarthric patients who attended the outpatient department/admitted in AIMS."),
        ev("pubmed_33190131", "Thirty-five subjects, twenty with normal speech production and fifteen individuals with dysarthric speech were enrolled in this study."),
        ev("pubmed_33190131", "The words, listed in Table 2, comprised the principal phonemes and consonant clusters of the Italian language."),
        ev("pubmed_33190131", "One individual with dysarthria (participant #5), who completed the mPASS data collection, was however excluded from the final analysis as Italian was not his mother tongue.")]
    q["notes"] = ("Score per paper: own recordings vs. a named database. The language of the Kuschmann and Lowit "
                  "recordings is inferred from their English carrier sentences (e.g. 'The yellow cow jumped out').")

    # L05: match MFCCs too
    qs["L05"]["search_terms"] = ["MFCC*", "Mel Frequency Cepstral", "Mel-Frequency Cepstral", "Mel Cepstrum"]

    # L06: whole-word CP instead of the leading-space term
    qs["L06"]["search_terms"] = ["cerebral palsy", "celebral palsy", "CP"]

    # R03 duplicated Q12: ask for the baseline instead
    q = qs["R03"]
    q["question"] = ("In Millet and Zeghidour's experiments, what test UAR did the baseline trained on low-level "
                     "descriptors (LLDs) reach?")
    q["answer"] = "65.5 ± 3.6% (the text rounds it to 66%)"
    q["evidence"] = [ev("arxiv_1811.11101", "LLDs ; 64.8 ± 1.2 ; 65.5 ± 3.6"),
                     ev("arxiv_1811.11101", "The attention based-model trained on LLDs features reaches an accuracy of 66% and is our baseline system.")]
    q["how_found"] = "Read Table 3 and section 4 (Results)."

    # N02: group-level answer; it is a plain finding, so relabel as single_fact Q16
    q = qs.pop("N02")
    q.update(id="Q16", type="single_fact",
             answer=("Yes, as a group, in each of the three pause positions (the study's own finding); one child (CP7) "
                     "had a mean pause duration within the typically developing range."))
    q["evidence"].append(ev("pubmed_32604092", "Table 4 displays individual results on pause duration across all 3 pause positions, showing that all children with CP (except CP7) had mean pause durations above the range of the TD children."))
    qs["Q16"] = q

    # U01: a note that can be checked from the corpus
    qs["U01"]["notes"] = "None of the six papers mentions these models."
    qs["U01"]["search_terms"] = ["wav2vec", "Whisper", "HuBERT", "transformer*", "self-supervis*", "pretrain*", "fine-tun*"]
    qs["U07"]["search_terms"] = ["medication*", "drug*", "levodopa", "pharmac*", "botulinum"]

    # Q06: accept the acoustic-model detail too
    q = qs["Q06"]
    q["answer"] = ("HMM-based: a speaker-dependent ASR built on Hidden Markov models, with each phoneme represented by a "
                   "single HMM with three states and four or eight mixtures per state")
    q["evidence"].append(ev("pubmed_33190131", "Phonemes were used as a basic recognition unit that is represented by a single HMM with three states and four or eight mixtures per state."))
    q["notes"] = "Accept either the system-level answer (speaker-dependent, HMM-based) or the acoustic-model detail."

    # M03, M04: within-paper chains
    for qid in ("M03", "M04"):
        qs[qid]["notes"] = ((qs[qid].get("notes", "") + " ").strip() + " A chain within one paper: the answer needs "
                            "one fact to identify the entity and a second fact about it.").strip()

    # Q13: the baseline is beaten only at word level
    qs["Q13"]["notes"] = "At speaker level all three systems reach 0.929 accuracy; the model is better only at word level."

    # New questions inside Victor's schema
    qs["Q17"] = {"id": "Q17", "type": "single_fact",
                 "question": "In Thoppil et al.'s own acoustic analysis, which pitch pattern was found in extrapyramidal dysarthria?",
                 "answer": "pitch (F0) monotonicity",
                 "evidence": [ev("pubmed_29184336", "F0 jitter was found in spastic dysarthria, pitch break with ataxic dysarthria, and pitch monotonicity with extrapyramidal dysarthria."),
                              ev("pubmed_29184336", "Extrapyramidal dysarthria - F0 monotonicity [Figure 3].")],
                 "how_found": "Read the Abstract (Results) and the Discussion."}
    qs["L10"] = {"id": "L10", "type": "list",
                 "question": "According to the background in Thoppil et al., which speech characteristics does hyperkinetic dysarthria (seen in Huntington's disease) have?",
                 "answer": ["harsh sounding voice", "hypernasality", "frequent pauses"],
                 "evidence": [ev("pubmed_29184336", "4. Hyperkinetic dysarthria seen in Huntingtons disease is associated with harsh sounding, hypernasality, and frequent pauses.")],
                 "how_found": "Read the Introduction ('Dysarthric speech characteristics', citing Darley et al.).",
                 "notes": "Attributed to cited work [4]. The next sentence adds 'associated dystonia with lack of intelligibility'; answers that also list lack of intelligibility are acceptable."}
    qs["L11"] = {"id": "L11", "type": "list",
                 "question": "Which categories of speech and oral-motor function does the Robertson Dysarthria Profile assess, according to Calvo et al.?",
                 "answer": ["respiration", "phonation", "facial muscles", "diadochokinesis", "reflexes", "articulation", "intelligibility", "prosody"],
                 "evidence": [ev("pubmed_33190131", "RDP is a scale used for the assessment of the clinical features of dysarthria."),
                              ev("pubmed_33190131", "It is comprised of 71 items divided into different categories: respiration, phonation, facial muscles, diadochokinesis, reflexes, articulation, intelligibility and prosody.")],
                 "how_found": "Read Methods section B (Robertson Dysarthria Profile)."}
    qs["L12"] = {"id": "L12", "type": "list",
                 "question": "Which papers in the corpus build or evaluate automatic speech recognition (ASR) systems for dysarthric speech?",
                 "answer": ["arxiv_1506.02170 (Rughani and Shivakrishna): a hybrid HMM/ANN ASR system", "pubmed_33190131 (Calvo et al.): the mPASS platform, compared with Pocketsphinx"],
                 "evidence": [ev("arxiv_1506.02170", "Hybridized Feature Extraction and Acoustic Modelling Approach for Dysarthric Speech Recognition"),
                              ev("pubmed_33190131", "To overcome this issue a Mobile and Personal Speech Assistant (mPASS) platform was developed, using a speaker-dependent ASR software.")],
                 "search_terms": ["speech recognition", "ASR"],
                 "how_found": "Searched all six papers for the terms and checked whether each paper builds or evaluates an ASR system itself.",
                 "notes": ("The other four papers detect or classify dysarthria, analyse acoustics, or reconstruct speech; "
                           "they mention ASR only as background (Thoppil et al., Korzekwa et al.).")}

    order = [qid for qid in [q for q in order if q != "N02"] + ["Q16", "Q17", "L10", "L11", "L12"]]
    rank = {"single_fact": 0, "list": 1, "multi_hop": 2, "qualifier": 3, "out_of_schema": 4, "not_in_corpus": 5}
    out = sorted((qs[qid] for qid in dict.fromkeys(order)), key=lambda q: (rank[q["type"]], q["id"]))
    for q in out:
        q.pop("relation", None)
        q["graph_relation"] = GRAPH_RELATION.get(q["id"])
    PATH.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(out)} questions; inside Victor's schema: {sum(q['graph_relation'] is not None for q in out)}")


if __name__ == "__main__":
    main()
