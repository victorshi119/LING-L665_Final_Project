#!/usr/bin/env python
"""
Fill verification_page_template.html with the draft questions (candidates.json) and write
verification_page.html, the round-1 page on which the human reviewer (Shintaro; the team chose a
single reviewer) verifies every question (Keep / Fix / Drop). Each reviewer's verdicts are stored
under reviews/<their id>/items/<question id> in the page's database; the page shows a reviewer only
their own verdicts. Round 2 (reworded and expansion questions): make_round2_page.py.

Only short quotes and search-hit snippets from the papers go into the page, never the full texts.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPERS = {
    "pubmed_32604092": "Kuschmann & Lowit 2021",
    "pubmed_29184336": "Thoppil et al. 2017",
    "pubmed_33190131": "Calvo et al. 2021",
    "arxiv_1506.02170": "Rughani & Shivakrishna 2015",
    "arxiv_1811.11101": "Millet & Zeghidour 2018",
    "arxiv_1907.04743": "Korzekwa et al. 2019",
}


def main() -> None:
    questions = []
    for q in json.loads((HERE / "candidates.json").read_text(encoding="utf-8")):
        assert all(e.get("found_verbatim") for e in q.get("evidence", [])), q["id"]
        questions.append({
            "id": q["id"], "type": q["type"], "graph_relation": q.get("graph_relation"),
            "question": q["question"], "answer": q["answer"], "how_found": q["how_found"], "notes": q.get("notes", ""),
            "evidence": [{"doc": e["doc"], "paper": PAPERS[e["doc"]], "line": e["line"], "section": e["section"],
                          "quote": e["quote"]} for e in q.get("evidence", [])],
            "search_terms": q.get("search_terms", []),
            "search_hits": [{"doc": h["doc"], "line": h["line"], "terms": h["terms"], "context": h["context"]}
                            for h in q.get("search_hits", [])],
        })
    payload = json.dumps({"questions": questions}, ensure_ascii=False).replace("<", "\\u003c")
    template = (HERE / "verification_page_template.html").read_text(encoding="utf-8")
    (HERE / "verification_page.html").write_text(template.replace("__BENCH_DATA__", payload), encoding="utf-8")
    print(f"verification_page.html: {len(questions)} questions, {sum(len(q['evidence']) for q in questions)} quotes")


if __name__ == "__main__":
    main()
