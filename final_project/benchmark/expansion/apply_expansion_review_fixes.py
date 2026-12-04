#!/usr/bin/env python
"""
Apply the independent agent review of the 24 expansion questions (review_by_agent_expansion.md,
2026-12-04) to draft_questions_expansion.json. All nine questions with problems are changed:

- E10 (incomplete): add expressive language impairment, which the Results link to a genetic
  diagnosis; start the first quote at "Delayed walking".
- E07, E11 (ambiguous): E07 accepts the Discussion's 4- and 5-year thresholds; E11 asks about
  frozen (not fine-tuned) models.
- E05, E12, E14, E15, E16, E21 (minor): stronger evidence, named model, corrected section,
  weak multi-hop and out-of-schema notes, publication year.

Each changed question gets a "revision" record (date, reason, old values), shown on the round-3
review page. Refuses to run twice and checks every old value before changing it. Writes a backup to
../logs/draft_questions_expansion.before_review_fixes.json. Rerun check_expansion.py afterwards.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
QFILE = HERE / "draft_questions_expansion.json"
BACKUP = HERE.parent / "logs" / "draft_questions_expansion.before_review_fixes.json"
DATE = "2026-12-04"
SOURCE = "agent review (review_by_agent_expansion.md)"

E10_OLD_Q1 = ("fine and gross motor disorder, receptive language impairment and/ or cognitive impairment, "
              "and dysmorphism were associated with a genetic diagnosis.")

# id -> list of (field, old value or None for a new field / appended item, new value), and a reason
FIXES = {
    "E10": ("Incomplete: the Results also link expressive language impairment to a genetic diagnosis; "
            "the first quote did not include 'Delayed walking'.", [
        ("answer",
         "Delayed walking; fine and gross motor disorder; receptive language impairment and/or cognitive "
         "impairment; dysmorphism. Also: having both CAS and dysarthria was more often associated with a "
         "genetic diagnosis than CAS alone.",
         "Delayed walking; fine and gross motor disorder; receptive language impairment and/or cognitive "
         "impairment; dysmorphism; expressive language impairment (in the Results, not the abstract). "
         "Also: having both CAS and dysarthria was more often associated with a genetic diagnosis than "
         "CAS alone."),
        ("evidence[0].quote", E10_OLD_Q1, "Delayed walking, " + E10_OLD_Q1),
        ("evidence+", None, {"doc": "pubmed_41530369",
                             "quote": "expressive language impairment (OR: 3.62, 95% CI: 1.28, 13.04)"}),
        ("how_found",
         "Read the Abstract; the list starts with 'Delayed walking' just before the first quote.",
         "Read the Abstract and the Results (odds ratios of a genetic diagnosis)."),
        ("notes",
         "The paper also reports autism spectrum disorder as LESS commonly associated with a genetic "
         "diagnosis; a system that lists autism as a predictor is wrong.",
         "The paper also reports autism spectrum disorder as LESS commonly associated with a genetic "
         "diagnosis, and the odds were lowest for children with ADHD or ASD; a system that lists either "
         "as a predictor is wrong."),
    ]),
    "E07": ("Ambiguous: the Discussion extends the abstract's 3-year threshold to ages 4 and 5.", [
        ("evidence+", None, {"doc": "pubmed_36892950",
                             "quote": "a general clinical guideline suggested by these results may be 40%, 60%, "
                                      "and 80% for ages 3, 4, and 5 years, respectively."}),
        ("how_found", "Read the Abstract (Conclusions).", "Read the Abstract (Conclusions) and the Discussion."),
        ("notes", None,
         "The Discussion extends the threshold to a guideline of below 40%, 60% and 80% at ages 3, 4 and 5; "
         "an answer that adds the 4- and 5-year thresholds is also correct."),
    ]),
    "E11": ("Ambiguous: after fine-tuning, context helps on the hardest utterances; the question now "
            "asks about frozen models.", [
        ("question",
         "According to Moure et al. (2026), do audio-language models transcribe dysarthric speech better "
         "when the prompt includes clinical context such as the speaker's diagnosis?",
         "According to Moure et al. (2026), do frozen (not fine-tuned) audio-language models transcribe "
         "dysarthric speech better when the prompt includes clinical context such as the speaker's diagnosis?"),
        ("notes", None,
         "After context-dependent LoRA fine-tuning, context helps only on the hardest utterances (a "
         "difficulty-aware gate lowers WER by about 10% relative); the question asks about frozen models."),
    ]),
    "E05": ("Minor: the strongest evidence (no analysis of change in the clinical outcome measures) was "
            "not quoted.", [
        ("evidence+", None, {"doc": "pubmed_30705241",
                             "quote": "As the aim of the study was to determine the feasibility of the study "
                                      "design, we did not examine change using our clinical outcome measures."}),
        ("how_found", "Read the Abstract (outcome measures and Conclusions).",
         "Read the Abstract (outcome measures and Conclusions) and the Methods."),
        ("notes",
         "Tests claim strength: a system that answers 'yes, it improved intelligibility' overstates the paper.",
         "Tests claim strength: a system that answers 'yes, it improved intelligibility' overstates the paper. "
         "Children and parents rated the therapy at least moderately effective; these are ratings of "
         "perceived effectiveness, not a measured intelligibility outcome."),
    ]),
    "E12": ("Minor: the question did not name the model; 0.066 and 52% are for Voxtral-Small-24B.", [
        ("question",
         "In Moure et al. (2026), what word error rate did LoRA fine-tuning with a mixture of clinical "
         "prompt formats reach on dysarthric speech, and how large was the reduction over the frozen baseline?",
         "In Moure et al. (2026), what word error rate did Voxtral-Small-24B reach on dysarthric speech after "
         "LoRA fine-tuning with a mixture of clinical prompt formats, and how large was the reduction over "
         "the frozen baseline?"),
        ("evidence+", None, {"doc": "arxiv_2605.02782",
                             "quote": "Voxtral-Small reaches a WER of 0.066 (a 52% relative reduction over the "
                                      "frozen baseline)"}),
        ("how_found", "Read the Abstract.", "Read the Abstract and the Discussion."),
        ("notes", None, "The same recipe on Gemma-4-E2B reduced WER from 0.302 to 0.204."),
    ]),
    "E14": ("Minor: how_found cited a section 4.3 that does not exist.", [
        ("how_found", "Read sections 3.3 and 4.3.", "Read sections 3.3 and 4.2.2."),
    ]),
    "E15": ("Minor: weak multi-hop; noted, as for M03 and M04.", [
        ("notes", "Links one of the original six papers to a new paper.",
         "Links one of the original six papers to a new paper. Weak multi-hop: Leung et al. alone answers "
         "both parts (as noted for M03 and M04)."),
    ]),
    "E16": ("Minor: weak multi-hop, and the meaning of level IV is outside the schema; noted.", [
        ("notes",
         "Pennington et al.'s table row lost one group's value in text extraction; the row still shows the "
         "scale is used.",
         "Pennington et al.'s table row lost one group's value in text extraction; the row still shows the "
         "scale is used. Weak multi-hop: Long et al. alone answers both parts. Only the scale is in the graph "
         "schema (measures); the meaning of level IV is outside it."),
    ]),
    "E21": ("Minor: EchoWear was first published in 2015 (the manifest gives 2016); attribution is outside "
            "the schema.", [
        ("answer",
         "No corpus paper evaluates it in its own study. Two papers report other researchers' findings: "
         "Dubey et al. (2016, EchoWear)",
         "No corpus paper evaluates it in its own study. Two papers report other researchers' findings: "
         "Dubey et al. (EchoWear; 2016 in the corpus, first published at Wireless Health 2015)"),
        ("notes+", None,
         " Whether a paper evaluates a therapy itself or cites others is outside the graph schema; `treats` "
         "only finds candidate papers."),
    ]),
}


def main() -> None:
    qs = json.loads(QFILE.read_text(encoding="utf-8"))
    by_id = {q["id"]: q for q in qs}
    if any("revision" in by_id[i] for i in FIXES):
        raise SystemExit("already applied (a question has a revision record); not running twice")
    BACKUP.parent.mkdir(exist_ok=True)
    BACKUP.write_text(QFILE.read_text(encoding="utf-8"), encoding="utf-8")
    for qid, (reason, changes) in FIXES.items():
        q = by_id[qid]
        old = {k: q.get(k) for k in ("question", "answer")}
        for field, before, after in changes:
            if field == "evidence+":
                q["evidence"].append(after)
            elif field == "evidence[0].quote":
                assert q["evidence"][0]["quote"] == before, qid
                q["evidence"][0]["quote"] = after
            elif field == "notes+":
                q["notes"] = q["notes"] + after
            elif field == "answer" and qid == "E21":
                assert q["answer"].count(before) == 1, qid
                q["answer"] = q["answer"].replace(before, after)
            else:
                assert q.get(field) == before, f"{qid} {field}: old value differs"
                q[field] = after
        q["revision"] = {"date": DATE, "source": SOURCE, "reason": reason,
                         "old_question": old["question"], "old_answer": old["answer"]}
    QFILE.write_text(json.dumps(qs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"revised {len(FIXES)} questions: {', '.join(FIXES)}; backup {BACKUP.name}")


if __name__ == "__main__":
    main()
