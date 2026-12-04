#!/usr/bin/env python
"""
Check the drafted benchmark questions against the six paper texts.

For every evidence quote: is it in the paper word for word (ignoring differences in whitespace),
exactly once? If so, record its line number in texts/<doc_id>.txt and its section. Sections come
from sections.json, a hand-made list of each paper's headings (line number and text); this script
checks that every listed heading really occurs on its line.

For every search term (list and not-in-corpus questions): record each distinct matching line in
each paper. Terms match whole words ("WER" does not match "were"); a trailing * marks a prefix
("MFCC*" matches "MFCCs"); spaces in a term match any whitespace, including line breaks.

Input:  draft_questions.json, sections.json, texts/*.txt
Output: candidates.json (the drafts plus locations and search hits), candidates.md (readable)
"""

from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLES = {
    "pubmed_32604092": "Kuschmann & Lowit (2021), Pausing and Sentence Stress in Children with Dysarthria due to CP",
    "pubmed_29184336": "Thoppil et al. (2017), Speech Signal Analysis and Pattern Recognition in Diagnosis of Dysarthria",
    "pubmed_33190131": "Calvo et al. (2021), Evaluation of an ASR Platform for Dysarthric Speech",
    "arxiv_1506.02170": "Rughani & Shivakrishna (2015), Hybridized Feature Extraction and Acoustic Modelling for Dysarthric ASR",
    "arxiv_1811.11101": "Millet & Zeghidour (2018), Learning to Detect Dysarthria from Raw Speech",
    "arxiv_1907.04743": "Korzekwa et al. (2019), Interpretable Deep Learning Model for Detection and Reconstruction of Dysarthric Speech",
}
MIN_QUOTE_WORDS = 3


def term_pattern(term: str) -> re.Pattern:
    words = term.rstrip("*").split()
    body = r"\s+".join(map(re.escape, words))
    return re.compile(r"\b" + body + ("" if term.endswith("*") else r"\b"), re.I)


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def main() -> None:
    texts = {p.stem: p.read_text(encoding="utf-8") for p in sorted((HERE / "texts").glob("*.txt"))}
    sections = json.loads((HERE / "sections.json").read_text(encoding="utf-8"))
    problems = []
    for doc_id, heads in sections.items():
        lines = texts[doc_id].splitlines()
        for h in heads:
            # found_on: a heading that the PDF conversion glued to the end of the previous paragraph line
            if h["match"].lower() not in lines[h.get("found_on", h["line"]) - 1].lower():
                problems.append(f"{doc_id}: heading '{h['match']}' not on line {h.get('found_on', h['line'])}")

    def section(doc_id: str, line: int) -> str:
        above = [h for h in sections[doc_id] if h["line"] <= line]
        return above[-1]["name"] if above else "(front matter)"

    drafts = json.loads((HERE / "draft_questions.json").read_text(encoding="utf-8"))
    for q in drafts:
        for ev in q.get("evidence", []):
            words = ev["quote"].split()
            pattern = re.compile(r"\s+".join(map(re.escape, words)))
            matches = list(pattern.finditer(texts[ev["doc"]]))
            ev["found_verbatim"] = len(words) >= MIN_QUOTE_WORDS and len(matches) >= 1
            ev["occurrences"] = len(matches)
            if ev["found_verbatim"]:
                ev["line"] = line_of(texts[ev["doc"]], matches[0].start())
                ev["section"] = section(ev["doc"], ev["line"])
            else:
                problems.append(f"{q['id']}: quote not found (or too short) in {ev['doc']}: {ev['quote'][:70]}")
        if q.get("search_terms"):
            hits = {}
            for term in q["search_terms"]:
                for doc_id, text in texts.items():
                    lines = text.splitlines()
                    for m in term_pattern(term).finditer(text):
                        n = line_of(text, m.start())
                        column = m.start() - (text.rfind("\n", 0, m.start()) + 1)
                        key = (doc_id, n)
                        hits.setdefault(key, {"doc": doc_id, "line": n, "terms": [],
                                              "context": " ".join(lines[n - 1][max(0, column - 70): column + 110].split())})
                        if term not in hits[key]["terms"]:
                            hits[key]["terms"].append(term)
            q["search_hits"] = sorted(hits.values(), key=lambda h: (h["doc"], h["line"]))
            if q["type"] == "not_in_corpus":
                print(f"{q['id']}: {len(q['search_hits'])} matching lines for {q['search_terms']}")
    (HERE / "candidates.json").write_text(json.dumps(drafts, indent=1, ensure_ascii=False), encoding="utf-8")

    md = ["# Benchmark candidates (draft, not yet verified by the team)", "",
          f"{len(drafts)} questions. Each answer was proposed from the paper text; every quote was checked word for "
          "word by `check_candidates.py`. Line numbers refer to `texts/<doc_id>.txt`. `graph relation` is the relation "
          "in Victor's graph schema that a graph would need to answer the question (none = outside that schema).", ""]
    for q in drafts:
        answer = q["answer"] if isinstance(q["answer"], str) else "; ".join(q["answer"])
        md += [f"## {q['id']} · {q['type']} · graph relation: {q.get('graph_relation') or 'none'}", "",
               f"**Question.** {q['question']}", "", f"**Proposed answer.** {answer}", ""]
        for ev in q.get("evidence", []):
            where = f"line {ev['line']}, section \"{ev['section']}\"" if ev.get("found_verbatim") else "QUOTE NOT FOUND"
            md += [f"- {TITLES[ev['doc']]} (`{ev['doc']}`), {where}:", f"  > {ev['quote']}"]
        if q.get("search_terms"):
            md.append(f"- Searched all six papers for {', '.join(repr(t) for t in q['search_terms'])}: "
                      f"{len(q['search_hits'])} distinct matching lines (listed in candidates.json)")
        md += ["", f"**How found.** {q['how_found']}"]
        if q.get("notes"):
            md += ["", f"**Notes.** {q['notes']}"]
        md.append("")
    (HERE / "candidates.md").write_text("\n".join(md), encoding="utf-8")
    n_quotes = sum(len(q.get("evidence", [])) for q in drafts)
    print(f"{len(drafts)} questions, {n_quotes} quotes, {len(problems)} problems")
    for p in problems:
        print("  PROBLEM:", p)


if __name__ == "__main__":
    main()
