#!/usr/bin/env python
"""
Check the expansion questions (draft_questions_expansion.json) against the full 378-text corpus.

For every evidence quote: does it occur in its paper word for word (ignoring differences in
whitespace), exactly once? If so, record its line number. Also report whether the paper is in the
graph split or the RAG holdout of Victor's manifest (sources_expand_n378.csv, copied from
github.com/victorshi119/LING-L665_Final_Project, assignment2/, commit 6881b38).

For every search term (corpus-wide list and not-in-corpus questions): list each paper among all
378 texts with a matching line. Terms match whole words; a trailing * marks a prefix; spaces match
any whitespace (same rules as ../check_candidates.py).

Input:  draft_questions_expansion.json, sources_expand_n378.csv, ../../../ner_assignment1/texts/*.txt
Output: check_report.md (readable); expansion_candidates.json (the drafts plus quote lines and search
        hits, input to ../make_round2_page.py); exit code 1 if any quote is missing or not unique
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXTS = HERE.parents[2] / "ner_assignment1" / "texts"


def term_pattern(term: str) -> re.Pattern:
    words = term.rstrip("*").split()
    body = r"\s+".join(map(re.escape, words))
    return re.compile(r"\b" + body + ("" if term.endswith("*") else r"\b"), re.I)


def quote_pattern(quote: str) -> re.Pattern:
    return re.compile(r"\s+".join(map(re.escape, quote.split())))


def main() -> int:
    questions = json.loads((HERE / "draft_questions_expansion.json").read_text())
    with open(HERE / "sources_expand_n378.csv", newline="") as f:
        meta = {r["doc_id"]: r for r in csv.DictReader(f)}
    texts = {p.stem: p.read_text(errors="ignore") for p in sorted(TEXTS.glob("*.txt"))}
    out = ["# Check of the expansion questions", "",
           f"Texts: {len(texts)} files in `{TEXTS}`. Manifest: {len(meta)} rows.", ""]
    problems = 0
    candidates = []
    for q in questions:
        cand = dict(q)
        out.append(f"## {q['id']} ({q['type']})")
        out.append(f"Q: {q['question']}")
        out.append(f"A: {q['answer']}")
        cand["evidence"] = []
        for ev in q.get("evidence", []):
            doc = ev["doc"]
            m = meta.get(doc, {})
            text = texts.get(doc)
            if text is None:
                out.append(f"- MISSING TEXT {doc}")
                problems += 1
                continue
            hits = list(quote_pattern(ev["quote"]).finditer(text))
            line = None
            if len(hits) == 1:
                line = text.count("\n", 0, hits[0].start()) + 1
                status = f"OK line {line}"
            else:
                status = f"PROBLEM: found {len(hits)} times"
                problems += 1
            cand["evidence"].append({**ev, "found_verbatim": len(hits) == 1, "line": line,
                                     "split": m.get("split", "?"), "year": m.get("year", ""),
                                     "title": m.get("title", "")})
            out.append(f"- {doc} [{m.get('split', '?')}] {m.get('year', '')} {status}: \"{ev['quote']}\"")
        hit_lines = {}  # (doc, line) -> [terms]
        for term in q.get("search_terms", []):
            pat = term_pattern(term)
            found = []
            for doc, text in texts.items():
                lines = text.split("\n")
                n = 0
                for i, ln in enumerate(lines, 1):
                    if pat.search(ln):
                        n += 1
                        hit_lines.setdefault((doc, i), []).append(term)
                if n:
                    found.append(f"{doc} [{meta.get(doc, {}).get('split', '?')}] ({n} lines)")
            out.append(f"- term `{term}`: {len(found)} papers" + (": " + "; ".join(found) if found else ""))
        cand["search_hits"] = []
        for (doc, i), terms in sorted(hit_lines.items()):
            ln = texts[doc].split("\n")[i - 1]
            mt = term_pattern(terms[0]).search(ln)
            start = max(0, mt.start() - 120)
            context = ("…" if start else "") + ln[start:mt.end() + 120].strip() + ("…" if mt.end() + 120 < len(ln) else "")
            cand["search_hits"].append({"doc": doc, "line": i, "terms": terms, "context": context,
                                        "split": meta.get(doc, {}).get("split", "?")})
        candidates.append(cand)
        out.append("")
    out.insert(3, f"Quote problems: {problems}")
    (HERE / "check_report.md").write_text("\n".join(out) + "\n")
    (HERE / "expansion_candidates.json").write_text(json.dumps(candidates, ensure_ascii=False, indent=1) + "\n")
    print("\n".join(out))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
