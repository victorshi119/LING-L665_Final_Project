#!/usr/bin/env python
"""
Round-3 verification page (2026-12-04): the nine expansion questions changed after the independent
agent review (expansion/review_by_agent_expansion.md; expansion/apply_expansion_review_fixes.py).
Shintaro re-checks only these; the other 60 questions keep their round-1 or round-2 verdict.

Built from expansion/expansion_candidates.json (rerun check_expansion.py first). It fills
verification_page_template.html (unchanged) and patches a few strings for round 3, as
make_round2_page.py does for round 2; each patch must match exactly once. The notes of each
question show the reason for the change and the old question and answer.
Writes verification_page_round3.html. Only short quotes and search-hit snippets go into the page.
"""

import json
from pathlib import Path

from make_round2_page import PAPERS, item

HERE = Path(__file__).resolve().parent
PATCHES = [
    ("<title>Benchmark Verification</title>", "<title>Benchmark Verification, Round 3</title>"),
    ("<h1>Benchmark Verification</h1>", "<h1>Benchmark Verification, Round 3</h1>"),
    ("Check each draft question against its evidence and mark it Keep, Fix or Drop.",
     "Round 3 covers only the 9 expansion questions changed after the independent agent review. The "
     "notes show what changed and the old question and answer. Check each against its evidence and mark "
     "it Keep, Fix or Drop."),
    ("open \"search hits\" to see every matching line in the six papers",
     "open \"search hits\" to see every matching line in all 378 texts"),
    ("Line numbers refer to <code>final_project/benchmark/texts/</code> on Quartz,",
     "Line numbers refer to <code>ner_assignment1/texts/</code> on Quartz,"),
    ('const LOCAL_KEY = "bench-verification-v1";', 'const LOCAL_KEY = "bench-verification-round3";'),
    ("text: `${e.paper} · ${e.doc} · line ${e.line} · ${e.section}`",
     "text: [e.paper, e.doc, \"line \" + e.line, e.section].filter(Boolean).join(\" · \")"),
    ('"No matches in any of the six papers."', '"No matches in any searched paper."'),
]


def main() -> None:
    assert PAPERS
    questions = []
    for q in json.loads((HERE / "expansion" / "expansion_candidates.json").read_text(encoding="utf-8")):
        rev = q.get("revision")
        if not rev:
            continue
        it = item(q)
        old = []
        if rev["old_question"] != q["question"]:
            old.append(f"Old question: \"{rev['old_question']}\"")
        if rev["old_answer"] != q["answer"]:
            old.append(f"Old answer: \"{rev['old_answer']}\"")
        it["notes"] = (f"REVISED ({rev['date']}, {rev['source']}): {rev['reason']} "
                       + (" ".join(old) + " " if old else "Question and answer unchanged. ")
                       + (f"Notes: {it['notes']}" if it["notes"] else "")).strip()
        questions.append(it)
    payload = json.dumps({"questions": questions}, ensure_ascii=False).replace("<", "\\u003c")
    page = (HERE / "verification_page_template.html").read_text(encoding="utf-8")
    for old, new in PATCHES:
        assert page.count(old) == 1, f"patch target not found exactly once: {old[:60]}"
        page = page.replace(old, new)
    page = page.replace("__BENCH_DATA__", payload)
    (HERE / "verification_page_round3.html").write_text(page, encoding="utf-8")
    print(f"verification_page_round3.html: {len(questions)} questions "
          f"({', '.join(q['id'] for q in questions)}), {sum(len(q['evidence']) for q in questions)} quotes, "
          f"{len(page)//1024} KiB")


if __name__ == "__main__":
    main()
