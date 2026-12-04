#!/usr/bin/env python
"""
Adapt draft_questions.json to the full 378-text corpus (2026-12-04).

Victor's graphs now cover 363 papers, not six. Two groups of the original 52 questions break:

1. Eight questions ask about "the corpus" or "each paper" (L01-L06, L12, M01). Their gold lists were
   built from six papers and would be incomplete for 363 (e.g. 110 graph papers mention UA-Speech).
   They are reworded to name the six papers; the gold answers do not change.
2. The seven NOT_IN_CORPUS questions (U01-U07) were checked against six papers only. Against all
   378 texts, five are answerable (U01 wav2vec/Whisper, U03 EasyCall, U04 TORGO + WER, U05 Viking
   Speech Scale, U06 Mandarin), U07 has hedged answers (antipsychotics and sodium valproate in
   Huntington's disease; botulinum toxin for dystonia), and U02 has papers that report LSVT LOUD's
   efficacy from other work. They are retired here (kept in retired_questions.json). Their
   replacements live in expansion/ (E18-E24), because they need the full corpus to check.

Safe to rerun: it refuses to run twice and checks every old question text before changing it.
Writes a backup to logs/draft_questions.before_n378_fixes.json.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
QFILE = HERE / "draft_questions.json"
BACKUP = HERE / "logs" / "draft_questions.before_n378_fixes.json"
RETIRED = HERE / "retired_questions.json"
DATE = "2026-12-04"

SIX = ("Kuschmann & Lowit (2021), Thoppil et al. (2017), Calvo et al. (2021), "
       "Rughani & Shivakrishna (2015), Millet & Zeghidour (2018) and Korzekwa et al. (2019)")

REWORD = {
    "L01": ("Which papers in the corpus run their own experiments on the UA-Speech database?",
            f"Of these six papers, {SIX}, which run their own experiments on the UA-Speech database?"),
    "L02": ("Which speech data did each paper use for its own experiments?",
            f"Which speech data did each of these six papers use for its own experiments: {SIX}?"),
    "L03": ("Which papers used Praat, and which version of it?",
            f"Of these six papers, {SIX}, which used Praat, and which version of it?"),
    "L04": ("Which diseases or conditions do the corpus papers name as causes of dysarthria?",
            f"Which diseases or conditions do these six papers name as causes of dysarthria: {SIX}?"),
    "L05": ("Which papers used MFCC features in their own systems (not only in related work)?",
            f"Of these six papers, {SIX}, which used MFCC features in their own systems (not only in related work)?"),
    "L06": ("Which papers state that their own experimental data include speakers with cerebral palsy?",
            f"Of these six papers, {SIX}, which state that their own experimental data include speakers with cerebral palsy?"),
    "L12": ("Which papers in the corpus build or evaluate automatic speech recognition (ASR) systems for dysarthric speech?",
            f"Of these six papers, {SIX}, which build or evaluate automatic speech recognition (ASR) systems for dysarthric speech?"),
    "M01": ("Which dysarthric speech database is used both by the 2015 ASR paper and by the 2019 detection-and-reconstruction paper in the corpus, and how many dysarthric speakers does the 2019 paper say it contains?",
            "Which dysarthric speech database is used both by Rughani & Shivakrishna (2015) and by Korzekwa et al. (2019), and how many dysarthric speakers does Korzekwa et al. say it contains?"),
}
REWORD_REASON = ("Reworded for the 378-paper corpus: the gold answer was built from six papers, so the "
                 "question now names them. Answer unchanged.")

RETIRE = {
    "U01": "Answerable in the full corpus: 65 graph papers mention wav2vec and 62 Whisper (e.g. Leung et al. 2024 fine-tunes Whisper).",
    "U02": "Not cleanly absent: Dubey et al. 2016 (EchoWear) and Rodriguez-Porcel et al. 2026 report LSVT LOUD's efficacy from other work. Replaced by the attribution question E21.",
    "U03": "Answerable in the full corpus: 16 graph papers mention EasyCall.",
    "U04": "Answerable in the full corpus: 41 graph papers mention both TORGO and a word error rate.",
    "U05": "Answerable in the full corpus: three graph papers report Viking Speech Scale levels (see E06, E17).",
    "U06": "Answerable in the full corpus: 32 graph papers mention Mandarin.",
    "U07": "Not cleanly absent: Barkmeier-Kraemer & Clark 2017 report possible effects of antipsychotics and sodium valproate; Rodriguez-Porcel et al. 2026 recommend botulinum toxin for jaw or vocal cord dystonia.",
}


def main() -> None:
    questions = json.loads(QFILE.read_text(encoding="utf-8"))
    by_id = {q["id"]: q for q in questions}
    if any("revision" in q for q in questions) or RETIRED.exists():
        raise SystemExit("Already applied (a question has 'revision' or retired_questions.json exists); nothing done.")
    for qid, (old, new) in REWORD.items():
        if by_id[qid]["question"] != old:
            raise SystemExit(f"{qid}: question text is not the expected old text; nothing done.")
    for qid in RETIRE:
        if qid not in by_id:
            raise SystemExit(f"{qid} missing; nothing done.")

    BACKUP.parent.mkdir(exist_ok=True)
    BACKUP.write_text(QFILE.read_text(encoding="utf-8"), encoding="utf-8")

    for qid, (old, new) in REWORD.items():
        q = by_id[qid]
        q["question"] = new
        q["scope"] = "the six named papers"
        q["revision"] = {"date": DATE, "reason": REWORD_REASON, "old_question": old}

    retired = []
    for qid, reason in RETIRE.items():
        q = dict(by_id[qid])
        q["retired"] = {"date": DATE, "reason": reason}
        retired.append(q)
    kept = [q for q in questions if q["id"] not in RETIRE]

    QFILE.write_text(json.dumps(kept, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    RETIRED.write_text(json.dumps(retired, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Reworded {len(REWORD)}, retired {len(retired)}; {len(kept)} questions remain in {QFILE.name}. "
          f"Backup: {BACKUP.relative_to(HERE)}")


if __name__ == "__main__":
    main()
