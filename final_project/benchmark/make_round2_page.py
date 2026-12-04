#!/usr/bin/env python
"""
Round-2 verification page (2026-12-04): the questions that are new or changed since Shintaro's
round-1 review (52 x Keep, verification_results/).

- 8 reworded questions (L01-L06, L12, M01; apply_n378_fixes.py) from candidates.json
- 24 expansion questions (E01-E24) from expansion/expansion_candidates.json (check_expansion.py)

It fills verification_page_template.html (unchanged) and patches a few strings for round 2: title,
instructions, browser storage key (so round-1 verdicts in the same browser do not load), and the
evidence source line. Each patch must match exactly once. Writes verification_page_round2.html.
Only short quotes and search-hit snippets go into the page, never full texts.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVISED = ["L01", "L02", "L03", "L04", "L05", "L06", "L12", "M01"]
PAPERS = {
    "pubmed_32604092": "Kuschmann & Lowit 2021",
    "pubmed_29184336": "Thoppil et al. 2017",
    "pubmed_33190131": "Calvo et al. 2021",
    "arxiv_1506.02170": "Rughani & Shivakrishna 2015",
    "arxiv_1811.11101": "Millet & Zeghidour 2018",
    "arxiv_1907.04743": "Korzekwa et al. 2019",
    "pubmed_35262181": "Long et al. 2022",
    "pubmed_30705241": "Pennington et al. 2019",
    "pubmed_33819974": "Kaya Özçora & Bektaş 2021",
    "pubmed_36892950": "Hustad et al. 2023",
    "pubmed_41530369": "Van Niel et al. 2026",
    "arxiv_2605.02782": "Moure et al. 2026",
    "arxiv_2406.08568": "Leung et al. 2024",
    "arxiv_1612.07608": "Dubey et al. 2016",
    "pubmed_41518136": "Rodriguez-Porcel et al. 2026",
}
PATCHES = [
    ("<title>Benchmark Verification</title>", "<title>Benchmark Verification, Round 2</title>"),
    ("<h1>Benchmark Verification</h1>", "<h1>Benchmark Verification, Round 2</h1>"),
    ("Check each draft question against its evidence and mark it Keep, Fix or Drop.",
     "Round 2 covers only what changed since your first review: 8 questions reworded for the full "
     "378-paper corpus (L and M ids; the notes show the old wording) and 24 new questions from papers "
     "beyond the six (E ids). Check each against its evidence and mark it Keep, Fix or Drop."),
    ("open \"search hits\" to see every matching line in the six papers",
     "open \"search hits\" to see every matching line: in the six papers for L and M questions, in all "
     "378 texts for E questions"),
    ("Line numbers refer to <code>final_project/benchmark/texts/</code> on Quartz,",
     "Line numbers refer to <code>final_project/benchmark/texts/</code> (L, M) or "
     "<code>ner_assignment1/texts/</code> (E) on Quartz,"),
    ('const LOCAL_KEY = "bench-verification-v1";', 'const LOCAL_KEY = "bench-verification-round2";'),
    ("text: `${e.paper} · ${e.doc} · line ${e.line} · ${e.section}`",
     "text: [e.paper, e.doc, \"line \" + e.line, e.section].filter(Boolean).join(\" · \")"),
    ('"No matches in any of the six papers."', '"No matches in any searched paper."'),
]


def item(q: dict, section_default: str = "") -> dict:
    assert all(e.get("found_verbatim") for e in q.get("evidence", [])), q["id"]
    return {
        "id": q["id"], "type": q["type"], "graph_relation": q.get("graph_relation"),
        "question": q["question"], "answer": q["answer"], "how_found": q["how_found"], "notes": q.get("notes", ""),
        "evidence": [{"doc": e["doc"], "paper": PAPERS[e["doc"]], "line": e["line"],
                      "section": e.get("section", section_default), "quote": e["quote"]} for e in q.get("evidence", [])],
        "search_terms": q.get("search_terms", []),
        "search_hits": [{"doc": h["doc"], "line": h["line"], "terms": h["terms"], "context": h["context"]}
                        for h in q.get("search_hits", [])],
    }


def main() -> None:
    by_id = {q["id"]: q for q in json.loads((HERE / "candidates.json").read_text(encoding="utf-8"))}
    drafts = {q["id"]: q for q in json.loads((HERE / "draft_questions.json").read_text(encoding="utf-8"))}
    questions = []
    for qid in REVISED:
        it = item(by_id[qid])
        rev = drafts[qid]["revision"]
        it["notes"] = (f"REWORDED ({rev['date']}): {rev['reason']} Old question: \"{rev['old_question']}\""
                       + (f" Earlier notes: {it['notes']}" if it["notes"] else ""))
        questions.append(it)
    for q in json.loads((HERE / "expansion" / "expansion_candidates.json").read_text(encoding="utf-8")):
        questions.append(item(q))
    payload = json.dumps({"questions": questions}, ensure_ascii=False).replace("<", "\\u003c")
    page = (HERE / "verification_page_template.html").read_text(encoding="utf-8")
    for old, new in PATCHES:
        assert page.count(old) == 1, f"patch target not found exactly once: {old[:60]}"
        page = page.replace(old, new)
    page = page.replace("__BENCH_DATA__", payload)
    (HERE / "verification_page_round2.html").write_text(page, encoding="utf-8")
    print(f"verification_page_round2.html: {len(questions)} questions, "
          f"{sum(len(q['evidence']) for q in questions)} quotes, {len(page)//1024} KiB")


if __name__ == "__main__":
    main()
